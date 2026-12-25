"""Phase 1a: download raw data.

- Trip data for one year from the City of Toronto Open Data portal (CKAN API).
- Neighbourhood boundaries from the same portal.

The station list is NOT downloaded. The GBFS feed is live: stations open, close
and gain docks, so a fresh copy would change which stations are studied and how
many docks they have. The list used for every result is committed instead, in
data/reference/stations_2026-11-24.csv (see data/reference/README.md).

Files land in data/raw/. Rerunning skips files that are already downloaded.
Usage: python src/download.py [year]
       python src/download.py --live-stations   (saves today's list next to the
                                                 committed one; nothing reads it)
"""
import sys
import zipfile
from datetime import datetime, timezone

import pandas as pd
import requests

import config

HEADERS = {"User-Agent": "bikeshare-portfolio-analysis"}


def find_trip_resource(year: int) -> dict:
    """Look up the zip for `year` in the CKAN package listing."""
    pkg = requests.get(config.CKAN_PACKAGE_URL, headers=HEADERS, timeout=60).json()["result"]
    for res in pkg["resources"]:
        if res["name"] == f"bikeshare-ridership-{year}.zip":
            return res
    available = [r["name"] for r in pkg["resources"]]
    raise SystemExit(f"No trip file for {year}. Available: {available}")


def download(url: str, dest) -> None:
    if dest.exists():
        print(f"  already have {dest.name}")
        return
    print(f"  downloading {url}")
    with requests.get(url, headers=HEADERS, stream=True, timeout=600) as r:
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
        tmp.rename(dest)


def live_stations() -> None:
    """Save today's station list in the same layout as the committed one, to compare them."""
    feed = requests.get(config.GBFS_STATION_INFO_URL, headers=HEADERS, timeout=60).json()
    stamp = datetime.fromtimestamp(feed["last_updated"], tz=timezone.utc).strftime("%Y-%m-%d")
    s = pd.DataFrame(feed["data"]["stations"])[["station_id", "name", "lat", "lon", "capacity"]]
    dest = config.RAW / f"stations_{stamp}_live.csv"
    s.assign(station_id=s.station_id.astype(int), name=s.name.str.strip()).to_csv(dest, index=False)
    print(f"  saved {len(s)} stations to {dest.relative_to(config.ROOT)}; the pipeline still reads "
          f"{config.STATION_LIST.name}")


def main(year: int) -> None:
    config.RAW.mkdir(parents=True, exist_ok=True)

    # 1. Trips: one zip of monthly CSVs per year
    print(f"Trip data {year}")
    res = find_trip_resource(year)
    zip_path = config.RAW / f"bikeshare-ridership-{year}.zip"
    download(res["url"], zip_path)
    out_dir = config.RAW / f"trips_{year}"
    if not out_dir.exists():
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(out_dir)
    print(f"  extracted to {out_dir.relative_to(config.ROOT)}")

    # 2. Neighbourhood boundaries (used to define "downtown")
    print("Neighbourhood boundaries")
    download(config.NEIGHBOURHOODS_URL, config.RAW / "neighbourhoods.geojson")


if __name__ == "__main__":
    if "--live-stations" in sys.argv:
        config.RAW.mkdir(parents=True, exist_ok=True)
        live_stations()
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else config.TRIP_YEAR)
