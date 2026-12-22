"""Phase 6: which stations are wrong almost every morning, and what do 10 more bikes fix?

1. For every station and covered morning, compare the observed 6am count with the
   range of levels that keeps expected failures (May-Aug failure curve) within
   FOCUS_TOLERANCE of the best level: too many, too few, or in range.
2. On May-Aug mornings only, pick the stations that are out of range in the same
   direction on at least FOCUS_DAYS of mornings and by FOCUS_BIKES or more on
   average. Too many: donors. Too few: receivers.
3. On each Sep-Oct test morning, start from the operator's observed 6am counts and
   move bikes one at a time from the donor to the receiver that lowers expected
   failures the most, stopping when no move helps. Replay the morning after 10
   and 20 moves, on recorded trips and with missing riders added (censored.py).

4. Repeat step 3 with the operator's own 6-10am moves replayed too. The operator
   tops up some of these stations during the rush, so leaving those moves out
   overstates what extra overnight bikes add. A move happened at an unknown time
   between two snapshots, so it is placed early, midway and late in that gap.

The moves come on top of what the operator did, so this measures an addition to
the 2025 operation, not a replacement. No van route or cost is modelled. With the
operator's morning moves in, recorded trips alone cannot show a gain: they are the
trips that succeeded under exactly those moves.

Outputs: outputs/tables/focus_stations.csv, focus_results.csv, focus_by_morning.csv,
focus_daytime.csv, focus_morning_moves.csv
"""
import numpy as np
import pandas as pd

import config
import censored as C
import morning as M
import observed as O

H = pd.Timedelta(hours=1)
EXTRA = (0, 10, 20)


def start_levels(st, snap, trips, curve, days):
    """Observed 6am count and best range, per station and morning."""
    rows = []
    for day in days:
        s = O.state_at(snap, trips, day + 6 * H)
        for i in s.index:
            cap = int(s.usable[i])
            if cap < 5:                       # station effectively closed that morning
                continue
            g = curve(i, cap)
            good = np.flatnonzero(g <= g.min() + config.FOCUS_TOLERANCE)
            rows.append((day, i, cap, min(int(s.bikes[i]), cap), good.min(), good.max()))
    return pd.DataFrame(rows, columns=["day", "station_id", "usable", "bikes", "best_low", "best_high"])


def summarise(levels):
    x = levels.assign(excess=(levels.bikes - levels.best_high).clip(lower=0),
                      short=(levels.best_low - levels.bikes).clip(lower=0))
    x["too_many"], x["too_few"] = x.excess > 0, x.short > 0
    g = x.groupby("station_id")
    return pd.concat([g[["usable", "bikes", "best_low", "best_high"]].median(),
                      g[["excess", "short", "too_many", "too_few"]].mean()], axis=1)


def extra_moves(curve, cap, start, donors, receivers):
    """6am counts after each extra bike moved: [after 0, after 1, ...]."""
    y = start.copy()
    states = [y.copy()]
    gain = lambda i, k: curve(i, int(cap[i]))[y[i]] - curve(i, int(cap[i]))[y[i] + k]
    for _ in range(max(EXTRA)):
        out = max(((gain(i, -1), i) for i in donors if i in y.index and y[i] > 0), default=None)
        into = max(((gain(i, 1), i) for i in receivers if i in y.index and y[i] < cap[i]), default=None)
        if out is None or into is None or out[0] + into[0] <= 0:
            break
        y[out[1]] -= 1
        y[into[1]] += 1
        states.append(y.copy())
    return states


def failures(events, cap, y):
    return sum(sum(M.replay(events.get(i, []), int(cap[i]), int(y[i]))[:2]) for i in y.index)


def morning_moves(snap, trips, days):
    """Operator moves of rentable bikes, 6-10am: changes between snapshots that
    trips don't explain, of MOVE_THRESHOLD or more."""
    s = snap.sort_values(["station_id", "t"])
    by = s.groupby("station_id")
    s = s.assign(prev=by.t.shift(), change=by.bikes.diff(), day=s.t.dt.normalize()).dropna(subset=["prev"])
    s = s[(s.t - s.prev <= H) & s.day.isin(days) & (s.t > s.day + 6 * H) & (s.prev < s.day + 10 * H)]
    net = np.concatenate([trips.net(i, g.prev, g.t) for i, g in s.groupby("station_id", sort=False)])
    s = s.assign(moved=(s.change - net).round().astype(int))
    return s[s.moved.abs() >= config.MOVE_THRESHOLD]


def failures_with_moves(times, deltas, moves, cap, y):
    """Replay one station's trips and the operator's moves in time order."""
    events = sorted([(t, 1, d) for t, d in zip(times, deltas)] + [(t, 0, k) for t, k in moves],
                    key=lambda e: e[:2])
    failed = 0
    for _, is_trip, d in events:
        if not is_trip:
            y = min(max(y + d, 0), cap)
        elif 0 <= y + d <= cap:
            y += d
        else:
            failed += 1
    return failed


