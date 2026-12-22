"""Paths and modelling assumptions, kept in one place.

Every number marked ASSUMPTION is a judgement call, not data. Each one is
listed in the README's Assumptions table; change it here and rerun.
"""
from pathlib import Path

# --- Paths -------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "outputs" / "figures"
TABLES = ROOT / "outputs" / "tables"

# --- Data sources ------------------------------------------------------------
CKAN_PACKAGE_URL = (
    "https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show"
    "?id=bike-share-toronto-ridership-data"
)
GBFS_STATION_INFO_URL = "https://tor.publicbikesystem.net/ube/gbfs/v1/en/station_information"
NEIGHBOURHOODS_URL = (  # City of Toronto 158 neighbourhoods, WGS84
    "https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/fc443770-ef0a-4025-9c2c-2cb558bfab00"
    "/resource/0719053b-28b7-48ea-b863-068823a93aaa/download/neighbourhoods-4326.geojson"
)
TRIP_YEAR = 2025               # most recent full year on the portal (checked 2026-11-24)

# --- Study scope -------------------------------------------------------------
N_STATIONS = 40                 # busiest downtown stations; sized for the Gurobi license
WIDE_N = 150                    # "wide" scope: busiest stations system-wide (~51% of trip ends)
# Downtown = 13 City neighbourhoods approximating the Downtown Plan area (list in clean.py)
SEASON_MONTHS = range(5, 11)    # May-October, working days only
# Ontario statutory holidays in the season: treated like weekends, not working days
HOLIDAYS_2025 = ["2025-05-19", "2025-07-01", "2025-08-04", "2025-09-01", "2025-10-13"]
PM_WINDOW = (15, 19)            # evening peak, used to show the AM/PM reversal
MORNING_WINDOW = (6, 10)        # [start, end) hour of the weekday morning peak we protect

# --- Operations ---------------------------------------------------------------
DEPOT_ADDRESS = "25 Booth Ave, Toronto"  # operator depot, per McNee & Miller (2023)
DEPOT_LATLON = (43.6543954, -79.3410455)  # OpenStreetMap Nominatim geocode, Nov 2026
ROUTE_STATIONS = 12             # stations in the routed cluster (license-sized)
MAX_TOUR_STOPS = 12             # multi-van: most stations in one tour (keeps each route MIP fast)
DRIVE_KMH = 30                  # ASSUMPTION: van speed, as in McNee & Miller (2023); handling time excluded
VAN_CAPACITIES = [10, 20, 30]   # ASSUMPTION: no public figure; reported as scenarios
VAN_CAPACITY = 20               # ASSUMPTION: central case
MOVE_BUDGET = None              # bikes handled per night; swept as a scenario, not fixed
ROAD_CIRCUITY = 1.3             # ASSUMPTION: road distance / straight-line distance
CAPACITY_BUFFER = 0             # ASSUMPTION: docks per station treated as unusable (disabled bike
                                # or dock), floored at 0 usable; 1 and 2 run in sensitivity.py

# --- Phase 4: observed station counts ------------------------------------------
# Community archive of the live GBFS station_status feed (2025 rows from
# github.com/MaxHalford/bike-sharing-history, about every 16 minutes)
SNAPSHOTS_URL = ("https://github.com/ThatRandomUser23/toronto-bikeshare-data/releases/"
                 "download/data-latest/toronto_bikeshare_snapshots.parquet")
NIGHT_START = 21                # 9pm the evening before: start of the overnight window
SNAPSHOT_MAX_AGE = 16           # minutes: a state is read from the nearest snapshot this close
MOVE_THRESHOLD = 3              # bikes: an unexplained change this large counts as an operator move

# --- Phase 4b: demand the trip data misses (censored.py) -------------------------
FILL_SLOT = 15                  # minutes: demand rates are estimated per station and slot of this length
FILL_DRAWS = 10                 # random fill-ins averaged; each policy is scored on every draw
FILL_SEED = 2025
NEARBY_M = 500                  # ASSUMPTION: a turned-away rider tries a station at most this far away
NEARBY_MIN = 15                 # ASSUMPTION: ... and uses it within this many minutes

# --- Phase 5: operator moves from bike IDs (moves.py) ---------------------------
MOVE_EVENING = 18               # hour: a bike left after this and next ridden on a working morning
                                # before the end of MORNING_WINDOW counts as moved overnight
MOVE_IDLE_MAX_H = 24            # ASSUMPTION: a bike idle longer than this between two rides was
                                # probably repaired or stored, not rebalanced; reported separately
MOVE_DEPOT_STATIONS = (7400, 7681)  # ASSUMPTION: Polson Pier and 25 Booth Ave (the depot) send out
                                    # repaired bikes; moves touching them are left out of "likely rebalancing"

# --- Phase 6: stations that are wrong almost every morning (focus.py) --------------
FOCUS_TOLERANCE = 0.25          # failures per morning: levels this close to the best count as in range
FOCUS_BIKES = 4                 # a focus station is out of range by at least this many bikes on average
FOCUS_DAYS = 0.6                # ... and on at least this share of May-Aug mornings
NATURAL_MIN_EMPTY = 0.08        # natural.py: average only stations with no bike this share of the morning
