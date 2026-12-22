"""Phase 6b: when a station started the morning with more bikes, did more people ride?

The missing-rider estimate (censored.py) assumes demand while a station is empty is
the station's usual demand at that time. The operator left different numbers of
bikes on different mornings, which allows a check: split each station's mornings at
its median observed 6am count, separately for May-Aug and Sep-Oct, and compare
  - recorded pickups, which are measured, and
  - estimated missed pickups.
If the estimate is right, recorded pickups rise by about as much as missed pickups
fall, and their sum stays level.

Pickups are divided by how busy that morning was at the other modelled stations.
Mornings at exactly the median are left out. Stations with no bike for less than
NATURAL_MIN_EMPTY of the period's minutes are left out of the average.

The mornings were not chosen at random: the operator may leave more bikes when it
expects more riders. The check also says nothing about riders who would come back
over months if a station became reliable.

Outputs: outputs/tables/natural_stations.csv, natural_summary.csv
"""
import numpy as np
import pandas as pd

import config
import censored as C
import morning as M
import observed as O

H = pd.Timedelta(hours=1)
COLS = ["bikes_6am", "empty_share", "recorded_pickups", "missed_pickups", "total_pickups"]


def mornings(st, ev, snap, trips, days, period):
    empty, _ = C.cap_minutes(st, snap, trips, days)
    pick, _ = C.minute_counts(ev, st, days)
    recorded, missed = pick.sum(axis=2), (C.demand_rate(pick, empty) * empty).sum(axis=2)
    others = recorded.sum(axis=1, keepdims=True) - recorded     # that morning, without the station itself
    busy = others / others.mean(axis=0)
    rows = []
    for a, day in enumerate(days):
        bikes = O.state_at(snap, trips, day + 6 * H).bikes
        for j, i in enumerate(st.index):
            if i in bikes.index:
                rows.append((period, day, i, int(bikes[i]), empty[a, j].mean(),
                             recorded[a, j] / busy[a, j], missed[a, j] / busy[a, j]))
    x = pd.DataFrame(rows, columns=["period", "day", "station_id"] + COLS[:4])
    x["total_pickups"] = x.recorded_pickups + x.missed_pickups
    return x


def main():
    st, _ = M.load_study("downtown")
    ev = M.load_events(st.index)
    trips, snap = O.Trips(ev), O.load_snapshots(st.index)
    days = M.working_days()
    days = days[O.covered_mornings(pd.Series(np.sort(snap.t.unique())), days)[days].values]
    x = pd.concat([mornings(st, ev, snap, trips, d, p) for p, d in
                   (("May-Aug", days[days.month <= 8]), ("Sep-Oct", days[days.month >= 9]))],
                  ignore_index=True)

    key = ["period", "station_id"]
    median = x.groupby(key).bikes_6am.transform("median")
    x["start"] = np.select([x.bikes_6am > median, x.bikes_6am < median], ["more", "fewer"], "median")
    often_empty = x.groupby(key).empty_share.transform("mean") >= config.NATURAL_MIN_EMPTY
    g = x[x.start != "median"].assign(often_empty=often_empty).groupby(key + ["start"])
    per = g[COLS].mean()
    per["mornings"], per["often_empty"] = g.size(), g.often_empty.first()
    out = per.reset_index()
    out.insert(2, "name", st.name.reindex(out.station_id).values)
    out.round(3).to_csv(config.TABLES / "natural_stations.csv", index=False)

    wide = per[per.often_empty][COLS].unstack("start")
    diff = pd.DataFrame({c: wide[c]["more"] - wide[c]["fewer"] for c in COLS})
    by = diff.groupby(level="period")
    summary = by.mean().add_suffix("_change").join(by.sem().add_suffix("_se"))
    summary["stations"] = by.size()
    summary["stations_recorded_up"] = by.recorded_pickups.apply(lambda s: int((s > 0).sum()))
    summary.round(2).to_csv(config.TABLES / "natural_summary.csv")
    print(out[out.station_id == 7030].round(2).to_string(index=False))
    print(summary.round(2).T.to_string())


if __name__ == "__main__":
    main()
