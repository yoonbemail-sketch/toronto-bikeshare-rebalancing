"""Phase 8: score the full plan the way a planner would have had to make it.

Phases 4 and 4b compare the optimised plan with the operator, but not on equal terms:

  - Hindsight. The plan starts from a 6am count that already includes that night's real
    trips, and from that morning's real usable docks. Nobody knows those at 9pm.
  - No morning moves. Every policy is replayed as if no van worked after 6am, although
    the operator brings about 41 bikes to these stations between 6 and 10am. Phase 6
    showed that leaving those out makes overnight moves look better than they are.

This script removes both. A plan "known at 9pm" uses only:
  - the bikes and usable docks at each station at 9pm,
  - each station's average overnight change over the last FORECAST_NIGHTS working nights,
  - failure curves from mornings that had already happened (May-Aug, or the last
    RECENT_MORNINGS working mornings, which follows the season).
The planned moves are then applied to the counts that were really there at 6am
(focus.carry_out: a van can't load bikes that aren't there), and each morning is replayed
with and without the operator's own 6-10am moves.

The operator's morning moves are kept as they were for every policy, though they answered
the start the operator itself left. Under another start a van may find fewer bikes to load
or fewer docks to fill than it did that day; the count then stops at 0 or at capacity.

One small piece of hindsight is left, in the "last 40 mornings" plans with missing riders
added only: their Sep-Oct riders are estimated from all of Sep-Oct. Estimating them from the
40 past mornings alone changes those rows by 0.4 failures or less.

It also counts stops. "Same effort" in Phase 4 means the same number of bikes, but the
operator makes a few large drops and the plan many small ones. One version of the plan may
use no more stops than the operator did that night, and a sweep charges a cost per stop.

Outputs: outputs/tables/planner_results.csv, planner_by_morning.csv, planner_stops.csv,
planner_forecast.csv
"""
from functools import lru_cache

import numpy as np
import pandas as pd

import config
import censored as C
import focus as F
import morning as M
import observed as O
import rebalance as R

H = pd.Timedelta(hours=1)
OPERATOR = "What the operator did"
FIXED, RECENT = "May-Aug mornings", f"last {config.RECENT_MORNINGS} mornings"


def make_curves(mornings):
    """mornings: {day: [event dict, ...]}. Returns curve(days, station, usable docks)."""
    @lru_cache(maxsize=None)
    def one(day, sid, cap):
        levels, total = np.arange(cap + 1), np.zeros(cap + 1)
        for e in mornings[day]:
            fp, fr, _ = M.replay(e.get(sid, []), cap, levels)
            total += fp + fr
        return total / len(mornings[day])

    return lambda days, sid, cap: np.mean([one(d, sid, cap) for d in days], axis=0)


def plans_for(st, night, guess, curve, past, bikes, stops):
    """The 6am counts each policy ends with, before the morning starts."""
    real, cap = night.no_moves_6am, night.usable_6am
    ids = night.index

    def plan(b, docks, days, budget, **kw):
        s = st.loc[ids].assign(capacity=docks)
        g = {i: curve(days, i, int(docks[i])) for i in ids}
        return R.solve_plan(s, g, b, budget, **kw)[0]

    def known(days, budget, **kw):
        change = plan(guess, night.usable_9pm, days, budget, **kw) - guess
        return F.carry_out(real, cap, change)

    out = {("No overnight moves", 0): real, (OPERATOR, "operator"): night.observed_6am}
    for label, budget in (("operator", bikes), (50, 50)):
        out[("Plan with hindsight", label)] = plan(real, cap, past[FIXED], budget)
        out[("Plan known at 9pm", label)] = known(past[FIXED], budget)
        out[(f"Plan known at 9pm, {RECENT}", label)] = known(past[RECENT], budget)
    out[("Plan known at 9pm, operator's stops", "operator")] = known(past[FIXED], bikes, max_stops=stops)
    for cost in config.STOP_COSTS[1:]:
        out[(f"Plan known at 9pm, stop cost {cost}", 50)] = known(past[FIXED], 50, stop_cost=cost)
    return out


