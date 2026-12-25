"""Phase 9: the same bikes and the same number of stops, in better places.

More bikes always mean fewer failures, so the useful question is what each stop and each
bike buys. Phase 8 answers it for a van that may split its load over many stations. This
phase plans whole van trips: load at one station, drop at one other. Two trips are four
stops, about what the operator makes in these 37 stations on an average night.

Planning, with only what is known at 9pm (as in planner.py):
  1. For every load size up to the van's capacity, find the station that suffers least from
     giving up that many bikes and the one that gains most from getting them.
  2. Send the van on the best trip, update the counts, and repeat.
The trips are applied to the counts that were really there at 6am and the morning is replayed.

Two questions:
  instead  the van makes these trips and none of the operator's overnight moves happen.
  on top   the operator does what it did, and one more van makes these trips.

Two things are charged to the plan in "instead", so the comparison is fair:
  - Small overnight changes. Counts also drift by one or two bikes a night, mostly bikes
    breaking down or coming back. The operator's real 6am counts include that drift, so the
    plan gets the same drift.
  - The other end of the operator's moves. It loads most of its bikes outside the 37. If it
    stopped, those bikes would stay where they were and could fill those docks, and the
    stations outside that it supplies would miss theirs. `outside` replays those stations
    without the operator's moves. Bike IDs say where each bike came from and went.

Taking the best trip first is a shortcut, so `best_possible` checks it: an integer program
finds the largest expected gain any set of that many loads and drops could have.

Outputs: outputs/tables/trips_results.csv, trips_by_morning.csv, trips_routes.csv,
trips_outside.csv, trips_shortcut_check.csv
"""
import numpy as np
import pandas as pd
import pulp

import config
import censored as C
import focus as F
import morning as M
import observed as O
import solver
from planner import make_curves

H = pd.Timedelta(hours=1)
NO_VAN, OPERATOR, INSTEAD, ON_TOP = "No van", "Operator", "Instead of the operator", "On top of the operator"
REPLAYS = ("with the operator's morning moves", "no morning moves")
NONE = (np.array([], "datetime64[ns]"), np.array([], int))


# --- The rule ------------------------------------------------------------------------
def best_trips(g, start, docks, van, trips):
    """The best trip, then the best next one, and so on. g: {station: expected failures at
    every count}; start: counts to plan from; docks: usable docks. Returns the counts after
    all trips and the trips as (load at, drop at, bikes)."""
    y, out = start.astype(int).copy(), []
    for _ in range(trips):
        best = (0.0, None)
        for q in range(1, van + 1):
            cost = {i: g[i][y[i] - q] - g[i][y[i]] for i in y.index if y[i] >= q}
            gain = {j: g[j][y[j]] - g[j][y[j] + q] for j in y.index if y[j] + q <= docks[j]}
            # The cheapest and the best station can be the same one, so look at two of each
            for i in sorted(cost, key=cost.get)[:2]:
                for j in sorted(gain, key=gain.get, reverse=True)[:2]:
                    if i != j and gain[j] - cost[i] > best[0] + 1e-9:
                        best = (gain[j] - cost[i], (i, j, q))
        if best[1] is None:
            break
        i, j, q = best[1]
        y[i] -= q
        y[j] += q
        out.append(best[1])
    return y, out


def best_possible(g, start, docks, van, trips):
    """The lowest expected failures that `trips` loads and `trips` drops of at most `van` bikes
    can reach. Loads and drops need not pair up into trips here, so no plan can do better."""
    ids, m = list(start.index), pulp.LpProblem("trips", pulp.LpMinimize)
    z = {(i, y): m.add_variable(f"z_{i}_{y}", cat="Binary") for i in ids for y in range(int(docks[i]) + 1)}
    out, into, loads, drops = ({i: m.add_variable(f"{name}_{i}", 0, int(top[i]) if top is not None else trips, "Integer")
                                for i in ids} for name, top in (("out", start), ("into", docks), ("loads", None), ("drops", None)))
    m += pulp.lpSum(float(g[i][y]) * z[i, y] for i, y in z)
    for i in ids:
        levels = range(int(docks[i]) + 1)
        m += pulp.lpSum(z[i, y] for y in levels) == 1
        m += pulp.lpSum(y * z[i, y] for y in levels) == int(start[i]) - out[i] + into[i]
        m += out[i] <= van * loads[i]
        m += into[i] <= van * drops[i]
    m += pulp.lpSum(out.values()) == pulp.lpSum(into.values())
    m += pulp.lpSum(loads.values()) <= trips
    m += pulp.lpSum(drops.values()) <= trips
    return solver.solve(m, None).objective


