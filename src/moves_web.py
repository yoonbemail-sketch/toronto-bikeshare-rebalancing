"""Data for the interactive rebalancing map (outputs/web/rebalancing_map.html).

Writes outputs/web/rebalancing_data.json: neighbourhood shapes, stations,
neighbourhood balances and flows (overnight and same-day; all moves and likely
rebalancing only), and the hour-of-day profile of moves timed to within an hour.
Reads data/processed/moves_2025.parquet and ledger_2025.parquet from moves.py.
"""
import json

import numpy as np
import pandas as pd

import config
import morning as M
from clean import load_neighbourhoods
from moves import SEASON

OUT = config.ROOT / "outputs" / "web"
GRID = 0.0004  # degrees; shapes are snapped to this grid (about 35-45 m) to keep the file small


def shape_paths():
    out = {}
    for name, paths in load_neighbourhoods().items():
        rings = []
        for p in paths:
            v = np.round(p.vertices / GRID) * GRID
            keep = np.r_[True, np.any(np.diff(v, axis=0) != 0, axis=1)]
            v = v[keep]
            if len(v) >= 4:
                rings.append([[round(x, 4), round(y, 4)] for x, y in v])
        out[name] = rings
    return out


def flows(m, n):
    od = m.groupby(["a_nbhd", "b_nbhd"]).size().rename("n").reset_index()
    od["v"] = (od.n / n).round(2)
    od = od[od.v >= 0.05]
    return [[a, b, v] for a, b, v in od[["a_nbhd", "b_nbhd", "v"]].itertuples(index=False)]


def balance(v, n):
    bal = pd.concat([v.groupby("b_nbhd").size().rename("in"), v.groupby("a_nbhd").size().rename("out"),
                     v[v.a_nbhd == v.b_nbhd].groupby("a_nbhd").size().rename("within")], axis=1).fillna(0) / n
    return {nb: [round(r["in"], 2), round(r["out"], 2), round(r["within"], 2)] for nb, r in bal.iterrows()}


def hour_profile(ops, n_days):
    h = ops.groupby([ops.event.astype(str), ops.time.dt.hour]).size().unstack(0).reindex(range(24)).fillna(0)
    return {"drop": (h["operator drop"] / n_days).round(1).tolist(),
            "removal": (h["operator removal"] / n_days).round(1).tolist()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    days = M.working_days()
    st, _ = M.load_study("downtown")
    ids = set(st.index)
    stations = pd.read_csv(config.PROCESSED / "stations.csv", index_col="station_id")

    m = pd.read_parquet(config.PROCESSED / f"moves_{config.TRIP_YEAR}.parquet")   # written by moves.py
    m = m[(m.t1 >= SEASON[0]) & (m.t1 < SEASON[1]) & m.t1.dt.normalize().isin(days)]
    views = {}
    for period, kind in (("overnight", "overnight"), ("daytime", "same day")):
        v = m[m.kind == kind]
        views[period] = v
        views[period + "_r"] = v[v.rebalancing]       # likely rebalancing: no depot station, no dropped trip
    n = {k: views[k.removesuffix("_r")].t1.dt.normalize().nunique() for k in views}

    led = pd.read_parquet(config.PROCESSED / f"ledger_{config.TRIP_YEAR}.parquet",
                          columns=["station_id", "time", "event", "time_lo", "time_hi", "likely_rebalancing"])
    ops = led[led.event.isin(["operator drop", "operator removal"])]
    timed = (ops.time_hi - ops.time_lo) <= pd.Timedelta(hours=1)   # snapshot-narrowed or a short window
    ops = ops[timed & ops.time.dt.normalize().isin(days)]
    peak = ops[(ops.event == "operator removal") & (ops.time.dt.hour == 9)].station_id.value_counts()
    n_days = int(days[(days >= SEASON[0]) & (days < SEASON[1])].size)

    summ = pd.read_csv(config.TABLES / "moves_summary.csv", index_col=0)["value"]
    facts = {k: round(float(summ[k]), 4) for k in (
        "moves_year", "overnight_km_median", "overnight_km_p90", "into_37_from_outside_share",
        "snapshot_net_rentable_per_night", "snapshot_net_docked_per_night", "inventory_within_bounds",
        "overnight_dropped_trip_share", "overnight_depot_share")}
    cent = stations.groupby("neighbourhood")[["lon", "lat"]].mean().round(5)
    data = {
        "facts": facts, "nights": n["overnight"], "days": n["daytime"], "hourDays": n_days,
        "totals": {k: round(len(v) / n[k], 1) for k, v in views.items()},
        "crossShare": {k: round(float((v.a_nbhd != v.b_nbhd).mean()), 3) for k, v in views.items()},
        "shapes": shape_paths(),
        "cent": {nb: [r.lon, r.lat] for nb, r in cent.iterrows()},
        "nb": {k: balance(v, n[k]) for k, v in views.items()},
        "flows": {k: flows(v, n[k]) for k, v in views.items()},
        "stations": [{"name": r["name"], "lon": round(r.lon, 5), "lat": round(r.lat, 5), "core": sid in ids}
                     for sid, r in stations.iterrows() if sid in set(m.a) | set(m.b)],
        "hours": {"all": hour_profile(ops, n_days),
                  "r": hour_profile(ops[ops.likely_rebalancing.fillna(False).astype(bool)], n_days),
                  "timedShare": round(float(timed.mean()), 3),
                  "peakStation": stations.loc[peak.index[0], "name"],
                  "peakShare": round(float(peak.iloc[0] / peak.sum()), 2),
                  "peakTop4Share": round(float(peak.iloc[:4].sum() / peak.sum()), 2)},
    }
    path = OUT / "rebalancing_data.json"
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    print(path, f"{path.stat().st_size / 1e3:.0f} KB", data["totals"], data["nights"], data["days"])


if __name__ == "__main__":
    main()
