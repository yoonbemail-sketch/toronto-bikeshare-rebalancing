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

5. Checks on step 4, all with the operator's morning moves replayed. Step 3 picks its
   moves from the real 6am count, which nobody has the night before. Two versions don't:
     picked at 9pm                the 10 (or 20) moves are picked from the 9pm count plus the average
                                  overnight change, operator included, of the last
                                  FORECAST_NIGHTS nights, then applied to the real counts;
     same order every night       the 10 moves are fixed once, from May-Aug mornings.
   The other two:
     without the Ferry Terminal   that donor runs short of bikes in the evening;
     earlier, not more            10 of the bikes the operator brings to Bay / Wellesley
                                  that morning arrive before 6am instead. No extra bikes.
6. The best 6am range with the operator's morning moves replayed. The range in step 1
   assumes nobody adds bikes after 6am, so it asks for more than the station needs.

Outputs: outputs/tables/focus_stations.csv, focus_results.csv, focus_by_morning.csv,
focus_daytime.csv, focus_daytime_by_morning.csv, focus_morning_moves.csv,
focus_variants.csv, focus_variants_by_morning.csv, focus_ranges.csv
"""
import numpy as np
import pandas as pd

import config
import censored as C
import morning as M
import observed as O

H = pd.Timedelta(hours=1)
EXTRA = (0, 10, 20)
TIMINGS = (("early", 0), ("midway", 0.5), ("late", 1))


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
    trips don't explain, of MOVE_THRESHOLD or more.

    A gap that spans 6am needs care. The 6am count (observed.state_at) is read from the
    snapshot nearest to 6am. If that is the one after 6am, a move inside the gap is
    already in the count, so replaying it as well would count it twice."""
    s = snap.sort_values(["station_id", "t"])
    by = s.groupby("station_id")
    s = s.assign(prev=by.t.shift(), change=by.bikes.diff(), day=s.t.dt.normalize()).dropna(subset=["prev"])
    s = s[(s.t - s.prev <= H) & s.day.isin(days) & (s.t > s.day + 6 * H) & (s.prev < s.day + 10 * H)]
    net = np.concatenate([trips.net(i, g.prev, g.t) for i, g in s.groupby("station_id", sort=False)])
    s = s.assign(moved=(s.change - net).round().astype(int))
    s = s[s.moved.abs() >= config.MOVE_THRESHOLD]
    used = pd.concat([O.nearest(snap, d + 6 * H).assign(day=d)[["station_id", "day", "t"]] for d in days])
    used = used.rename(columns={"t": "count_from"})
    s = s.merge(used, on=["station_id", "day"], how="left")
    counted = (s.prev < s.day + 6 * H) & (s.t == s.count_from)
    return s[~counted].drop(columns="count_from")


def moves_by_station(moves, day, share):
    """{station: [(time, bikes)]} on one morning, each move placed `share` of the way
    through its snapshot gap (0 = early, 1 = late)."""
    m = moves[moves.day == day]
    ops = {}
    for i, a, b, k in zip(m.station_id, m.prev, m.t, m.moved):
        ops.setdefault(i, []).append((max(a + share * (b - a), day + 6 * H).to_datetime64(), k))
    return ops


def failures_with_moves(times, deltas, moves, cap, y):
    """Replay one station's trips and the operator's moves in time order.
    y: starting count, or an array of them."""
    events = sorted([(t, 1, d) for t, d in zip(times, deltas)] + [(t, 0, k) for t, k in moves],
                    key=lambda e: e[:2])
    y = np.array(y, dtype=int)
    failed = np.zeros_like(y)
    for _, is_trip, d in events:
        if not is_trip:
            y = np.clip(y + d, 0, cap)
        else:
            blocked = (y == 0) if d < 0 else (y == cap)
            failed = failed + blocked
            y = y + d * ~blocked
    return failed


def total_with_moves(events, ops, cap, y):
    """Failures at all stations on one morning; events: {station: (times, +1/-1)}."""
    none = (np.array([], "datetime64[ns]"), np.array([], int))
    return sum(int(failures_with_moves(*events.get(i, none), ops.get(i, []), int(cap[i]), int(y[i])))
               for i in y.index)


def recorded_morning(ev, day):
    """{station: (times, +1/-1)} for the recorded trips, 6-10am."""
    w = ev[(ev.time >= day + 6 * H) & (ev.time < day + 10 * H)]
    return {i: (g.time.to_numpy(), g.d.to_numpy()) for i, g in w.groupby("station_id")}


