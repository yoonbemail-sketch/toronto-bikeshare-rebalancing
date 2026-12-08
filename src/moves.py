"""Phase 5: where the operator moves bikes from and to, from bike IDs.

Every trip records which bike was ridden. If a bike's trip ends at station A and
its next trip starts at station B, someone moved it from A to B in between: a
van, a valet crew or a repair. Snapshots (Phase 4) show how many bikes a station
gained or lost without a trip; bike IDs show where those bikes went.

1. Moves: consecutive trips of the same bike that don't connect. Classified as
   overnight (left after MOVE_EVENING, ridden next working morning before the
   end of MORNING_WINDOW), same day, other within MOVE_IDLE_MAX_H, or long idle
   (likely repair or storage, left out of rebalancing totals). Moves that touch
   a depot station, or that contain a trip the cleaning step dropped, are
   flagged; the rest are "likely rebalancing". Broken bikes taken for repair
   and put back within a day still look like moves and can't be separated.
2. Station ledger: every pickup, return, operator removal, operator drop and
   snapshot at every station, in time order (data/processed/ledger_2025.parquet).
   A move happened at some time between the two rides; where the station's
   snapshots show an unexplained change of the right sign inside that window,
   the move is placed in that snapshot interval.
3. Bike-level inventory: a bike is certainly at a station between being returned
   and next taken there, and possibly at either end of a move window. Those
   bounds are compared with the bikes docked in each snapshot (rentable plus
   disabled), a check that uses no snapshot data to build the bounds.
4. Check against Phase 4: overnight moves into and out of the 37 modelled
   stations vs the snapshot-based operator moves in observed.py.
5. Flows: overnight moves by neighbourhood, into and out of the 37 stations,
   distances, and each area's nightly balance.

Outputs: outputs/tables/moves_*.csv, outputs/figures/moves_overnight_flows.png,
data/processed/moves_2025.parquet (one row per move), data/processed/ledger_2025.parquet
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import clean
import config
import morning as M
import observed as O
import routing
from clean import load_neighbourhoods
from eda import BLUE, ORANGE, INK, INK2, MUTED, SURFACE, save

H = pd.Timedelta(hours=1)
SEASON = (pd.Timestamp(f"{config.TRIP_YEAR}-05-01"), pd.Timestamp(f"{config.TRIP_YEAR}-11-01"))
FAR_PAST, FAR_FUTURE = pd.Timestamp("2000-01-01"), pd.Timestamp("2100-01-01")


# --- 1. Moves ---------------------------------------------------------------------
def load_trips():
    t = pd.read_parquet(config.PROCESSED / f"trips_{config.TRIP_YEAR}.parquet",
                        columns=["bike_id", "start_id", "end_id", "start_time", "end_time",
                                 "start_neighbourhood", "end_neighbourhood"])
    t = t.dropna(subset=["bike_id"])
    for c in ("start_time", "end_time"):
        t[c] = t[c].astype("datetime64[ns]")
    return t.sort_values(["bike_id", "start_time"], kind="stable").reset_index(drop=True)


def bike_gaps(t):
    """Each bike's time between consecutive trips: left at a (t0), next taken at b (t1)."""
    i = np.flatnonzero(t.bike_id.values[1:] == t.bike_id.values[:-1])
    g = pd.DataFrame({
        "bike_id": t.bike_id.values[i],
        "a": t.end_id.values[i], "t0": t.end_time.values[i],
        "b": t.start_id.values[i + 1], "t1": t.start_time.values[i + 1],
        "a_nbhd": t.end_neighbourhood.values[i], "b_nbhd": t.start_neighbourhood.values[i + 1]})
    overlap = g.t1 < g.t0                       # next trip starts before this one ends: a data error
    g = g[~overlap].reset_index(drop=True)
    g["idle_h"] = (g.t1 - g.t0) / H
    g["moved"] = g.a != g.b
    return g, int(overlap.sum())


def dropped_trips(t_ids):
    """Trips in the raw files that cleaning dropped (no end station, under 60 s, over 24 h)."""
    raw = clean.load_trips(config.TRIP_YEAR)
    d = raw[~raw.trip_id.isin(t_ids) & raw.bike_id.notna() & raw.start_time.notna()]
    return d[["bike_id", "start_time"]]


