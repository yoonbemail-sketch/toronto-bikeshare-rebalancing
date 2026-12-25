"""Phase 7: does the 2025 finding hold in other years, and is the study looking at the right stations?

Everything here is measured from the station-count archive (snapshots.py). There is no
model, no estimate of missing riders and no trip data. All figures are working days,
6-10am, unless a table says otherwise. "Fall" is September-October, the same months as
the 2025 test set.

1. years_stations.csv        Four key stations each fall: time with no bike, time with no free
                             dock, bikes at 6am, docks.
2. years_start.csv           Bay / Wellesley each fall: mornings grouped by the bikes there at 6am,
                             and the time with no bike in each group.
3. years_months.csv          Bay / Wellesley by month, and the chart of it for the README and the post
                             (outputs/figures/bay_wellesley_by_month.svg, and _ko.svg in Korean).
4. years_deliveries.csv      When bikes arrive in blocks of FILL_BLOCK or more at Bay / Wellesley.
5. years_neighbourhoods.csv  Every downtown station, by neighbourhood: time with no bike, and how
                             many are emptier than Bay / Wellesley. years_downtown_2025.csv lists them.
6. years_time_of_day.csv     The donor stations and Bay / Wellesley through the whole day, fall 2025.

Snapshots come about every 16 minutes in 2024-25, less often in summer 2026 and about
once a minute from 30 September 2026. Shares are therefore averaged within 15-minute
slots first, then within each morning, then across mornings, so every slot and every
morning counts once however many snapshots it has.

Neighbourhoods use the City boundaries saved with the map (outputs/web), which are
rounded to about 40 m. They give the same answer as the full boundaries at all 40 study
stations.

Usage: python years.py      (about a minute; downloads the 1.3 GB archive if it isn't there yet.
                             Needs none of the City's trip files.)
"""
import json

import duckdb
import numpy as np
import pandas as pd

import config
from download import download

ARCHIVE = config.RAW / "station_snapshots" / "toronto_bikeshare_snapshots.parquet"
KEY = {7030: "Bay St / Wellesley St W", 7168: "Queens Quay / Yonge St",
       7788: "Queens Quay E / Lower Jarvis St", 7076: "York St / Queens Quay W"}
FERRY = config.FOCUS_SKIP_DONOR
DAY_PARTS = [("6-10am", 6, 10), ("10am-1pm", 10, 13), ("1-4pm", 13, 16), ("4-7pm", 16, 19), ("7pm-midnight", 19, 24)]
START_GROUPS = {"0-2": (0, 2), "3-9": (3, 9), "10 or more": (10, 999)}


def connect():
    """DuckDB view of the archive in local time. A 1.3 GB file with 270 million rows:
    DuckDB reads only the columns and row groups a query needs, so it never loads whole."""
    con = duckdb.connect()
    con.execute("set timezone = 'UTC'")
    con.execute(f"""create view snaps as
        select station_id, ts at time zone 'America/Toronto' as t, bikes, docks, capacity,
               trim(name) as name, lat, lon
        from read_parquet('{ARCHIVE}')""")
    con.register("holidays", pd.DataFrame({"d": pd.to_datetime(config.HOLIDAYS).date}))
    return con


def daily_shares(con, where, start=6, end=10):
    """Share of [start, end) with no bike and with no free dock, per station and working day."""
    d = con.execute(f"""
        with s as (
            select station_id, cast(t as date) as day,
                   (hour(t) * 60 + minute(t)) // {config.FILL_SLOT} as slot,
                   avg((bikes = 0)::int) as no_bike, avg((docks = 0)::int) as no_dock
            from snaps
            where {where} and hour(t) >= {start} and hour(t) < {end}
              and dayofweek(t) between 1 and 5 and cast(t as date) not in (select d from holidays)
            group by all)
        select station_id, day, avg(no_bike) as no_bike, avg(no_dock) as no_dock
        from s group by all order by station_id, day""").df()
    d["day"] = pd.to_datetime(d.day)
    return d


def six_am(con, ids):
    """Bikes and docks at 6am: the snapshot nearest to 6:00, at most SNAPSHOT_MAX_AGE minutes away."""
    d = con.execute(f"""
        with s as (
            select station_id, cast(t as date) as day, bikes, capacity,
                   abs(epoch(t) - epoch(cast(t as date)) - 6 * 3600) / 60 as gap
            from snaps where station_id in {sql_list(ids)} and hour(t) in (5, 6))
        select station_id, day, arg_min(bikes, gap) as bikes_6am, arg_min(capacity, gap) as dock_count
        from s where gap <= {config.SNAPSHOT_MAX_AGE} group by all""").df()
    d["day"] = pd.to_datetime(d.day)
    return d