def summarise(df):
    """Average failures per morning, and the difference from the operator with a 95%
    bootstrap range over mornings."""
    rng = np.random.default_rng(config.FILL_SEED)
    key = ["day", "version", "replay"]
    base = df[df.policy == OPERATOR].set_index(key).failures.rename("operator")
    rows = []
    for (version, replay, policy, budget), g in df.join(base, on=key).groupby(
            ["version", "replay", "policy", "budget"], sort=False):
        d = (g.failures - g.operator).to_numpy()
        lo, hi = np.percentile(d[rng.integers(0, len(d), (10_000, len(d)))].mean(axis=1), [2.5, 97.5])
        rows.append(dict(version=version, replay=replay, policy=policy, budget=budget, moved=g.moved.mean(),
                         stops=g.stops.mean(), failures=g.failures.mean(), vs_operator=d.mean(), vs_low=lo, vs_high=hi,
                         vs_operator_pct=100 * d.mean() / g.operator.mean(), mornings_better=int((d < 0).sum())))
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

    # Demand: recorded, and with missing riders added. Test mornings use the same draws as focus.py.
    near, demand = C.nearby(st), {"Recorded": {d: [F.recorded_morning(ev, d)] for d in days}}
    for d, seed in ((train, config.FILL_SEED), (test, config.FILL_SEED + 1)):
        empty, full = C.cap_minutes(st, snap, trips, d)
        for version, by_day in C.fill(ev, st, d, empty, full, seed, near, with_times=True)[0].items():
            demand.setdefault(version, {}).update(by_day)
    moves = F.morning_moves(snap, trips, test)

    rows, errors = [], []
    for version, mornings in demand.items():
        curve = make_curves({d: [{i: x for i, (_, x) in e.items()} for e in m] for d, m in mornings.items()})
        for day in test:
            night, guess = nights[day], O.forecast(nights, day)
            if version == "Recorded":
                gap = (guess - night.no_moves_6am).abs()
                errors.append(dict(day=day, stations=len(gap), forecast_error=gap.sum(),
                                   within_3=(gap <= 3).mean(),
                                   no_change_error=(night.bikes_9pm - night.no_moves_6am).abs().sum()))
            net = night.observed_6am - night.no_moves_6am          # the operator's effort, as in observed.py
            net = net[net.abs() >= config.MOVE_THRESHOLD]
            bikes, stops = int(max(net.clip(lower=0).sum(), -net.clip(upper=0).sum())), len(net)
            past = {FIXED: tuple(train), RECENT: tuple(days[days < day][-config.RECENT_MORNINGS:])}
            ops = F.moves_by_station(moves, day, 0.5)
            for (policy, budget), y in plans_for(st, night, guess, curve, past, bikes, stops).items():
                change = y - night.no_moves_6am
                moved, visited = (bikes, stops) if policy == OPERATOR else (int(change.clip(lower=0).sum()), int((change != 0).sum()))
                for replay, o in (("no morning moves", {}), ("with the operator's morning moves", ops)):
                    f = np.mean([F.total_with_moves(e, o, night.usable_6am, y) for e in mornings[day]])
                    rows.append(dict(day=day, version=version, replay=replay, policy=policy, budget=budget,
                                     moved=moved, stops=visited, failures=f))
        print(f"{version}: done")
    df = pd.DataFrame(rows)
    df.round({"failures": 2}).to_csv(config.TABLES / "planner_by_morning.csv", index=False)
    out = summarise(df)
    sweep = out.policy.str.contains("stop cost") | ((out.policy == "Plan known at 9pm") & (out.budget == 50))
    out[sweep].round(2).to_csv(config.TABLES / "planner_stops.csv", index=False)
    out = out[~out.policy.str.contains("stop cost")]
    out.round(2).to_csv(config.TABLES / "planner_results.csv", index=False)
    err = pd.DataFrame(errors)
    err.round({"within_3": 3}).to_csv(config.TABLES / "planner_forecast.csv", index=False)
    print(out.round(1).to_string(index=False))
    print(f"forecast: off by {err.forecast_error.mean():.0f} bikes a night across {err.stations.mean():.0f} stations "
          f"(assuming no change overnight: {err.no_change_error.mean():.0f})")


if __name__ == "__main__":
    main()