def flag_moves(m, d):
    """dropped_trip: a dropped trip of the same bike starts inside the move window, so the
    'move' may be a ride that wasn't kept. depot: the move starts or ends at a depot station."""
    hit = np.zeros(len(m), bool)
    times = {k: np.sort(v.start_time.to_numpy("datetime64[ns]")) for k, v in d.groupby("bike_id")}
    t0, t1 = m.t0.to_numpy("datetime64[ns]"), m.t1.to_numpy("datetime64[ns]")
    for k, idx in m.groupby("bike_id").indices.items():
        s = times.get(k)
        if s is not None:
            hit[idx] = np.searchsorted(s, t1[idx], "right") > np.searchsorted(s, t0[idx], "left")
    depot = (m.a.isin(config.MOVE_DEPOT_STATIONS) | m.b.isin(config.MOVE_DEPOT_STATIONS)).to_numpy()
    return m.assign(dropped_trip=hit, depot=depot, rebalancing=~hit & ~depot)


def classify(m, days):
    nd = m.t1.dt.normalize()
    overnight = (nd.isin(days) & (m.t1.dt.hour < config.MORNING_WINDOW[1])
                 & (m.t0 >= nd - pd.Timedelta(hours=24 - config.MOVE_EVENING)))
    same_day = m.t0.dt.normalize() == nd
    return np.select([m.idle_h > config.MOVE_IDLE_MAX_H, overnight, same_day],
                     ["long idle", "overnight", "same day"], "other within 24 h")


def add_distance(m, stations):
    """Straight-line km between the two stations (NaN if one isn't in the station feed)."""
    ids = stations.index.to_numpy()
    d = routing.distances(stations.lat.to_numpy(), stations.lon.to_numpy()) / config.ROAD_CIRCUITY
    pos = pd.Series(np.arange(len(ids)), index=ids)
    ia, ib = pos.reindex(m.a).to_numpy(), pos.reindex(m.b).to_numpy()
    ok = ~(np.isnan(ia) | np.isnan(ib))
    km = np.full(len(m), np.nan)
    km[ok] = d[ia[ok].astype(int), ib[ok].astype(int)]
    return km


# --- 2. Narrow move times with snapshots ---------------------------------------
def range_argmax(v, lo, hi):
    """Index of the largest v[lo..hi] (inclusive) for each query, via a sparse table."""
    n = len(v)
    table = [np.arange(n)]
    j = 1
    while (1 << j) <= n:
        prev, half = table[-1], 1 << (j - 1)
        a, b = prev[: n - (1 << j) + 1], prev[half: half + n - (1 << j) + 1]
        table.append(np.where(v[a] >= v[b], a, b))
        j += 1
    k = np.floor(np.log2(hi - lo + 1)).astype(int)
    out = np.empty(len(lo), int)
    for kk in np.unique(k):
        q = k == kk
        a, b = table[kk][lo[q]], table[kk][hi[q] - (1 << kk) + 1]
        out[q] = np.where(v[a] >= v[b], a, b)
    return out


def unexplained(snap, trips):
    """Consecutive snapshots at most an hour apart, per station: change in bikes
    docked (rentable + disabled) minus net recorded trips."""
    s = snap.sort_values(["station_id", "t"])
    s = s.assign(prev_t=s.groupby("station_id").t.shift(), d=s.groupby("station_id").phys.diff())
    s = s.dropna(subset=["prev_t"])
    s = s[(s.t - s.prev_t) <= H]
    s["u"] = s.d - np.concatenate([trips.net(sid, g.prev_t, g.t) for sid, g in s.groupby("station_id", sort=False)])
    return s[["station_id", "prev_t", "t", "u"]]


def narrow(m, u):
    """For each move, the snapshot interval inside its window with the largest
    unexplained loss at the origin and gain at the destination. Adds lo/hi bounds
    per end (the whole window where no interval of the right sign overlaps it)."""
    for end, sign, sid_col in (("out", -1, "a"), ("in", 1, "b")):
        lo, hi = m.t0.to_numpy().copy(), m.t1.to_numpy().copy()
        found = np.zeros(len(m), bool)
        for sid, g in u.groupby("station_id"):
            rows = np.flatnonzero(m[sid_col].to_numpy() == sid)
            if not len(rows):
                continue
            plo, phi, v = g.prev_t.to_numpy(), g.t.to_numpy(), sign * g.u.to_numpy()
            # intervals overlapping [t0, t1]
            l = np.searchsorted(phi, m.t0.to_numpy()[rows], side="right")
            r = np.searchsorted(plo, m.t1.to_numpy()[rows], side="left") - 1
            ok = l <= r
            if not ok.any():
                continue
            k = range_argmax(v.astype(float), l[ok], r[ok])
            good = v[k] >= 1
            rr = rows[ok][good]
            lo[rr] = np.maximum(plo[k[good]], m.t0.to_numpy()[rr])
            hi[rr] = np.minimum(phi[k[good]], m.t1.to_numpy()[rr])
            found[rr] = True
        m[f"{end}_lo"], m[f"{end}_hi"], m[f"{end}_narrowed"] = lo, hi, found
    return m