def sql_list(ids):
    return "(" + ", ".join(str(int(i)) for i in ids) + ")"


def in_fall(d):
    return d[d.day.dt.month.isin(config.FALL) & d.day.dt.year.isin(config.YEARS)].assign(year=lambda x: x.day.dt.year)


def interval(x, rng, n=10_000):
    """95% bootstrap interval of a mean, resampling whole mornings."""
    x = np.asarray(x, float)
    return np.percentile(x[rng.integers(0, len(x), (n, len(x)))].mean(axis=1), [2.5, 97.5])


# --- 3. Chart --------------------------------------------------------------------------
CHART_TEXT = {
    "en": dict(title="Bay / Wellesley: share of 6–10am with no bike, working days", fall="Fall {}",
               month=lambda p: p.strftime("%b %Y")),
    "ko": dict(title="Bay / Wellesley: 평일 오전 6–10시 중 탈 자전거가 없던 시간", fall="{}년 가을",
               month=lambda p: f"{p.year}년 {p.month}월"),
}


def month_chart(months, falls, lang):
    """The monthly line as a plain SVG, in the site's own greys, light and dark. The bands
    mark each September-October; the figure on a band is that fall's average."""
    text = CHART_TEXT[lang]
    W, HT, left, right, top, bottom, ymax = 480, 310, 44, 16, 78, 32, 0.5
    n = len(months)
    x = lambda i: left + (W - left - right) * i / (n - 1)      # noqa: E731
    y = lambda v: HT - bottom - (HT - top - bottom) * v / ymax  # noqa: E731
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" role="img" aria-label="{text["title"]}">',
         "<style>text{font-family:'IBM Plex Sans KR','Helvetica Neue',Arial,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;"
         "font-size:14px;fill:#525252}.bg{fill:#fafafa}.band{fill:#ededed}.grid{stroke:#e5e5e5}.line{fill:none;stroke:#171717;"
         "stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.t{font-size:15px;fill:#171717}.b{font-size:22px;"
         "font-weight:600;fill:#171717}@media(prefers-color-scheme:dark){text{fill:#a3a3a3}.bg{fill:#0a0a0a}.band{fill:#1f1f1f}"
         ".grid{stroke:#262626}.line{stroke:#f5f5f5}.t,.b{fill:#f5f5f5}}</style>",
         f'<rect class="bg" width="{W}" height="{HT}"/>',
         f'<text class="t" x="0" y="16">{text["title"]}</text>']
    step = x(1) - x(0)
    for year, share in falls.items():
        i = months.index.get_loc(pd.Period(f"{year}-09", "M"))
        a, z = max(x(i) - step / 2, left), x(i + 1) + step / 2
        o.append(f'<rect class="band" x="{a:.1f}" y="{top}" width="{z - a:.1f}" height="{HT - top - bottom}"/>')
        anchor, at = ("start", a) if i == 0 else ("middle", (a + z) / 2)
        o.append(f'<text x="{at:.1f}" y="46" text-anchor="{anchor}">{text["fall"].format(year)}</text>')
        o.append(f'<text class="b" x="{at:.1f}" y="70" text-anchor="{anchor}">{share:.0%}</text>')
    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        o.append(f'<line class="grid" x1="{left}" x2="{W - right}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>')
        o.append(f'<text x="{left - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v:.0%}</text>')
    for i, p in enumerate(months.index):
        if p.month in (1, 7):
            o.append(f'<text x="{x(i):.1f}" y="{HT - 8}" text-anchor="middle">{text["month"](p)}</text>')
    path = " ".join(f"{'M' if i == 0 else 'L'}{x(i):.1f},{y(v):.1f}" for i, v in enumerate(months))
    o.append(f'<path class="line" d="{path}"/></svg>')
    return "\n".join(o) + "\n"


# --- 5. Neighbourhoods ----------------------------------------------------------------
def inside(lon, lat, ring):
    """Ray casting: which points fall inside a closed ring of (lon, lat)."""
    x, y = np.array(ring).T
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    out = np.zeros(len(lon), bool)
    for a, b, a2, b2 in zip(x, y, x2, y2):
        if b != b2:
            out ^= ((b > lat) != (b2 > lat)) & (lon < (a2 - a) * (lat - b) / (b2 - b) + a)
    return out