# --- Replays ---------------------------------------------------------------------------
def every_start(draws, ops, cap):
    """{station: failures that morning for every possible 6am count}, averaged over fill-ins."""
    return {i: np.mean([F.failures_with_moves(*e.get(i, NONE), ops.get(i, []), int(cap[i]), np.arange(int(cap[i]) + 1))
                        for e in draws], axis=0) for i in cap.index}


def total(levels, y):
    return float(sum(levels[i][int(y[i])] for i in y.index))


def small_changes(night):
    """Overnight changes too small to count as an operator move."""
    net = night.observed_6am - night.no_moves_6am
    return net.where(net.abs() < config.MOVE_THRESHOLD, 0)


def demand_for(st, ev, snap, trips, periods):
    """{version: {day: [events, ...]}}, with the same draws as focus.py and planner.py."""
    out = {"Recorded": {d: [F.recorded_morning(ev, d)] for days, _ in periods for d in days}}
    for days, seed in periods:
        empty, full = C.cap_minutes(st, snap, trips, days)
        for v, by_day in C.fill(ev, st, days, empty, full, seed, C.nearby(st), with_times=True)[0].items():
            out.setdefault(v, {}).update(by_day)
    return out


# --- The other end of the operator's moves ------------------------------------------------
def traced(nights, test):
    """The bikes behind each operator move (an overnight change of MOVE_THRESHOLD or more at a
    study station), by bike ID, where the ID places the move in that night. Returns the bikes
    whose other end is outside the study set, and the share of moved bikes that was traced."""
    m = pd.read_parquet(config.PROCESSED / f"moves_{config.TRIP_YEAR}.parquet",
                        columns=["a", "b", "in_lo", "in_hi", "out_lo", "out_hi"])
    found, moved, matched = [], 0, 0
    for day in test:
        n = nights[day]
        n0, n1 = day - 24 * H + config.NIGHT_START * H, day + config.MORNING_WINDOW[0] * H
        came = m[(m.in_lo >= n0) & (m.in_hi <= n1)]
        left = m[(m.out_lo >= n0) & (m.out_hi <= n1)]
        for i, k in (n.observed_6am - n.no_moves_6am).items():
            if abs(k) < config.MOVE_THRESHOLD:
                continue
            # Brought here: without the move it stays at `a`. Taken away: `b` never gets it.
            other, change = (came.a[came.b == i], 1) if k > 0 else (left.b[left.a == i], -1)
            other = other.head(abs(k))
            moved, matched = moved + abs(k), matched + len(other)
            found += [(day, int(j), change) for j in other if j not in n.index]
    return pd.DataFrame(found, columns=["day", "station_id", "change"]), matched / moved


