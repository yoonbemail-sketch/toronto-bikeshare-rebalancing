# Data, method and limits

The [README](../README.md) has the short version and [RESULTS.md](RESULTS.md) the results of
every phase. The models are written out in [PLAN.md](PLAN.md).

## Data

| Source | What it gives | Link |
|---|---|---|
| City of Toronto Open Data | Every trip: start/end station, start/end time, user type | [Bike Share Toronto Ridership Data](https://open.toronto.ca/dataset/bike-share-toronto-ridership-data/) |
| Bike Share Toronto GBFS feed | Station location and dock capacity on 24 November 2026, [saved in the repo](../data/reference/README.md) because the feed only shows the present | [station_information](https://tor.publicbikesystem.net/ube/gbfs/v1/en/station_information) |
| City of Toronto Open Data | 158 neighbourhood boundaries, used to define "downtown" | [Neighbourhoods](https://open.toronto.ca/dataset/neighbourhoods/) |
| Community archive of the GBFS `station_status` feed (Phases 4 and 7) | Rentable bikes, disabled bikes, free and disabled docks for every station, since April 2024. About every 16 minutes in 2024–25, with a gap from mid-April to late August 2024; less often in summer 2026; about once a minute since 30 September 2026. Collected by Max Halford; combined into one file for a University of Toronto course project. Not an official dataset | [bike-sharing-history](https://github.com/MaxHalford/bike-sharing-history), [toronto-bikeshare-data](https://github.com/ThatRandomUser23/toronto-bikeshare-data) |

**Year used: 2025**, the most recent full year on the portal (checked Nov 2026).
7.81 million raw trips; 7.79 million after cleaning.

### Study stations

Downtown means 13 City neighbourhoods that together approximate the Downtown Plan
area: Bathurst St to the Don River, and Lake Ontario to Bloor St. The City does
not publish the Plan boundary itself as open data. From the downtown stations
that still exist and had 2025 trips, the 40 with the most May–Oct weekday trip
starts plus ends were selected. Together they account for **18.7%** of those
trip ends across the whole system. This choice has a blind spot: a station that is often
empty records few trips, so it can't be among the busiest.
[Phase 7](RESULTS.md#other-years-and-other-stations) measures what that leaves out.
List: [outputs/tables/study_stations.csv](../outputs/tables/study_stations.csv).

![Study area](../outputs/figures/study_area_map.png)

### Data issues found

Each issue is handled in [src/clean.py](../src/clean.py) and counted in
[outputs/tables/data_issues.csv](../outputs/tables/data_issues.csv).

| Issue | Size | Handling |
|---|---|---|
| **End station names are wrong for Jan–Oct.** `End_Station_Name` is a copy of `Start_Station_Name` on 100% of rows, even when the end station ID differs. Nov–Dec are correct. | 10 of 12 files | Names ignored; stations are joined by ID only. The end IDs were checked: the implied straight-line riding speed has a median of 9–10 km/h in every month, including the correct Nov–Dec files. Wrong IDs would make this erratic. |
| Mixed file encodings: Jan–Oct are Windows-1252, Nov–Dec are UTF-8 | 10 of 12 files | Read as UTF-8, falling back to Windows-1252 |
| Missing end station or end time (bike not returned to a dock) | 6,957 trips (0.09%) | Dropped |
| Trips under 60 seconds (false starts, immediate re-docks) | 16,889 (0.22%) | Dropped |
| Trips over 24 hours | 12 | Dropped |
| `Trip_Duration` disagrees with the timestamps by more than 60 s | 265 | Duration recomputed from timestamps |
| **The station list is a current snapshot (Nov 2026), not 2025.** 64 station IDs used in 2025 are not in it. | 785,885 trips (10.1%) touch one | Trips kept and flagged. These stations have no coordinates or capacity, so they cannot be study stations. |
| ↳ Toronto Island stations are seasonal, so they are absent from a winter snapshot | e.g. Centre Island Ferry Dock | Excluded by rule in any case: ferry access only, so no overnight vans |
| ↳ Downtown stations removed after 2025. 7047 University Ave / Gerrard St W would have ranked about 8th. 7004 University Ave / Elm St, two blocks away, appears in the feed with no 2025 trips and may have replaced it (not confirmed). | 1 station that would have made the top 40 | Excluded; the study set is limited to stations that exist today |
| Downtown stations with no 2025 trips (opened later) | 20 | Excluded: no history to model |
| Dock capacity comes from the 2026 feed and differs from 2025 | 16 of the 37 modelled stations differ at some point in the 2025 archive, e.g. Union Station had 24–27 docks (43 in 2026) and Queens Quay E / Lower Jarvis St 22–23 (49). 1,074 docks at the end of the 2025 season vs 1,114 | Phase 3 uses the 2026 feed; Phase 4 uses the counts observed in 2025 ([observed_docks_2025.csv](../outputs/tables/observed_docks_2025.csv)) |
| Station-count archive (Phase 4) has gaps | No snapshots 16–28 July 2025; about every 40 minutes from 7 to 11pm | Phase 4 uses mornings with a snapshot within 15 minutes of 6am and no gap over 35 minutes before 10am: 65 of 84 training and all 43 test mornings |
| Archive docks don't add up | On 25.7% of station snapshots, docks exceed rentable + disabled bikes + free + disabled docks, usually by 1–2 | Phase 4 uses usable capacity = rentable bikes + free docks |

## Approach

1. **Data:** download, clean, and join trips to stations by station ID.
2. **Exploratory analysis:** when and where trips happen, and which stations
   empty out or fill up during the morning and evening peaks.
3. **Optimization:**
   - *Overnight repositioning (MIP):* choose each station's starting inventory
     to minimise expected morning failures, given a budget of bikes moved.
   - *Van routing (MIP):* for one cluster, the stop order and loads for a
     capacitated van.
   - *Whole-night routing:* split the plan into balanced van tours, then
     route each one.
   - *Wider network:* the same model on the 145 busiest stations.
4. **Evaluation:** replay held-out weekday mornings under three policies:
   no rebalancing, a fill-to-50% rule, and the optimised plan.
5. **Check against observed station counts (Phase 4):** validate the replay,
   start every policy from the real 2025 state, and add what the operator
   actually did as a fourth policy.
6. **Missing demand (Phase 4b):** measure how often stations were empty or
   full, fill in the riders the trip data misses, and rerun the Phase 4
   comparison.
7. **Where moved bikes go (Phase 5):** chain each bike's trips by bike ID to
   find operator moves with both ends, and build a station ledger that puts
   trips, moves and snapshots on one timeline.
8. **Which stations to fix first (Phase 6):** find the stations that start the
   morning wrong almost every day, and test a few extra moves between them on
   top of what the operator did.
9. **Other years and other stations (Phase 7):** check the finding in fall 2024 and
   fall 2026, and measure every downtown station, with station counts alone.
10. **A plan without hindsight (Phase 8):** build the full plan from what is known at 9pm, and
    replay it with the operator's morning moves.
11. **Same stops, better places (Phase 9):** plan whole van trips, one load and one drop each, and
    compare them with the operator at the same number of stops, for vans of 10, 20 and 30 bikes.

The full plan, with the formulations in mathematical notation, is in
[docs/PLAN.md](PLAN.md). How Bike Share Toronto rebalances today, and how
this model relates to it, is in [docs/CURRENT_PRACTICE.md](CURRENT_PRACTICE.md).

## Assumptions

Every number in this table is set in [src/config.py](../src/config.py) and can be changed there.

| Assumption | Value | Why |
|---|---|---|
| Study subset | 40 busiest downtown stations (13 City neighbourhoods; see Data) | Keeps every model inside Gurobi's free licence (≤ 2,000 variables), so either solver can reproduce the results |
| Season | Weekdays, May–October | Peak season, when imbalance is worst |
| Protected window | Weekdays, 6–10am | Commuter peak; confirmed or revised in Phase 2 |
| Van capacity | 10, 20 and 30 bikes (20 central) | No public figure exists, so it is run as scenarios ([current practice](CURRENT_PRACTICE.md)) |
| Depot | 25 Booth Ave | Operator depot used in the prior Toronto study |
| Road distance | 1.3 × straight-line distance | Standard circuity approximation; no road network used |
| No-rebalancing 6am inventory (Phase 3) | Each station starts the previous day at 6am 50% full; that day's real trips are replayed to 6am | No inventory history is published. Over a full day, a station's swing (highest minus lowest running bike count) exceeds its dock count on 20.7% of station-days at the 37 stations (21.2% for the 6am-to-6am window replayed here), and on more than 10% of days at 23 of them. Those trips could only happen because bikes were moved during the day. So the baseline is a "no vans for a day" reference, not an estimate of the real 2025 6am state, and failures avoided are measured against that reference. Phase 4 replaces it with observed counts |
| Failure weights | A failed pickup and a failed return count equally | A choice, not a neutral default: a failed return usually means a detour to the next station, while a failed pickup may lose the trip. Weights are kept equal; results report each type separately so they can be weighed differently |
| Usable capacity (Phase 3) | Every dock is usable (`CAPACITY_BUFFER = 0`) | A disabled bike fills a dock and cannot be ridden. A live GBFS snapshot on 25 Nov 2026 found a disabled bike at 26 of the 40 study stations and a disabled dock at 5: 58 unusable docks, 4.7% of capacity, median 1 per station ([station_status_2026-11-25.csv](../outputs/tables/station_status_2026-11-25.csv), from [src/status_snapshot.py](../src/status_snapshot.py)). It is a November snapshot, not the 2025 season. Results with 1 and 2 unusable docks per station: [Sensitivity to usable capacity](RESULTS.md#sensitivity-to-usable-capacity) |
| Train / test split | Plans learn from May–Aug mornings and are scored on Sep–Oct mornings | Mirrors planning from past weeks |
| Bike conservation | The overnight plan only moves bikes between the 37 stations | No bikes added to or removed from the group |
| Depot stock | In the routing model the van may leave the depot loaded and bring bikes back | The routed 12-station subset is not balanced on its own |
| Wide scope | 150 busiest stations system-wide, minus islands, stations with no 2025 history and valet-type stations (145 left) | Covers half of all trip ends; same rules as the downtown set |
| Tours | At most 12 stops per tour; a station needing more than one van load is visited twice; one van can run several tours | Keeps each route model quick; matches how a dispatcher would split work |
| Van speed | 30 km/h, driving only | As assumed in McNee & Miller (2023); handling time is not published |
| Unfinished-move penalty | 5 km-equivalent per pickup or drop not done | Makes completing the plan the priority; distance breaks ties |
| Cost per bike moved | 0.001 of a failure | Only breaks ties, so a bike is never moved for nothing |
| Cost per stop | None in Phases 3 to 6; Phase 8 also tries 0.1, 0.25 and 0.5 of a failure | No public figure exists, so it is run as scenarios |
| Known at 9pm (Phase 8) | The 9pm count, plus the average overnight change of the last 20 working nights; curves from May–Aug, or from the last 40 working mornings | What a planner could have had that evening |
| Van trips (Phase 9) | Each trip loads at one station and drops at one other; 1 to 4 trips a night; the best trip is chosen first, then the next | How a dispatcher would hand out work. It reaches 99.4% of the best possible expected gain, checked with an integer program ([trips_shortcut_check.csv](../outputs/tables/trips_shortcut_check.csv)) |
| Operator's bikes that can't be traced (Phase 9) | They matter as much, per bike, as the 69% that bike IDs trace | No other information |
| Overnight window (Phase 4) | 9pm the evening before to 6am | After the evening peak. Every test night has a snapshot within 16 minutes of 9pm; 10pm has gaps in the archive |
| Observed state (Phase 4) | Nearest snapshot within 16 minutes, moved to the exact time with the recorded trips | Snapshots arrive about every 16 minutes |
| Usable capacity (Phase 4) | Rentable bikes + free docks at 6am, per station and morning, for every policy | Disabled bikes and docks, and docks the feed doesn't account for, cannot be used |
| Operator move (Phase 4) | A change of 3 or more bikes that trips don't explain | Smaller changes are mostly a trip on the other side of a snapshot, or a bike becoming unrentable |
| Missing demand (Phase 4b) | Count rebuilt per minute forward from the previous snapshot and back from the next (a minute counts half where they disagree). Each station's rate per 15-minute slot, from the minutes it had a bike (pickups) or a free dock (returns), times that morning's busyness; added at random during empty or full minutes; 10 random fill-ins | Demand during a spell cannot be observed; the slot's average is the simplest estimate, and more likely too low than too high (see [Limitations](#limitations)) |
| Operator move from bike IDs (Phase 5) | A bike's next ride starts at a different station from where its last ride ended. Overnight: left after 6pm, next ridden on a working morning before 10am | The bike can only have got there by being moved |
| Repair or storage (Phase 5) | Moves after more than 24 hours idle are kept out of rebalancing figures | A bike idle that long was probably repaired or stored; 29% of moves |
| Likely rebalancing (Phase 5) | Also leaves out moves that start or end at Polson Pier or 25 Booth Ave, or that contain a trip the cleaning step dropped | Repaired bikes leave from the depot; a dropped trip may be the ride that explains the "move". 6.6% of overnight moves |
| Turned-away riders (Phase 4b) | Two versions: the trip is lost (nothing removed), or the rider used a modelled station within 500 m (straight line) and 15 minutes | What riders did is not recorded. The two versions cover what they did next, not how many there were |
| Scope | Overnight rebalancing only | The real operation runs 24/7; stations overnight moves cannot fix are flagged for daytime/valet service |

## Limitations

- **Unrecorded failures (censored demand):** trip data records only completed
  trips. A rider who finds a station empty and walks away leaves no record. A
  rider who finds dock A full and rides on to dock B appears as a normal trip
  ending at B, and the intended destination is lost. Failures are therefore
  estimated by replaying the recorded trips against a starting inventory. The
  counts are a likely undercount, not a lower bound: most missing riders were
  turned away, which hides failures, but a missing rider can also hide a
  success that would have prevented one (an unrecorded pickup frees a dock for
  a recorded return). Failures avoided, the gap between the baseline and a plan,
  is an estimate that could be too high or too low. Even exact counts would not
  settle it: they show when a station is empty, not how many people wanted a bike. That
  would take app data, such as searches near an empty station.
  [Phase 4b](RESULTS.md#missing-demand-how-much-and-do-the-results-hold) fills in the
  missing riders, which leaves four gaps:
  - Demand during an empty or full spell cannot be observed. The fill-in uses
    the station's average for that slot. In the 15 minutes before a spell
    starts, recorded demand runs 41–50% above that average, which suggests
    spells begin in surges and the fill-in is more likely too low than too
    high. That is not proof, because the pickups that empty a station also
    make the minutes before it busy.
  - Riders who have learned that a station is usually empty stop trying, and
    leave no trace in any public data.
  - What turned-away riders did next is not known. The two versions give a range for that,
    but both use the same demand rate, so the range does not cover how many riders came.
  - A rider turned away from an empty station can give up. A rider with a bike can't: a
    missed return means docking somewhere else, so it costs time, not a trip. The two kinds
    count equally here.
  - Plans learn from filled-in mornings made the same way as the test ones, so
    part of their gain under the fill-in may reflect the fill-in model. Only the
    6–10am window is filled in; overnight trips are not.
- **Station counts come from an unofficial archive.** Neither the City nor the
  operator publishes bikes per station over time. Phase 3 therefore simulates
  the starting level. Phase 4 uses a community archive of the live feed, which
  has gaps (no data 16–28 July 2025) and snapshots about 16 minutes apart, so
  short empty or full spells between snapshots are seen only through the trips.
- **Stations modelled independently** in the morning replay: a failed pickup at
  A does not cancel the matching return at B. Keeping that return is fairly
  realistic, because a rider who finds A empty often takes a bike from a
  nearby station and still rides to B. The part not modelled is that extra
  pickup at the neighbouring station, which takes a bike it would otherwise
  have kept. Likewise, a rider turned away from a full dock leaves the bike at a
  neighbour, and that extra return is not added there.
- **Phases 3 to 4b have hindsight.** Their plan starts from a count that includes that night's
  real trips, and no vans run after 6am in the replay. Both help the plan. Quote
  [Phase 8](RESULTS.md#a-plan-without-hindsight) when comparing with the operator.
- **The operator's morning moves stay fixed.** Phases 6 and 8 replay them as they happened, though
  a crew would react to a different start. A van can then load a bike that the plan already
  took, about one a morning more than under the operator.
- **Only 6–10am is scored.** Nothing counts what a move does to the rest of the day.
  [Phase 7](RESULTS.md#other-years-and-other-stations) checks the donor stations' afternoons
  and evenings from the counts.
- **Bikes are counted, stops are not.** A van crew's time goes mostly into stops. The operator
  makes about 4 a night at these stations; the 75-bike example plan makes 23.
- **Daytime rebalancing is not modelled.** The real operator also moves bikes
  during the day, and often: over 24 hours the swing exceeds dock capacity on
  20.7% of station-days (see [Assumptions](#assumptions)). Phase 4 measures
  those moves but still replays every morning without them; Phase 6 adds the 6–10am ones.
  So absolute failure counts are not a forecast of what riders experienced.
- **The plan cannot swap or bring in bikes.** The overnight model only moves
  bikes between the stations it covers. The real operator replaces broken bikes
  with working ones, so the group gains about 25 rentable bikes a night while
  losing about 20 physical ones (Phase 5), and 89% of the bikes moved into the
  group come from outside it.
- **Bike-ID moves are inferred.** A move happened at some time between two
  rides: snapshots narrow it for 42% of origins and 30% of destinations. Two
  moves of one bike between rides look like one, and a bike moved and not
  ridden again before 10am isn't seen in the morning. Moves after more than 24
  hours idle are treated as repair or storage and left out. A broken bike
  taken for repair and put back within a day looks like any other move, so
  "taken away" includes repair collection; the station counts (about 25
  rentable bikes gained but 20 physical bikes lost at the 37 overnight) say
  that share is not small.
- **Season drift.** Plans learned on May–Aug lose accuracy on Sep–Oct. It shows up once
  more than about 100 bikes are moved (75 from observed states in Phase 4), and in which
  stations look short: the two King St W stations that receive bikes in Phase 6 needed them in
  the summer, but mostly not in the fall.
- **Whole-night routing is a heuristic.** Each tour is routed optimally, but
  the split into tours (sweep seeds plus balanced assignment) is not proven
  optimal, and neither is the total distance.
- **Tour times are driving only** (30 km/h). Loading and unloading time is not
  published, so real tours take longer.
- **Distances** are straight-line × 1.3, not road-network shortest paths.

## How to run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run_all.sh                      # everything, in order
.venv/bin/python -m pytest tests  # the replay, the plan and the station list, in seconds
```

**What reproduces the numbers.** Package versions are pinned, and the station list is saved in
[data/reference/](../data/reference/README.md). The live feed changes daily and used to be
downloaded on every run, so earlier reruns could not have matched. `src/years.py` and
then `src/checks.py` run on their own: they need the station counts and the committed tables,
and none of the City's trip files.

**Solver.** The models are written once in PuLP ([src/solver.py](../src/solver.py)).
By default they are solved with **HiGHS**, which is open source, needs no
licence and is installed by `requirements.txt`. To use **Gurobi** instead:

```bash
.venv/bin/pip install gurobipy
SOLVER=gurobi ./run_all.sh     # the free restricted licence is enough here
```

When Gurobi is available, [src/solver_check.py](../src/solver_check.py) solves a
sample with both solvers. HiGHS and Gurobi reached the same optimal objective on
24/24 overnight instances and 3/3 routing instances
([solver_check.csv](../outputs/tables/solver_check.csv)). When two plans tie on
expected failures, the solvers may pick different ones. A full rerun on the pinned versions
returned another equally good plan in 60 of 989 cases: single mornings moved by 1 to 5
failures, and no average by more than 0.3.

The first run downloads about 1.6 GB, of which 1.3 GB is the station-count
archive for Phases 4 and 7. Before Phases 7 and 8 were
added, the full pipeline took about 15 minutes, most of it the wide-network evaluation.
The archive's maintainer refreshes the
file daily; its 2025 rows are history and should not change, but if they were
corrected, Phase 4 numbers could move slightly.

[src/status_snapshot.py](../src/status_snapshot.py) is not part of the pipeline.
It saves one live GBFS station_status snapshot, used only to check the
usable-capacity assumption, and each run gives a new one.