def build_ledger(t, m, snap):
    """Every event at every station in the season, in time order."""
    lo, hi = SEASON
    p = t[(t.start_time >= lo) & (t.start_time < hi)]
    r = t[(t.end_time >= lo) & (t.end_time < hi)]
    mid = lambda a, b: a + (b - a) / 2  # noqa: E731
    parts = [
        pd.DataFrame({"station_id": p.start_id, "time": p.start_time, "event": "pickup",
                      "bike_id": p.bike_id, "source": "trips"}),
        pd.DataFrame({"station_id": r.end_id, "time": r.end_time, "event": "return",
                      "bike_id": r.bike_id, "source": "trips"}),
        pd.DataFrame({"station_id": m.a, "time": mid(m.out_lo, m.out_hi), "time_lo": m.out_lo,
                      "time_hi": m.out_hi, "event": "operator removal", "bike_id": m.bike_id,
                      "other_station": m.b, "likely_rebalancing": m.rebalancing, "source": "bike chain"}),
        pd.DataFrame({"station_id": m.b, "time": mid(m.in_lo, m.in_hi), "time_lo": m.in_lo,
                      "time_hi": m.in_hi, "event": "operator drop", "bike_id": m.bike_id,
                      "other_station": m.a, "likely_rebalancing": m.rebalancing, "source": "bike chain"}),
        pd.DataFrame({"station_id": snap.station_id, "time": snap.t, "event": "snapshot",
                      "bikes_docked": snap.phys, "source": "snapshots"}),
    ]
    led = pd.concat(parts, ignore_index=True)
    led = led[(led.time >= lo) & (led.time < hi)]
    led["event"] = led.event.astype("category")
    led["source"] = led.source.astype("category")
    return led.sort_values(["station_id", "time"], kind="stable").reset_index(drop=True)


# --- 3. Bike-level inventory --------------------------------------------------------
def inventory_bounds(t, g, snap):
    """Bikes at each station at each snapshot, from bike IDs only. lo: bikes
    returned there and next taken there within MOVE_IDLE_MAX_H. hi: lo plus bikes
    that may be there (either end of a move window; a longer stay, during which
    the bike may have gone for repair and come back; before a bike's first trip,
    after its last)."""
    first, last = t.groupby("bike_id").head(1), t.groupby("bike_id").tail(1)
    short = g.idle_h <= config.MOVE_IDLE_MAX_H
    stay, long_stay, mv = g[~g.moved & short], g[~g.moved & ~short], g[g.moved]

    def deltas(intervals):
        out = []
        for sid, a, b in intervals:
            out += [pd.DataFrame({"station_id": sid.to_numpy().astype("int64"), "time": a, "d": 1}),
                    pd.DataFrame({"station_id": sid.to_numpy().astype("int64"), "time": b, "d": -1})]
        d = pd.concat(out, ignore_index=True)
        d["time"] = d.time.astype("datetime64[ns]")
        d = d.sort_values(["time"], kind="stable")
        d["count"] = d.groupby("station_id").d.cumsum()
        return d[["station_id", "time", "count"]]

    sure = deltas([(stay.a, stay.t0.to_numpy(), stay.t1.to_numpy())])
    maybe = deltas([(mv.a, mv.t0.to_numpy(), mv.t1.to_numpy()), (mv.b, mv.t0.to_numpy(), mv.t1.to_numpy()),
                    (long_stay.a, long_stay.t0.to_numpy(), long_stay.t1.to_numpy()),
                    (first.start_id, np.full(len(first), FAR_PAST), first.start_time.to_numpy()),
                    (last.end_id, last.end_time.to_numpy(), np.full(len(last), FAR_FUTURE))])
    s = snap[(snap.t >= SEASON[0]) & (snap.t < SEASON[1])][["station_id", "t", "phys"]].sort_values("t")
    s = s.rename(columns={"t": "time"}).astype({"station_id": "int64"})
    for name, d in (("lo", sure), ("maybe", maybe)):
        s = pd.merge_asof(s, d.rename(columns={"count": name}), on="time", by="station_id",
                          direction="backward")
        s[name] = s[name].fillna(0).astype(int)
    s["hi"] = s.lo + s.maybe
    s["within"] = (s.phys >= s.lo) & (s.phys <= s.hi)
    s["miss"] = np.where(s.phys < s.lo, s.lo - s.phys, np.where(s.phys > s.hi, s.phys - s.hi, 0))
    return s