def outside(nights, test):
    """Failures at the stations outside the study set that the operator took bikes from, or
    brought bikes to, overnight: as they were, and if those moves hadn't happened."""
    m, share = traced(nights, test)
    print(f"operator's overnight moves: {share:.0%} of the bikes traced, {len(m) / len(test):.1f} a night with an end outside")
    listed = pd.read_csv(config.STATION_LIST).set_index("station_id")
    ids = [i for i in sorted(m.station_id.unique()) if i in listed.index]
    lo, hi = (t.tz_localize("America/Toronto").tz_convert("UTC").as_unit("ms") for t in (test[0] - 2 * 24 * H, test[-1] + 2 * 24 * H))
    s = pd.read_parquet(config.RAW / "station_snapshots" / "toronto_bikeshare_snapshots.parquet",
                        columns=["ts", "station_id", "bikes", "disabled", "docks"],
                        filters=[("station_id", "in", ids), ("ts", ">=", lo), ("ts", "<", hi)])
    s["t"] = s.ts.dt.tz_convert("America/Toronto").dt.tz_localize(None).astype("datetime64[ns]")
    s["phys"], s["usable"] = s.bikes + s.disabled, s.bikes + s.docks
    s = s.sort_values(["station_id", "t"]).reset_index(drop=True)
    st = listed.loc[sorted(s.station_id.unique())]
    ev = M.load_events(st.index)
    trips = O.Trips(ev)
    demand = demand_for(st, ev, s, trips, [(test, config.FILL_SEED + 1)])
    moves = F.morning_moves(s, trips, test)
    seen = share * m.station_id.isin(st.index).mean()              # bikes traced, and with counts at the other end
    rows = []
    for day in test:
        now = O.state_at(s, trips, day + 6 * H)
        change = m[m.day == day].groupby("station_id").change.agg(["sum", "size"])
        covered = change[change.index.isin(now.index)]
        cap = now.usable[covered.index].astype(int)
        y = np.minimum(now.bikes[covered.index], cap).astype(int)
        without = (y + covered["sum"]).clip(lower=0).clip(upper=cap).astype(int)
        for version, by_day in demand.items():
            for replay, ops in zip(REPLAYS, (F.moves_by_station(moves, day, 0.5), {})):
                f = every_start(by_day[day], ops, cap)
                rows.append(dict(day=day, version=version, replay=replay, bikes=int(covered["size"].sum()),
                                 failures=total(f, y), without_moves=total(f, without), share=seen))
    return pd.DataFrame(rows)


# --- Summary -----------------------------------------------------------------------------
def summarise(df, out):
    """Average failures a morning, and how many fewer than the operator, with a 95% bootstrap
    range over mornings. `fewer_fair` also charges the stations outside the 37."""
    rng = np.random.default_rng(config.FILL_SEED)
    key = ["day", "version", "replay"]
    ends = out.set_index(key)
    # The bikes that couldn't be traced are taken to matter as much as the ones that could
    cost = ((ends.without_moves - ends.failures) / ends.share).rename("outside")
    op = df[df.plan == OPERATOR].set_index(key).failures.rename("operator")
    none = df[df.plan == NO_VAN].set_index(key).failures.rename("none")
    x = df.join(op, on=key).join(none, on=key).join(cost, on=key)
    rows = []
    for (version, replay, plan, van, n), g in x.groupby(["version", "replay", "plan", "van", "trips"], sort=False):
        fewer = (g.operator - g.failures).to_numpy()
        fair = fewer - (g.outside.to_numpy() if plan in (INSTEAD, NO_VAN) else 0)
        pick = rng.integers(0, len(g), (10_000, len(g)))
        lo, hi = np.percentile(fair[pick].mean(axis=1), [2.5, 97.5])
        rows.append(dict(version=version, replay=replay, plan=plan, van=van, trips=n, bikes=g.bikes.mean(),
                         stops=g.stops.mean(), failures=g.failures.mean(), avoided=(g.none - g.failures).mean(),
                         fewer_than_operator=fewer.mean(), fewer_fair=fair.mean(), fair_low=lo, fair_high=hi,
                         fair_pct=100 * fair.mean() / g.operator.mean(), mornings_better=int((fair > 0).sum()),
                         from_loading=g.from_loading.mean(), from_drops=g.from_drops.mean()))
    return pd.DataFrame(rows)