def neighbourhoods(lon, lat):
    shapes = json.loads((config.ROOT / "outputs" / "web" / "rebalancing_data.json").read_text())["shapes"]
    lon, lat = np.asarray(lon), np.asarray(lat)
    out = np.full(len(lon), None, object)
    for name, rings in shapes.items():
        for ring in rings:
            out[inside(lon, lat, ring) & (out == None)] = name  # noqa: E711
    return out


def downtown(con, study):
    """Every downtown station with at least MIN_MORNINGS covered fall mornings, per year."""
    names = json.loads((config.ROOT / "data" / "reference" / "downtown_neighbourhoods.json").read_text())
    months = f"month(t) in {config.FALL} and year(t) in {config.YEARS}"
    d = in_fall(daily_shares(con, months))
    x = d.groupby(["year", "station_id"]).agg(mornings=("day", "size"), no_bike=("no_bike", "mean"),
                                              no_dock=("no_dock", "mean")).reset_index()
    info = con.execute(f"""select year(t) as year, station_id, arg_max(name, t) as name, arg_max(lat, t) as lat,
                                  arg_max(lon, t) as lon, arg_max(capacity, t) as dock_count
                           from snaps where {months} group by all""").df()
    x = x.merge(info, on=["year", "station_id"])
    x["neighbourhood"] = neighbourhoods(x.lon, x.lat)
    lat_max, lon_min, lon_max = (43.635, -79.40, -79.34)          # Toronto Islands, as in clean.py
    island = (x.lat < lat_max) & x.lon.between(lon_min, lon_max)
    x = x[x.neighbourhood.isin(names) & ~island & (x.mornings >= config.MIN_MORNINGS)].copy()
    x["in_study"] = x.station_id.isin(study)
    focus = x[x.station_id == config.FOCUS_STATION].set_index("year").no_bike
    x["emptier_than_focus"] = x.no_bike > x.year.map(focus)
    return x