def daytime_check(st, ev, snap, trips, test, plans, filled):
    """Step 4. plans: {day: (usable docks, [6am counts after each extra bike])}."""
    moves = morning_moves(snap, trips, test)
    w = ev[ev.station_id.isin(st.index)]
    none = (np.array([], "datetime64[ns]"), np.array([], int))
    rows = []
    for day in test:
        cap, states = plans[day]
        rec = w[(w.time >= day + 6 * H) & (w.time < day + 10 * H)]
        rec = {i: (g.time.to_numpy(), g.d.to_numpy()) for i, g in rec.groupby("station_id")}
        m = moves[moves.day == day]
        for timing, share in (("early", 0), ("midway", 0.5), ("late", 1)):
            ops = {}
            for i, a, b, k in zip(m.station_id, m.prev, m.t, m.moved):
                ops.setdefault(i, []).append((max(a + share * (b - a), day + 6 * H).to_datetime64(), k))
            for version in C.VERSIONS:
                draws = [rec] if version == "Recorded" else filled[version][day]
                for n in EXTRA:
                    y = states[min(n, len(states) - 1)]
                    f = [sum(failures_with_moves(*e.get(i, none), ops.get(i, []), int(cap[i]), int(y[i]))
                             for i in y.index) for e in draws]
                    rows.append((day, version, timing, n, np.mean(f)))
    res = pd.DataFrame(rows, columns=["day", "version", "move_timing", "extra_bikes", "failures"])
    p = res.pivot(index=["day", "version", "move_timing"], columns="extra_bikes", values="failures")
    by = lambda x: x.groupby(["version", "move_timing"], sort=False)
    out = by(p).mean().add_prefix("failures_plus_")
    out["fewer_with_10"] = out.failures_plus_0 - out.failures_plus_10
    out["change_pct_10"] = 100 * (out.failures_plus_10 / out.failures_plus_0 - 1)
    out["mornings_better_10"] = by(p[10] < p[0]).sum()
    out["mornings_worse_10"] = by(p[10] > p[0]).sum()
    per = pd.DataFrame({"added": moves.moved.clip(lower=0), "removed": -moves.moved.clip(upper=0)})
    per = per.groupby(moves.station_id).sum().div(len(test)).reindex(st.index, fill_value=0)
    per.insert(0, "name", st.name)
    return out.round(1), per.round(1)


def main():
    st, _ = M.load_study("downtown")
    ev = M.load_events(st.index)
    trips, snap = O.Trips(ev), O.load_snapshots(st.index)
    days = M.working_days()
    cov = O.covered_mornings(pd.Series(np.sort(snap.t.unique())), days)
    train, test = days[days.month <= 8], days[days.month >= 9]
    train = train[cov[train].values]
    curve = O.make_curve([M.morning(ev, d) for d in train])

    before = summarise(start_levels(st, snap, trips, curve, train))
    after = summarise(start_levels(st, snap, trips, curve, test))
    donors = before.index[(before.excess >= config.FOCUS_BIKES) & (before.too_many >= config.FOCUS_DAYS)]
    receivers = before.index[(before.short >= config.FOCUS_BIKES) & (before.too_few >= config.FOCUS_DAYS)]

    empty, full = C.cap_minutes(st, snap, trips, test)
    timed = C.fill(ev, st, test, empty, full, config.FILL_SEED + 1, C.nearby(st), with_times=True)[0]
    rows, plans, first10 = [], {}, pd.Series(0.0, index=st.index)
    for day in test:
        s = O.state_at(snap, trips, day + 6 * H)
        cap = s.usable.astype(int)
        states = extra_moves(curve, cap, np.minimum(s.bikes.astype(int), cap), donors, receivers)
        plans[day] = cap, states
        at = lambda n: states[min(n, len(states) - 1)]
        first10 = first10.add(at(10) - at(0), fill_value=0)
        for version in C.VERSIONS:
            draws = [M.morning(ev, day)] if version == "Recorded" else [
                {i: d for i, (_, d) in e.items()} for e in timed[version][day]]
            for n in EXTRA:
                rows.append(dict(day=day, version=version, extra_bikes=n,
                                 failures=np.mean([failures(e, cap, at(n)) for e in draws])))
    res = pd.DataFrame(rows)
    res.round(2).to_csv(config.TABLES / "focus_by_morning.csv", index=False)
    base = res[res.extra_bikes == 0].set_index(["day", "version"]).failures.rename("base")
    r = res.join(base, on=["day", "version"])
    out = (r.assign(better=r.failures < r.base, worse=r.failures > r.base)
           .groupby(["version", "extra_bikes"], sort=False)
           .agg(failures=("failures", "mean"), base=("base", "mean"),
                mornings_better=("better", "sum"), mornings_worse=("worse", "sum")))
    out["change_pct"] = 100 * (out.failures / out.base - 1)
    out = out.drop(columns="base").round(1)
    out.to_csv(config.TABLES / "focus_results.csv")

    role = pd.Series("", index=st.index)
    role[donors], role[receivers] = "donor", "receiver"
    per = before.add_suffix("_may_aug").join(after.add_suffix("_sep_oct"))
    per.insert(0, "name", st.name.reindex(per.index))
    per.insert(1, "role", role)
    per["first_10_bikes_net"] = first10 / len(test)
    per.round(3).to_csv(config.TABLES / "focus_stations.csv", index_label="station_id")

    print(per[per.role != ""][["name", "role", "bikes_sep_oct", "best_low_sep_oct", "best_high_sep_oct",
                               "too_many_sep_oct", "too_few_sep_oct", "first_10_bikes_net"]].round(2).to_string())
    print(out.to_string())

    print("With the operator's own 6-10am moves replayed")
    day_out, day_moves = daytime_check(st, ev, snap, trips, test, plans, timed)
    day_out.to_csv(config.TABLES / "focus_daytime.csv")
    day_moves.to_csv(config.TABLES / "focus_morning_moves.csv", index_label="station_id")
    print(day_out.to_string())
    print(day_moves.loc[per.index[per.role != ""]].to_string())


if __name__ == "__main__":
    main()