# --- 4. Check against the snapshot method (observed.py) ---------------------------
def snapshot_net(snap, trips, ids, t0, t1, col):
    """Per station: unexplained change in `col` from t0 to t1, i.e. the count at
    t1 minus the count at t0 minus net recorded trips, using the nearest snapshot
    within SNAPSHOT_MAX_AGE of each time (moved to it with the trips, as in
    observed.state_at). Stations without a close snapshot at both ends are left out."""
    age = pd.Timedelta(minutes=config.SNAPSHOT_MAX_AGE)
    vals = []
    for when in (t0, t1):
        w = snap[snap.station_id.isin(ids) & (snap.t >= when - age) & (snap.t <= when + age)]
        w = w.loc[(w.t - when).abs().groupby(w.station_id).idxmin()]
        adj = [trips.net(r.station_id, r.t, when) if r.t <= when else -trips.net(r.station_id, when, r.t)
               for r in w.itertuples()]
        vals.append(pd.Series(w[col].to_numpy() + np.array(adj, dtype=float), index=w.station_id))
    common = vals[0].index.intersection(vals[1].index)
    net = pd.Series([float(trips.net(s, t0, t1)) for s in common], index=common)
    return vals[1][common] - vals[0][common] - net


def check_phase4(m, snap, trips, ids, test):
    """Per modelled station and test night (9pm to 6am): bike-chain drops minus
    removals placed in that night, vs the snapshots' unexplained change in
    rentable bikes (what observed.py uses) and in all docked bikes (rentable +
    disabled), which is what the bike chains count."""
    rows = []
    for day in test:
        n0, n1 = day - 24 * H + config.NIGHT_START * H, day + config.MORNING_WINDOW[0] * H
        drop = m[m.b.isin(ids) & (m.in_lo >= n0) & (m.in_hi <= n1)].groupby("b").size()
        rem = m[m.a.isin(ids) & (m.out_lo >= n0) & (m.out_hi <= n1)].groupby("a").size()
        rows.append(pd.DataFrame({
            "day": day, "station_id": list(ids),
            "chain_drops": drop.reindex(ids, fill_value=0).values,
            "chain_removals": rem.reindex(ids, fill_value=0).values,
            "snapshot_net_rentable": snapshot_net(snap, trips, ids, n0, n1, "bikes").reindex(ids).values,
            "snapshot_net_docked": snapshot_net(snap, trips, ids, n0, n1, "phys").reindex(ids).values}))
    c = pd.concat(rows, ignore_index=True).dropna()
    c["chain_net"] = c.chain_drops - c.chain_removals
    return c


# --- Chart -----------------------------------------------------------------------
def plot_flows(od, stations, study, n_nights):
    shapes = load_neighbourhoods()
    cent = stations.groupby("neighbourhood")[["lat", "lon"]].mean()
    top = od[od.a_nbhd != od.b_nbhd].nlargest(25, "bikes")
    fig, ax = plt.subplots(figsize=(10, 8))
    for paths in shapes.values():
        for p in paths:
            ax.fill(*p.vertices.T, color="#f0efec", ec="#d6d4cc", lw=0.4)
    ax.scatter(study.lon, study.lat, s=14, color=INK, zorder=3, label="37 modelled stations")
    wmax = top.bikes.max() / n_nights
    for r in top.itertuples():
        if r.a_nbhd not in cent.index or r.b_nbhd not in cent.index:
            continue
        a, b = cent.loc[r.a_nbhd], cent.loc[r.b_nbhd]
        w = r.bikes / n_nights
        ax.annotate("", xy=(b.lon, b.lat), xytext=(a.lon, a.lat), zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=0.6 + 5 * w / wmax, alpha=0.75,
                                    shrinkA=2, shrinkB=2, connectionstyle="arc3,rad=0.15"))
    used = set(top.a_nbhd) | set(top.b_nbhd)
    for nb in used & set(cent.index):
        ax.text(cent.loc[nb].lon, cent.loc[nb].lat, nb.split("-")[0], fontsize=6.5, color=INK2,
                ha="center", va="bottom", zorder=4)
    lon = cent.loc[list(used & set(cent.index))].lon
    lat = cent.loc[list(used & set(cent.index))].lat
    ax.set(xlim=(lon.min() - 0.02, lon.max() + 0.02), ylim=(lat.min() - 0.012, lat.max() + 0.012),
           aspect=1 / np.cos(np.radians(43.65)))
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.plot([], [], color=BLUE, lw=3, label=f"Bikes moved overnight (widest ≈ {wmax:.0f} per night)")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("The 25 largest overnight bike moves between neighbourhoods\n"
                 "From bike IDs: last ride ended in one area, next ride the following working morning "
                 "started in another (May–Oct 2025)", loc="left", fontsize=11)
    save(fig, "moves_overnight_flows.png")