def main():
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    download(config.SNAPSHOTS_URL, ARCHIVE)
    con = connect()
    rng = np.random.default_rng(config.FILL_SEED)
    fall = f"month(t) in {config.FALL} and year(t) in {config.YEARS}"
    keys = f"station_id in {sql_list(KEY)}"

    # 1. The key stations, each fall
    d = in_fall(daily_shares(con, f"{keys} and {fall}")).merge(six_am(con, KEY), how="left", on=["station_id", "day"])
    rows = []
    for (sid, year), g in d.groupby(["station_id", "year"]):
        (e0, e1), (f0, f1) = interval(g.no_bike, rng), interval(g.no_dock, rng)
        rows.append(dict(station_id=sid, name=KEY[sid], year=year, mornings=len(g), no_bike=g.no_bike.mean(),
                         no_bike_low=e0, no_bike_high=e1, no_dock=g.no_dock.mean(), no_dock_low=f0,
                         no_dock_high=f1, bikes_6am_median=g.bikes_6am.median(), docks=g.dock_count.median()))
    stations = pd.DataFrame(rows)
    stations.round(3).to_csv(config.TABLES / "years_stations.csv", index=False)
    print(stations.round(3).to_string(index=False), "\n")

    # 2. Bay / Wellesley by the number of bikes it starts with
    b = d[(d.station_id == config.FOCUS_STATION) & d.bikes_6am.notna()]
    rows = []
    for year, g in b.groupby("year"):
        for label, (lo, hi) in START_GROUPS.items():
            h = g[g.bikes_6am.between(lo, hi)]
            a, z = interval(h.no_bike, rng)
            rows.append(dict(year=year, bikes_at_6am=label, mornings=len(h), share_of_mornings=len(h) / len(g),
                             no_bike=h.no_bike.mean(), no_bike_low=a, no_bike_high=z))
    start = pd.DataFrame(rows)
    start.round(3).to_csv(config.TABLES / "years_start.csv", index=False)
    print(start.round(3).to_string(index=False), "\n")

    # 3. Bay / Wellesley by month
    m = daily_shares(con, f"station_id = {config.FOCUS_STATION}")
    m = m.groupby(m.day.dt.to_period("M")).agg(mornings=("day", "size"), no_bike=("no_bike", "mean"))
    m = m[(m.index >= "2024-09") & (m.index <= "2026-11")]       # full months, after the archive's 2024 gap
    m.round(4).to_csv(config.TABLES / "years_months.csv", index_label="month")
    assert len(m) == 27, "a month is missing from the chart"
    falls = stations[stations.station_id == config.FOCUS_STATION].set_index("year").no_bike
    for lang, suffix in (("en", ""), ("ko", "_ko")):
        (config.FIGURES / f"bay_wellesley_by_month{suffix}.svg").write_text(month_chart(m.no_bike, falls, lang))

    # 4. Deliveries: rises of FILL_BLOCK or more between snapshots at most 45 minutes apart.
    # Summer 2026 is left out, because its snapshots are too far apart to see them.
    s = con.execute(f"select t, bikes from snaps where station_id = {config.FOCUS_STATION} order by t").df()
    s = s.groupby(s.t.dt.floor("15min")).last().reset_index(names="slot")      # same spacing in every year
    s["rise"], s["gap"] = s.bikes.diff(), s.slot.diff().dt.total_seconds() / 60
    hour, day = s.slot.dt.hour, s.slot.dt.normalize()
    s["morning"] = day.where(hour < 21, day + pd.Timedelta(days=1))
    s["when"] = np.select([hour.between(6, 9), (hour >= 21) | (hour < 6)], ["6-10am", "9pm-6am"], "other")
    s = s[(s.gap <= 45) & (s.morning.dt.day_of_week < 5) & ~s.morning.isin(pd.to_datetime(config.HOLIDAYS))]
    month, year = s.morning.dt.month, s.morning.dt.year
    s["period"] = year.astype(str) + np.select([month.between(5, 6), month.isin(config.FALL)], [" May-Jun", " Sep-Oct"], "")
    s = s[s.period.isin(["2024 Sep-Oct", "2025 May-Jun", "2025 Sep-Oct"])]
    big = s[(s.rise >= config.FILL_BLOCK) & (s.when != "other")]
    nights = s.groupby("period").morning.nunique()
    out = big.groupby(["period", "when"]).rise.sum().unstack(fill_value=0).div(nights, axis=0)
    out["nights"], out["nights_with_a_delivery"] = nights, big[big.when == "9pm-6am"].groupby("period").morning.nunique()
    e = daily_shares(con, f"station_id = {config.FOCUS_STATION}").merge(
        six_am(con, [config.FOCUS_STATION]), on=["station_id", "day"])
    e["period"] = e.day.dt.year.astype(str) + np.select(
        [e.day.dt.month.between(5, 6), e.day.dt.month.isin(config.FALL)], [" May-Jun", " Sep-Oct"], "")
    g = e.groupby("period")
    out = out.join(pd.DataFrame({"bikes_6am_median": g.bikes_6am.median(), "no_bike": g.no_bike.mean()}))
    out.round(3).to_csv(config.TABLES / "years_deliveries.csv")
    print(out.round(3).to_string(), "\n")

    # 5. Every downtown station
    study = pd.read_csv(config.TABLES / "observed_docks_2025.csv").station_id
    x = downtown(con, study)
    by = x.groupby(["year", "neighbourhood"]).agg(
        stations=("station_id", "size"), in_study=("in_study", "sum"), no_bike=("no_bike", "mean"),
        no_dock=("no_dock", "mean"), emptier_than_bay_wellesley=("emptier_than_focus", "sum"))
    by.sort_values(["year", "no_bike"], ascending=[True, False]).round(3).to_csv(config.TABLES / "years_neighbourhoods.csv")
    cols = ["station_id", "name", "neighbourhood", "dock_count", "mornings", "no_bike", "no_dock", "in_study",
            "emptier_than_focus"]
    x[x.year == config.TRIP_YEAR][cols].sort_values("no_bike", ascending=False).round(3).to_csv(
        config.TABLES / f"years_downtown_{config.TRIP_YEAR}.csv", index=False)
    total = x.groupby("year").agg(stations=("station_id", "size"), emptier=("emptier_than_focus", "sum"))
    total["emptier_outside_study"] = x[x.emptier_than_focus & ~x.in_study].groupby("year").size()
    print(total.to_string(), "\n")
    print(by.loc[config.TRIP_YEAR].sort_values("no_bike", ascending=False).round(3).to_string(), "\n")

    # 6. Through the day, fall 2025
    ids = sql_list([*KEY, FERRY])
    rows = []
    for label, lo, hi in DAY_PARTS:
        g = daily_shares(con, f"station_id in {ids} and month(t) in {config.FALL} and year(t) = {config.TRIP_YEAR}", lo, hi)
        for sid, h in g.groupby("station_id"):
            rows.append(dict(station_id=sid, name=KEY.get(sid, "Bay St / Queens Quay W (Ferry Terminal)"), hours=label,
                             days=len(h), no_bike=h.no_bike.mean(), no_dock=h.no_dock.mean()))
    t = pd.DataFrame(rows).sort_values(["station_id"], kind="stable")
    t.round(3).to_csv(config.TABLES / "years_time_of_day.csv", index=False)
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