def main():
    st, _ = M.load_study("downtown")
    ev = M.load_events(st.index)
    trips, snap = O.Trips(ev), O.load_snapshots(st.index)
    days = M.working_days()
    cov = O.covered_mornings(pd.Series(np.sort(snap.t.unique())), days)
    days = days[cov[days].values]
    train, test = days[days.month <= 8], days[days.month >= 9]
    nights = {d: O.overnight(st, snap, trips, d) for d in days}
    demand = demand_for(st, ev, snap, trips, [(train, config.FILL_SEED), (test, config.FILL_SEED + 1)])
    moves = F.morning_moves(snap, trips, test)

    rows, routes, shortcut = [], [], []
    for version, mornings in demand.items():
        curve = make_curves({d: [{i: x for i, (_, x) in e.items()} for e in m] for d, m in mornings.items()})
        for day in test:
            n = nights[day]
            cap, docks = n.usable_6am, n.usable_9pm
            g = {i: curve(tuple(train), i, int(docks[i])) for i in n.index}
            drift = (n.no_moves_6am + small_changes(n)).clip(lower=0).clip(upper=cap).astype(int)
            net = (n.observed_6am - n.no_moves_6am).where(lambda x: x.abs() >= config.MOVE_THRESHOLD, 0)
            states = {(NO_VAN, 0, 0): (drift, drift, 0, 0),
                      (OPERATOR, 0, 0): (drift, n.observed_6am, int(net.clip(lower=0).sum()), int((net != 0).sum()))}
            for plan, real, guess in ((INSTEAD, drift, O.forecast(nights, day)),
                                      (ON_TOP, n.observed_6am, O.forecast(nights, day, end="observed_6am"))):
                for van in config.VAN_CAPACITIES:
                    _, route = best_trips(g, guess, docks, van, max(config.VAN_TRIPS))
                    if (plan, van) == (INSTEAD, config.VAN_CAPACITY):
                        now, two = total(g, guess), total(g, best_trips(g, guess, docks, van, 2)[0])
                        shortcut.append(dict(day=day, version=version, van=van, trips=2, gain=now - two,
                                             best_possible_gain=now - best_possible(g, guess, docks, van, 2)))
                    routes += [dict(day=day, version=version, plan=plan, van=van, trip=k + 1, load=i, drop=j, bikes=q)
                               for k, (i, j, q) in enumerate(route)]
                    for t in config.VAN_TRIPS:
                        change = pd.Series(0, index=n.index)
                        for i, j, q in route[:t]:
                            change[i] -= q
                            change[j] += q
                        y = F.carry_out(real, cap, change)
                        states[(plan, van, t)] = (real, y, int((y - real).clip(lower=0).sum()), 2 * len(route[:t]))
            for replay, ops in zip(REPLAYS, (F.moves_by_station(moves, day, 0.5), {})):
                f = every_start(mornings[day], ops, cap)
                for (plan, van, t), (a, y, bikes, stops) in states.items():
                    saved = pd.Series({i: f[i][int(a[i])] - f[i][int(y[i])] for i in n.index})
                    rows.append(dict(day=day, version=version, replay=replay, plan=plan, van=van, trips=t, bikes=bikes,
                                     stops=stops, failures=total(f, y), from_loading=saved[y < a].sum(),
                                     from_drops=saved[y > a].sum()))
        print(f"{version}: done")
    df, out = pd.DataFrame(rows), outside(nights, test)
    res = summarise(df, out)
    df.round(2).to_csv(config.TABLES / "trips_by_morning.csv", index=False)
    out.round(2).to_csv(config.TABLES / "trips_outside.csv", index=False)
    res.round(2).to_csv(config.TABLES / "trips_results.csv", index=False)
    r = pd.DataFrame(routes)
    r.insert(6, "load_name", r.load.map(st.name)), r.insert(8, "drop_name", r["drop"].map(st.name))
    r.to_csv(config.TABLES / "trips_routes.csv", index=False)
    check = pd.DataFrame(shortcut)
    check.round(3).to_csv(config.TABLES / "trips_shortcut_check.csv", index=False)
    print(res.round(1).to_string(index=False))
    print(f"best trip first reaches {check.gain.sum() / check.best_possible_gain.sum():.1%} of the best possible expected gain "
          f"(worst night {(check.gain / check.best_possible_gain).min():.0%})")
    print(out.groupby(["version", "replay"], sort=False)[["bikes", "failures", "without_moves", "share"]].mean().round(2).to_string())


if __name__ == "__main__":
    main()