def main():
    days = M.working_days()
    test = days[days.month >= 9]
    st, valet = M.load_study("downtown")
    ids = list(st.index)
    stations = pd.read_csv(config.PROCESSED / "stations.csv", index_col="station_id")

    print("1. Moves from bike IDs")
    t = load_trips()
    g, n_overlap = bike_gaps(t)
    m = g[g.moved].copy()
    m["kind"] = classify(m, days)
    m["km"] = add_distance(m, stations)
    kept = pd.read_parquet(config.PROCESSED / f"trips_{config.TRIP_YEAR}.parquet", columns=["trip_id"]).trip_id
    m = flag_moves(m.reset_index(drop=True), dropped_trips(set(kept.dropna())))
    in_season = (m.t1 >= SEASON[0]) & (m.t1 < SEASON[1])
    summary = {"trips": len(t), "bikes": t.bike_id.nunique(), "overlapping_trip_pairs_dropped": n_overlap,
               "consecutive_pairs": len(g), "moves_year": len(m), "moves_share_of_pairs": len(m) / len(g),
               "moves_season": int(in_season.sum())}
    by_kind = (m[in_season].groupby("kind").agg(moves=("bike_id", "size"), median_idle_h=("idle_h", "median"),
                                                 median_km=("km", "median"), p90_km=("km", lambda x: x.quantile(.9)))
               .assign(share=lambda d: d.moves / d.moves.sum()))
    by_kind.round(3).to_csv(config.TABLES / "moves_by_kind.csv")
    print(by_kind.round(2).to_string())

    print("2. Station ledger and move timing")
    all_ids = sorted(set(t.start_id) | set(t.end_id))
    ev = M.load_events(all_ids)
    trips = O.Trips(ev)
    snap = O.load_snapshots(all_ids)
    u = unexplained(snap, trips)
    m = narrow(m.reset_index(drop=True), u)
    sm = m[(m.t1 >= SEASON[0]) & (m.t1 < SEASON[1]) & (m.kind != "long idle")]
    summary["season_moves_origin_timed_by_snapshots"] = sm.out_narrowed.mean()
    summary["season_moves_destination_timed_by_snapshots"] = sm.in_narrowed.mean()
    led = build_ledger(t, m[m.kind != "long idle"], snap)
    led.to_parquet(config.PROCESSED / f"ledger_{config.TRIP_YEAR}.parquet", index=False)
    m.drop(columns=["moved"]).to_parquet(config.PROCESSED / f"moves_{config.TRIP_YEAR}.parquet", index=False)
    summary["ledger_rows"] = len(led)
    print(led.event.value_counts().to_string())

    print("3. Bike-level inventory vs snapshots")
    inv = inventory_bounds(t, g, snap)
    summary["inventory_snapshots"] = len(inv)
    summary["inventory_within_bounds"] = inv.within.mean()
    summary["inventory_within_bounds_or_1"] = (inv.miss <= 1).mean()
    summary["inventory_median_bound_width"] = (inv.hi - inv.lo).median()
    summary["inventory_above_hi_share"] = (inv.phys > inv.hi).mean()
    summary["inventory_below_lo_share"] = (inv.phys < inv.lo).mean()
    i37 = inv[inv.station_id.isin(ids)]
    summary["inventory_within_bounds_37"] = i37.within.mean()
    per = inv.groupby("station_id").agg(snapshots=("within", "size"), within=("within", "mean"))
    per["above_hi"] = (inv.phys > inv.hi).groupby(inv.station_id).mean()
    per["below_lo"] = (inv.phys < inv.lo).groupby(inv.station_id).mean()
    per["median_width"] = (inv.hi - inv.lo).groupby(inv.station_id).median()
    per.join(stations.name).round(3).to_csv(config.TABLES / "moves_inventory_check.csv")
    print({k: round(v, 3) for k, v in summary.items() if k.startswith("inventory")})

    print("4. Check against the snapshot method at the 37 stations")
    on = m[(m.kind == "overnight") & m.t1.dt.normalize().isin(days)]
    n_nights = on.t1.dt.normalize().nunique()
    summary["overnight_moves_per_working_night"] = len(on) / n_nights
    summary["overnight_dropped_trip_share"] = on.dropped_trip.mean()
    summary["overnight_depot_share"] = on.depot.mean()
    summary["overnight_rebalancing_per_working_night"] = on.rebalancing.sum() / n_nights
    tn = on[on.t1.dt.normalize().isin(test)]
    summary["test_nights_moved_into_37_per_night"] = tn.b.isin(ids).sum() / len(test)
    summary["test_nights_moved_out_of_37_per_night"] = tn.a.isin(ids).sum() / len(test)
    summary["into_37_from_outside_share"] = (~on[on.b.isin(ids)].a.isin(ids)).mean()
    c = check_phase4(m[m.kind != "long idle"], snap, trips, ids, test)
    c.round(2).to_csv(config.TABLES / "moves_check_phase4.csv", index=False)
    nights = c.day.nunique()
    summary["check_station_nights"] = len(c)
    summary["chain_drops_9pm_6am_per_night"] = c.chain_drops.sum() / nights
    summary["chain_removals_9pm_6am_per_night"] = c.chain_removals.sum() / nights
    summary["chain_net_per_night"] = c.chain_net.sum() / nights
    for kind in ("rentable", "docked"):
        col = f"snapshot_net_{kind}"
        summary[f"snapshot_net_{kind}_per_night"] = c[col].sum() / nights
        summary[f"station_night_corr_chain_vs_{kind}"] = c.chain_net.corr(c[col])
        moved = c[col].abs() >= config.MOVE_THRESHOLD
        summary[f"same_sign_when_{kind}_moved_3plus"] = (np.sign(c.chain_net) == np.sign(c[col]))[moved].mean()
    print({k: round(v, 3) for k, v in summary.items() if "37" in k or "phase4" in k or "chain" in k or "station_night" in k})

    print("5. Flows")
    od = on.groupby(["a_nbhd", "b_nbhd"]).size().rename("bikes").reset_index()
    od["per_night"] = od.bikes / n_nights
    od.sort_values("bikes", ascending=False).round(2).to_csv(config.TABLES / "moves_overnight_od.csv", index=False)
    summary["overnight_same_neighbourhood_share"] = (on.a_nbhd == on.b_nbhd).mean()
    summary["overnight_km_median"] = on.km.median()
    summary["overnight_km_p90"] = on.km.quantile(.9)
    summary["overnight_within_1km_share"] = (on.km <= 1).mean()
    summary["overnight_over_3km_share"] = (on.km > 3).mean()
    d37 = pd.concat([
        on[on.b.isin(ids)].groupby("a_nbhd").size().rename("into_37_from"),
        on[on.a.isin(ids)].groupby("b_nbhd").size().rename("out_of_37_to")], axis=1).fillna(0) / n_nights
    d37.sort_values("into_37_from", ascending=False).round(2).to_csv(config.TABLES / "moves_downtown37.csv",
                                                                     index_label="neighbourhood")
    bal = pd.concat([on.groupby("b_nbhd").size().rename("dropped"),
                     on.groupby("a_nbhd").size().rename("removed")], axis=1).fillna(0) / n_nights
    bal["net"] = bal.dropped - bal.removed
    r = on[on.rebalancing]
    bal["net_likely_rebalancing"] = (r.groupby("b_nbhd").size().reindex(bal.index, fill_value=0)
                                     - r.groupby("a_nbhd").size().reindex(bal.index, fill_value=0)) / n_nights
    bal.sort_values("net").round(2).to_csv(config.TABLES / "moves_balance.csv", index_label="neighbourhood")
    print(d37.sort_values("into_37_from", ascending=False).round(1).head(8).to_string())
    print(bal.sort_values("net").round(1).iloc[np.r_[0:5, -5:0]].to_string())
    plot_flows(od, stations, st, n_nights)

    pd.Series(summary).to_csv(config.TABLES / "moves_summary.csv", header=["value"])
    print(pd.Series(summary).round(3).to_string())


if __name__ == "__main__":
    main()