def daytime_check(st, ev, snap, trips, test, plans, filled):
    """Step 4. plans: {day: (usable docks, [6am counts after each extra bike])}."""
    moves = morning_moves(snap, trips, test)
    w = ev[ev.station_id.isin(st.index)]
    rows = []
    for day in test:
        cap, states = plans[day]
        rec = recorded_morning(w, day)
        for timing, share in TIMINGS:
            ops = moves_by_station(moves, day, share)
            for version in C.VERSIONS:
                draws = [rec] if version == "Recorded" else filled[version][day]
                for n in EXTRA:
                    y = states[min(n, len(states) - 1)]
                    rows.append((day, version, timing, n, np.mean([total_with_moves(e, ops, cap, y) for e in draws])))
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
    mid = res[res.move_timing == "midway"].drop(columns="move_timing")
    return out.round(1), per.round(1), mid, moves


# --- 5. Checks on the 10-bike test ---------------------------------------------------
def nightly_order(curve, levels, donors, receivers, n):
    """One order for every night: the n single-bike moves that lower expected failures
    the most, averaged over the May-Aug mornings' 6am counts. Returns {station: change}."""
    by = {i: levels[levels.station_id == i] for i in [*donors, *receivers]}

    def cost(i, z):
        return np.mean([curve(i, r.usable)[int(np.clip(r.bikes + z, 0, r.usable))] for r in by[i].itertuples()])

    z = pd.Series(0, index=[*donors, *receivers])
    for _ in range(n):
        out = min((cost(i, z[i] - 1) - cost(i, z[i]), i) for i in donors)
        into = min((cost(i, z[i] + 1) - cost(i, z[i]), i) for i in receivers)
        if out[0] + into[0] >= 0:
            break
        z[out[1]] -= 1
        z[into[1]] += 1
    return z


def carry_out(b, cap, change):
    """Counts after a planned change meets the real counts: a van can't load bikes that
    aren't there or unload into docks that are taken. If loads and drops then differ, the
    larger side is cut one bike at a time from its biggest stop, so no bike appears or
    disappears. b, cap, change: Series by station."""
    change = change.reindex(b.index, fill_value=0)
    load = np.minimum(-change.clip(upper=0), b).astype(int)
    drop = np.minimum(change.clip(lower=0), cap - b).astype(int)
    while load.sum() != drop.sum():
        side = load if load.sum() > drop.sum() else drop
        side[side.idxmax()] -= 1
    return b - load + drop


def earlier(ops, station, n, y, cap):
    """Bring forward up to n of the bikes the operator adds at `station` that morning,
    starting with its last delivery: they are there at 6am instead. Returns (moves, 6am counts)."""
    moves = sorted(ops.get(station, []))
    y, left = y.copy(), int(min(n, cap[station] - y[station])) if station in y.index else 0
    for k in range(len(moves) - 1, -1, -1):
        t, bikes = moves[k]
        take = min(max(bikes, 0), left)
        moves[k] = (t, bikes - take)
        y[station] += take
        left -= take
    return {**ops, station: moves}, y


def picked_at_9pm(nights, day, curve, donors, receivers, n):
    """The n extra moves as they could have been picked at 9pm. Returns {station: change}."""
    guess = O.forecast(nights, day, end="observed_6am")
    states = extra_moves(curve, nights[day].usable_9pm, guess, donors, receivers)
    return states[min(n, len(states) - 1)] - guess


def variants(st, ev, snap, trips, test, plans, filled, curve, levels, donors, receivers, moves, nights, n=10):
    """Step 5, midway timing. One row per morning, version of demand and variant."""
    w = ev[ev.station_id.isin(st.index)]
    order = nightly_order(curve, levels, donors, receivers, n)
    no_ferry = [i for i in donors if i != config.FOCUS_SKIP_DONOR]
    print("one order for every night:", {st.name[i]: int(z) for i, z in order.items() if z})
    rows = []
    for day in test:
        cap, states = plans[day]
        base, ops, rec = states[0], moves_by_station(moves, day, 0.5), recorded_morning(w, day)
        without = extra_moves(curve, cap, base, no_ferry, receivers)
        cases = {
            "What the operator did": (ops, base),
            "10 more bikes, picked from the 6am count": (ops, states[min(n, len(states) - 1)]),
            "10 more bikes, picked at 9pm": (ops, carry_out(base, cap, picked_at_9pm(nights, day, curve, donors, receivers, n))),
            "20 more bikes, picked at 9pm": (ops, carry_out(base, cap, picked_at_9pm(nights, day, curve, donors, receivers, 2 * n))),
            "10 more bikes, same order every night": (ops, carry_out(base, cap, order)),
            "Picked from the 6am count, without the Ferry Terminal": (ops, without[min(n, len(without) - 1)]),
            "Earlier, not more": earlier(ops, config.FOCUS_STATION, n, base, cap),
        }
        for version in C.VERSIONS:
            draws = [rec] if version == "Recorded" else filled[version][day]
            for case, (o, y) in cases.items():
                rows.append(dict(day=day, version=version, case=case,
                                 bikes_moved=int((y - base).clip(lower=0).sum()),
                                 stops=int((y != base).sum()),
                                 failures=np.mean([total_with_moves(e, o, cap, y) for e in draws])))
    return pd.DataFrame(rows)


