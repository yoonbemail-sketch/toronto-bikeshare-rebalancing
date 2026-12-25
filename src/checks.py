"""Checks on the published results that need no trip data: error ranges, stops, the
simplest possible forecast to compare the replay with, and the break-even value.

Reads the committed tables and the station-count archive (snapshots.py).
Outputs: outputs/tables/checks_intervals.csv, checks_summary.csv
"""
import numpy as np
import pandas as pd

import config
import years as Y

T = config.TABLES


def intervals():
    """95% bootstrap ranges of the average difference per morning, resampling mornings.
    Every pair is compared on the same 43 mornings."""
    rng = np.random.default_rng(config.FILL_SEED)
    n = pd.read_csv(T / "observed_by_night.csv", dtype={"budget": str})
    p = n.assign(key=n.policy + " | " + n.budget).pivot(index="day", columns="key", values="failures")
    operator = p["Actual 2025 operation | operator"]
    pairs = [("Optimised, same bikes as the operator, vs the operator (recorded trips, no morning moves)",
              p["Optimised, operator's effort | operator"] - operator),
             ("Optimised, 50 bikes, vs the operator (recorded trips, no morning moves)", p["Optimised | 50"] - operator),
             ("The operator vs no overnight moves (recorded trips, no morning moves)", operator - p["No overnight moves | 0"])]
    f = pd.read_csv(T / "focus_by_morning.csv").pivot(index=["version", "day"], columns="extra_bikes", values="failures")
    for version, g in f.groupby(level=0, sort=False):
        pairs.append((f"10 extra bikes vs none ({version}, no morning moves)", g[10] - g[0]))
    rows = []
    for label, d in pairs:
        lo, hi = Y.interval(d, rng)
        rows.append(dict(comparison=label, mornings=len(d), difference=d.mean(), low=lo, high=hi,
                         mornings_better=int((d < 0).sum())))
    return pd.DataFrame(rows)


def stops(out):
    """How the operator's nights and the example plan split their bikes over stations."""
    s = pd.read_csv(T / "observed_station_states.csv")
    big = s[s.operator_net.abs() >= config.MOVE_THRESHOLD]
    per_night = big.groupby("day").size().reindex(s.day.unique(), fill_value=0)
    out["operator_stops_per_night"] = per_night.mean()
    out["operator_bikes_per_stop"] = big.operator_net.abs().sum() / per_night.sum()
    change = pd.read_csv(T / "plan_example.csv").change
    out["example_plan_bikes"] = change.clip(lower=0).sum()
    out["example_plan_stops"] = (change != 0).sum()
    out["example_plan_stops_for_one_bike"] = (change.abs() == 1).sum()
    # Hindsight: how far one night's trips are from the station's average night
    drift = s.no_moves_6am - s.bikes_9pm
    out["overnight_change_not_predictable"] = (drift - drift.groupby(s.station_id).transform("mean")).abs().groupby(s.day).sum().mean()


def no_change(out):
    """Share of later snapshots within one bike of the 6am count, i.e. a forecast that the
    count never changes. Same mornings and stations as observed_validation.csv."""
    s = pd.read_csv(T / "observed_station_states.csv", parse_dates=["day"])
    b = Y.connect().execute(f"""select station_id, t, bikes from snaps
        where station_id in {Y.sql_list(s.station_id.unique())} and t >= '{config.TRIP_YEAR}-09-01'
          and t < '{config.TRIP_YEAR}-11-01' and epoch(t) - epoch(cast(t as date)) > 6 * 3600
          and epoch(t) - epoch(cast(t as date)) <= 10 * 3600""").df()
    b["day"] = b.t.dt.normalize()
    b = b.merge(s[["day", "station_id", "observed_6am"]], on=["day", "station_id"])
    hit = (b.bikes - b.observed_6am).abs() <= 1
    hour = ((b.t - b.day).dt.total_seconds() / 3600 - 6).clip(upper=3.999).astype(int) + 1
    out["no_change_comparisons"] = len(b)
    out["no_change_within_1_bike"] = hit.mean()
    for h, v in hit.groupby(hour).mean().items():
        out[f"no_change_within_1_bike_hour{h}"] = v


def break_even(out):
    """What the avoided failures are worth at most, if every one was a lost trip."""
    per_trip = config.REVENUE_2025 / config.RIDES_2025
    out["revenue_per_trip"] = per_trip
    d = pd.read_csv(T / "focus_variants.csv")          # moves picked with what is known at 9pm
    d = d[(d.version != "Recorded") & (d.case == "10 more bikes, picked at 9pm")].fewer
    out["failures_avoided_low"], out["failures_avoided_high"] = d.min(), d.max()
    out["value_per_morning_low"], out["value_per_morning_high"] = d.min() * per_trip, d.max() * per_trip


def main():
    x = intervals()
    x.round(2).to_csv(T / "checks_intervals.csv", index=False)
    print(x.round(1).to_string(index=False), "\n")
    out = {}
    stops(out)
    no_change(out)
    break_even(out)
    out = pd.Series(out)
    out.round(3).to_csv(T / "checks_summary.csv", header=["value"])
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