def summarise_variants(res):
    """Average failures per morning and the reduction against the operator, with a 95%
    bootstrap range over mornings."""
    rng = np.random.default_rng(config.FILL_SEED)
    base = res[res.case == "What the operator did"].set_index(["day", "version"]).failures.rename("base")
    r = res.join(base, on=["day", "version"])
    rows = []
    for (version, case), g in r.groupby(["version", "case"], sort=False):
        fewer = (g.base - g.failures).to_numpy()
        lo, hi = np.percentile(fewer[rng.integers(0, len(g), (10_000, len(g)))].mean(axis=1), [2.5, 97.5])
        rows.append(dict(version=version, case=case, bikes_moved=g.bikes_moved.mean(), stops=g.stops.mean(),
                         failures=g.failures.mean(), fewer=fewer.mean(), fewer_low=lo, fewer_high=hi,
                         mornings_better=int((fewer > 0).sum()), mornings_worse=int((fewer < 0).sum())))
    return pd.DataFrame(rows)


# --- 6. Best range with the operator's morning moves ----------------------------------
def ranges_with_moves(st, ev, snap, trips, test, filled, moves):
    """Best 6am range on the Sep-Oct mornings, with and without the operator's own morning
    moves replayed, and the failures at the usual (median) start. It describes those
    mornings, so it is a label for the observed counts and not a tested target. On recorded
    trips the range leans toward what the operator did: those trips succeeded under it."""
    six = {d: O.state_at(snap, trips, d + 6 * H) for d in test}
    usable, usual = (pd.DataFrame({d: s[c] for d, s in six.items()}).median(axis=1).round().astype(int)
                     for c in ("usable", "bikes"))
    demand = {"Recorded": {d: [recorded_morning(ev, d)] for d in test}, **filled}
    ops = {d: moves_by_station(moves, d, 0.5) for d in test}
    none = (np.array([], "datetime64[ns]"), np.array([], int))
    rows = []
    for i in st.index:
        cap, y = int(usable[i]), np.arange(int(usable[i]) + 1)
        for version in C.VERSIONS:
            for label, use in (("without morning moves", False), ("with morning moves", True)):
                g = np.mean([failures_with_moves(*e.get(i, none), ops[d].get(i, []) if use else [], cap, y)
                             for d in test for e in demand[version][d]], axis=0)
                good = np.flatnonzero(g <= g.min() + config.FOCUS_TOLERANCE)
                rows.append(dict(station_id=i, name=st.name[i], version=version, replay=label, usable=cap,
                                 best_low=good.min(), best_high=good.max(), failures_at_best=g.min(),
                                 usual_start=min(int(usual[i]), cap), failures_at_usual=g[min(int(usual[i]), cap)]))
    return pd.DataFrame(rows)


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
    day_out, day_moves, by_morning, moves = daytime_check(st, ev, snap, trips, test, plans, timed)
    by_morning.round({"failures": 2}).to_csv(config.TABLES / "focus_daytime_by_morning.csv", index=False)
    day_out.to_csv(config.TABLES / "focus_daytime.csv")
    day_moves.to_csv(config.TABLES / "focus_morning_moves.csv", index_label="station_id")
    print(day_out.to_string())
    print(day_moves.loc[per.index[per.role != ""]].to_string())

    print("Checks on the 10-bike test")
    nights = {d: O.overnight(st, snap, trips, d) for d in days[cov[days].values]}
    v = variants(st, ev, snap, trips, test, plans, timed, curve,
                 start_levels(st, snap, trips, curve, train), donors, receivers, moves, nights)
    v.round({"failures": 2}).to_csv(config.TABLES / "focus_variants_by_morning.csv", index=False)
    v = summarise_variants(v)
    v.round(2).to_csv(config.TABLES / "focus_variants.csv", index=False)
    print(v.round(1).to_string(index=False))
    ranges = ranges_with_moves(st, ev, snap, trips, test, timed, moves)
    ranges.round(2).to_csv(config.TABLES / "focus_ranges.csv", index=False)
    print(ranges[ranges.station_id.isin([*donors, *receivers])].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
