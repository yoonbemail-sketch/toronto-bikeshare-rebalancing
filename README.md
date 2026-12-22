# Toronto Bike Share: Overnight Rebalancing with Optimization

> **Status:** complete through Phase 6 (data → analysis → optimization →
> evaluation → check against observed station counts → demand the trip data
> misses → where the operator moves bikes → which stations to fix first). Every number below is reproduced
> by `./run_all.sh`.

## The problem in one paragraph

Each weekday morning, commuters empty some downtown Bike Share stations and fill
others. Riders then find no bike to take, or no dock to return to. This project
uses a year of public trip data to measure that imbalance. It then builds two
optimization models (mixed-integer programs, solved with the open-source HiGHS
solver and cross-checked against Gurobi): one decides how many bikes each station should hold at the start
of the morning, and one routes a van to move them. The result is compared with
doing nothing, with a simple rule of thumb and, using station counts observed
in 2025, with what the operator actually did.

## Headline results

The test set is 43 held-out working-day mornings in Sep–Oct 2025, at the 37
downtown stations that overnight repositioning can help. Each night starts from
the station counts actually observed in 2025
([Phase 4](#checked-against-observed-station-counts)), and every policy is
replayed against the same real 6–10am trips. The trip data leaves out riders
who found a station empty or full, so the last column adds them back
([Phase 4b](#missing-demand-how-much-and-do-the-results-hold)). It is a range,
because what those riders did next is not recorded:

| Overnight policy (9pm–6am) | Bikes moved per night | Failed pickups + returns, 6–10am (replayed, recorded trips) | Same, with missing riders added back |
|---|---|---|---|
| No overnight moves | 0 | 60.3 per morning | 204–229 |
| **What the operator actually did** | about 31 | **37.9** | **192–216** |
| Optimised plan (MIP), same effort | about 31 | 37.3 | 161–182 (−16% vs the operator) |
| **Optimised plan (MIP)** | 50 | **29.7 (−22% vs the operator)** | **142–160 (−26%)** |
| Rule of thumb: fill every station to 50% | 50 | 73.8 (worse than no moves) | 204–230 (no better than no moves) |

- **A few stations are wrong almost every morning.** At 6am in Sep–Oct,
  waterfront stations on Queens Quay hold far too many bikes and Bay St /
  Wellesley St W far too few (a median of 5, against a best range of 25–29). The
  operator adds about 21 bikes there between 6 and 10am, yet it still has no bike
  24% of that time. Moving 10 more bikes overnight is estimated to avoid 12–14
  failures a morning (−7%), with the operator's morning moves replayed and
  missing riders added back. Recorded trips alone cannot confirm this
  ([Phase 6](#which-stations-to-fix-first)).
- **Half of all station-mornings run out of bikes or docks.** Measured
  straight from the 2025 station snapshots, with no model: the 37 stations had
  no rentable bike or no free dock 12.3% of the 6–10am time, and 51.6% of
  station-mornings hit one or the other at least once. Bikes run out from 6am
  at stations that ended the night low; docks run out after 8:30 as the
  office core fills.
- **The trip data misses about 190 riders a morning, and adding them back
  strengthens the case for the plan.** About 112 pickups and 80 returns per
  test morning are missing, 10% on top of the recorded ones. With them added
  back, the plan beats the operator on all 43 mornings at the same effort,
  and each station's best starting level hardly changes (correlation
  0.94–0.95 with recorded trips). Replayed failure counts on recorded trips are about
  five times too low, so compare policies, not absolute counts.
- **The replay matches real station counts.** Started from the observed 6am
  count, the replayed count is within one bike of the later snapshots 89.5% of
  the time: 98.9% in the first hour, falling to 78.0% in the fourth as
  unrecorded changes such as daytime van moves build up.
- **On recorded trips, the plan only ties the operator at equal effort**
  (37.3 vs 37.9, better on 21 of 43 mornings), and beats it on 33 of 43 with
  50 bikes a night. Recorded trips show little gain beyond about 50 bikes.
  With the missing riders added back, the plan wins every morning at equal
  effort and failures keep falling up to 100 bikes, the largest budget tested
  (−39% to −41% vs the operator). The 50-bike ceiling partly comes from
  demand the trip data hides.
- **Phase 3's simulated starting state was off.** Without station counts,
  Phase 3 simulated the 6am state. It was within 3 bikes of the observed count
  on only 44% of station-mornings, and its baseline (73.7 failures) and
  improvement (−62%) were overstated. The ranking of the policies held.
- **The intuitive rule backfires.** Residential edge stations need to start
  nearly full and the office core nearly empty. Evening everything out to 50%
  moves bikes the wrong way: worse than no moves on recorded trips, and no
  better than no moves with the missing riders added back.
- **Sequencing matters once the van is full.** For one example night, an
  optimised van route completes 125 of 126 planned pickups and drops in 24.9 km.
  A greedy "nearest useful station" route drives 20.2 km but leaves 36 undone.
- **Widening the network helps.** On the 145 busiest stations (half of all
  trip ends, a 4,062-variable model), failures fall from 249.8 to 72.0 per
  morning with 400 bikes moved (Phase 3, simulated baseline). Downtown stations themselves also do
  better than when optimised alone (best 27.2 → 24.6), because the core's
  surplus bikes have somewhere useful to go.
- **The whole night can be routed.** The downtown plan takes 2 van tours
  (37 km). The wide plan takes 9 tours (169 km, about 5.6 hours of driving).
  Every pickup and drop is done in both. Grouping stations so each tour's
  pickups and drops balance is essential: grouping by direction alone leaves up
  to 39% of moves undone.
- **The valet stations are confirmed.** At the three stations Phase 2 flagged,
  about 495 bikes a day disappear without a trip, 470 of them between 6 and
  11am, and about 238 reappear, mostly between 3 and 8pm.
- **Bike IDs show where the operator moves bikes, and it already moves them
  the way the plan says.** When a bike's next ride starts somewhere other than
  where its last ride ended, it was moved: 528,773 times in 2025. About 340
  bikes a night are moved overnight, a median 2.6 km. The largest net flows
  run from the office core and waterfront (Yonge-Bay Corridor, St Lawrence,
  Harbourfront) to the residential edge (Church-Wellesley, Bay-Cloverhill,
  Annex, University). Not every move is rebalancing: leaving out depot traffic
  and data gaps leaves about 316 a night, with the same direction of flow.
  Counted the same way, the 37 stations gain about 25 rentable bikes
  overnight but lose about 20 physical ones: the operator swaps broken bikes
  for working ones rather than adding bikes
  ([Phase 5](#where-moved-bikes-go-bike-ids)).
- Failure counts are replayed estimates. On recorded trips they are far too
  low; with missing riders added back they depend on how those riders are
  modelled. Compare policies, not absolute counts; see
  [Limitations](#limitations).

## Data

| Source | What it gives | Link |
|---|---|---|
| City of Toronto Open Data | Every trip: start/end station, start/end time, user type | [Bike Share Toronto Ridership Data](https://open.toronto.ca/dataset/bike-share-toronto-ridership-data/) |
| Bike Share Toronto GBFS feed | Station location and dock capacity | [station_information](https://tor.publicbikesystem.net/ube/gbfs/v1/en/station_information) |
| City of Toronto Open Data | 158 neighbourhood boundaries, used to define "downtown" | [Neighbourhoods](https://open.toronto.ca/dataset/neighbourhoods/) |
| Community archive of the GBFS `station_status` feed (Phase 4) | Rentable bikes, disabled bikes, free and disabled docks for every station, about every 16 minutes since April 2024. Collected by Max Halford; combined into one file for a University of Toronto course project. Not an official dataset | [bike-sharing-history](https://github.com/MaxHalford/bike-sharing-history), [toronto-bikeshare-data](https://github.com/ThatRandomUser23/toronto-bikeshare-data) |

**Year used: 2025**, the most recent full year on the portal (checked Nov 2026).
7.81 million raw trips; 7.79 million after cleaning.

### Study stations

Downtown means 13 City neighbourhoods that together approximate the Downtown Plan
area: Bathurst St to the Don River, and Lake Ontario to Bloor St. The City does
not publish the Plan boundary itself as open data. From the downtown stations
that still exist and had 2025 trips, the 40 with the most May–Oct weekday trip
starts plus ends were selected. Together they account for **18.7%** of those
trip ends across the whole system.
List: [outputs/tables/study_stations.csv](outputs/tables/study_stations.csv).

![Study area](outputs/figures/study_area_map.png)

### Data issues found

Each issue is handled in [src/clean.py](src/clean.py) and counted in
[outputs/tables/data_issues.csv](outputs/tables/data_issues.csv).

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
| Dock capacity comes from the 2026 feed and differs from 2025 | 16 of the 37 modelled stations differ at some point in the 2025 archive, e.g. Union Station had 24–27 docks (43 in 2026) and Queens Quay E / Lower Jarvis St 22–23 (49). 1,074 docks at the end of the 2025 season vs 1,114 | Phase 3 uses the 2026 feed; Phase 4 uses the counts observed in 2025 ([observed_docks_2025.csv](outputs/tables/observed_docks_2025.csv)) |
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

The full plan, with the formulations in mathematical notation, is in
[docs/PLAN.md](docs/PLAN.md). How Bike Share Toronto rebalances today, and how
this model relates to it, is in [docs/CURRENT_PRACTICE.md](docs/CURRENT_PRACTICE.md).

## Key findings from the data

All figures are for 2025. "Working days" means Monday–Friday excluding the five
statutory holidays in May–Oct; the data confirms holidays behave like weekends
(2.8% of holiday trips start 7–9am, vs 3.7% on weekends and 11.8% on working days).
Script: [src/eda.py](src/eda.py). Per-station numbers:
[outputs/tables/station_morning_profile.csv](outputs/tables/station_morning_profile.csv).

**1. Demand is seasonal: May–October carries 76.5% of the year's 7.79M trips.**
July peaks at 1.19M. That is why the study uses May–Oct.

![Trips by month](outputs/figures/trips_by_month.png)

**2. Working days and weekends have similar volume but a different shape.**
Both average about 32,000 trips a day. Working days have sharp commuter peaks
at 8am and 5pm; weekends have one broad afternoon hump. Members (annual pass
holders) make 83% of 6–10am working-day trips, compared with 73% of all trips.
Commuters repeat the same journeys, so the morning pattern recurs day after day.
That makes a fixed overnight plan reasonable, and it confirms 6–10am as the
window to protect.

![Trips by hour and rider type](outputs/figures/trips_by_hour_user.png)

**3. The study stations are the busiest in the system.** 16 of the 20 busiest
stations are study stations. The other four are seasonal Toronto Island
stations, a station removed after 2025, and one station just west of the
downtown boundary.

![Busiest stations](outputs/figures/top_stations.png)

**4. In the morning, the downtown edges empty and the core fills, and this
reverses in the evening.** On an average working morning, 10 study stations
lose bikes and 24 gain them. The biggest losers are residential edges: Fort
York/CityPlace (−32 bikes), Bathurst/Front (−26), Regent Park (−17) and
Bay/Wellesley (−16). The biggest gainers are offices and transit: Bay/Albert (+32),
York/Queens Quay (+25) and Union Station (+18). Morning and evening net flows
are strongly negatively correlated (−0.76, excluding the two extreme stations
below).

![Net flow heatmap](outputs/figures/net_flow_heatmap.png)
![Morning vs evening](outputs/figures/am_vs_pm_net_flow.png)

**5. The imbalance is consistent enough to plan for, and overnight
repositioning can absorb it at 37 of the 40 stations.** For the strongly
imbalanced stations, the direction of the morning flow is the same on almost
every day (the 10th–90th percentile range stays on one side of zero). For 37
stations, the morning swing fits within dock capacity on more than 90% of
mornings. So a suitable 6am starting level can prevent failures. Taken
together, 98.8% of station-mornings at those 37 fit. Over a full 24 hours only
79.3% do: the rest needed bikes moved during the day, which this project does
not model ([swing_vs_capacity.csv](outputs/tables/swing_vs_capacity.csv)). For example,
Fort York needs about 34 of its 47 docks filled on a typical morning.

**6. Three stations cannot be fixed overnight: King St W / Bay St, Temperance St
and Front St W / Bay St.** They gain 255, 175 and 56 bikes per morning, against
39, 55 and 19 docks. The recorded trips there could only have ended at those
stations if bikes were being cleared throughout the morning, which looks like
the operator's valet service or daytime vans. The station feed does not mark them
as valet stations, but it is a winter snapshot. These are daytime or valet
stations, not overnight ones. Phase 4 confirms it from observed station counts:
staff clear about 470 bikes a day from them between 6 and 11am.

![Stability and feasibility](outputs/figures/morning_stability_feasibility.png)

**What this means for the optimization**

- Model the 37 stations that overnight repositioning can help. Report the three
  valet-type stations separately instead of letting them dominate the objective.
- Starting levels must be uneven: near-full at the residential edges and
  near-empty in the core. A uniform rule such as "fill everything to 50%" should
  do poorly. Phase 3 tests this directly.

## Optimization results

Scripts: [src/morning.py](src/morning.py) (replay and failure curves),
[src/rebalance.py](src/rebalance.py) (overnight plan and evaluation),
[src/routing.py](src/routing.py) (van route). The formulations are written out
in [docs/PLAN.md](docs/PLAN.md). Both models are solved with HiGHS; Gurobi reaches
the same optimal objective (see [How to run](#how-to-run)).

### Overnight repositioning

**Model.** For each station and each possible 6am level *y*, replaying the
May–Aug training mornings gives the expected failures *g(y)*. The model picks
one level per station to minimise total expected failures. Bikes can only be
moved between stations, and at most a budget *B* of bikes can be moved per
night. The model has 1,225 variables and 76 constraints and solves in under a
second per night with HiGHS. It is also small enough for Gurobi's free licence.

**Evaluation.** For each Sep–Oct test night:
1. Estimate the no-rebalancing 6am inventory.
2. Compute a plan with each policy.
3. Replay that real morning from the planned levels and count failures.

The test mornings are never used to build the plan.

> These Phase 3 results start from a *simulated* 6am state, because the open
> data has no station counts. [Phase 4](#checked-against-observed-station-counts)
> replaces it with the counts observed in 2025. The ranking of the policies
> holds, but the baseline and the size of the improvement change.

![Budget curve](outputs/figures/budget_curve.png)

| Bikes moved per night | 0 | 25 | 50 | 75 | 100 | no limit (142) |
|---|---|---|---|---|---|---|
| Optimised: failures per morning | 73.7 | 46.3 | 32.9 | 27.7 | 27.2 | 28.8 |
| 50% rule: failures per morning | 73.7 | 74.9 | 79.3 | 82.1 | 84.0 | 84.8 |

- **Diminishing returns:** the first 25 bikes remove 27 failures. The step from
  75 to 100 removes less than one. Beyond about 100 bikes the plan starts
  fitting May–Aug patterns that don't fully hold in Sep–Oct, and test failures
  rise slightly. That is why the full table is
  reported, not only the best point.
- **Empty stations are easier to fix than full ones.** At 75 bikes, failed
  pickups fall from 39.0 to 8.6 per morning, and failed returns fall from 34.6
  to 19.1. The plan is limited by the number of empty docks it can create in the
  core, because those bikes must fit somewhere else.

Full results: [rebalancing_results.csv](outputs/tables/rebalancing_results.csv),
per night: [rebalancing_by_night.csv](outputs/tables/rebalancing_by_night.csv).

**What a plan looks like.** On Friday 26 Sep 2025 (the median test night), the
plan fills the residential edges (Bathurst/Front 10 → 31 bikes, Bay/Wellesley
2 → 21) and empties the core (Bay/Albert 33 → 16). Failures that morning: 75
with no rebalancing, 65 with the 50% rule, 17 with the plan.

![Example plan](outputs/figures/plan_example.png)

### Sensitivity to usable capacity

Disabled bikes and docks leave fewer usable docks than GBFS lists (see
[Assumptions](#assumptions)). The downtown evaluation was rerun with every
station's capacity cut by 1 or 2 docks, in the failure curves, the baseline,
both plans and the test replay. Script: [src/sensitivity.py](src/sensitivity.py).

| Unusable docks per station | Bikes moved per night | 0 | 25 | 50 | 75 | 100 |
|---|---|---|---|---|---|---|
| 0 (as reported) | Optimised | 73.7 | 46.3 | 32.9 | 27.7 | 27.2 |
| | 50% rule | 73.7 | 74.9 | 79.3 | 82.1 | 84.0 |
| 1 | Optimised | 75.8 | 49.2 | 35.9 | 31.0 | 30.7 |
| | 50% rule | 75.8 | 80.0 | 84.2 | 89.3 | 91.8 |
| 2 | Optimised | 79.5 | 53.0 | 40.2 | 35.3 | 35.4 |
| | 50% rule | 79.5 | 86.4 | 92.9 | 98.1 | 101.6 |

Failed pickups + returns per morning, 43 held-out mornings. Each failure type
separately: [capacity_sensitivity.csv](outputs/tables/capacity_sensitivity.csv).

- **The ranking holds at every budget.** The optimised plan beats no
  rebalancing on all 43 test mornings in every case but one (42 of 43 with 2
  docks lost and 100 bikes). The 50% rule stays worse than doing nothing, and
  more so as capacity shrinks.
- **So does the 75-bike point.** Across the four 25-bike steps, each extra
  bike avoids about 1.1, 0.5, 0.2 and then 0.0 failures at every buffer.
  Failures avoided at 75 bikes barely change (46.0, 44.8, 44.3); the absolute
  counts rise for every policy.

### Van routing for one cluster

**Model.** This is a single-van pickup-and-delivery tour from the depot at
25 Booth Ave, covering the 12 stations with the largest moves in the example
plan. Those 12 account for 126 of its 150 pickups and drops. Binary arc
variables choose the route, load variables enforce van capacity, and visit-order
constraints prevent disconnected sub-tours. Unfinished moves are penalised. The
model has 336 variables and 326 constraints and solves to proven optimality.

![Route map](outputs/figures/route_map.png)

| Van capacity | Optimised route | Greedy nearest-useful route |
|---|---|---|
| 10 bikes | 24.9 km, 29 of 126 not done | 21.1 km, 51 not done |
| 20 bikes | 24.9 km, **1** not done | 20.2 km, **36** not done |
| 30 bikes | 20.8 km, 0 not done | 20.2 km, 10 not done |

- The greedy route is shorter because it skips work. It arrives full where
  bikes must be picked up, or empty where they must be dropped. The optimised
  route visits stations with surplus bikes before stations that need them.
- A 10-bike van cannot finish this plan in one tour even with an optimal
  route. The gap closes at 20 bikes, and at 30 bikes the route is both complete
  and short. Van size is a real lever for this operation.

Stop list for the 20-bike van:
[route_stops_Q20.csv](outputs/tables/route_stops_Q20.csv).

### Wider network: the 145 busiest stations

**Set-up.** The same model and evaluation, applied to the 150 busiest stations
system-wide (51% of May–Oct working-day trip ends). The same rule removes 5
valet-type stations, leaving 145: 117 downtown and 28 just outside it, mainly
in Liberty Village, West Queen West and Little Italy. The model has 4,062 variables,
about twice the free Gurobi licence's limit, and HiGHS solves each night in
under a second. Run with `python src/rebalance.py wide`.

![Budget curve, wide](outputs/figures/budget_curve_wide.png)

| Bikes moved per night | 0 | 100 | 200 | 300 | 400 | no limit (501) |
|---|---|---|---|---|---|---|
| Optimised: failures per morning, all 145 | 249.8 | 153.2 | 104.0 | 81.2 | 72.0 | 71.9 |
| Optimised: of which at the 37 downtown stations | 73.7 | 44.3 | 30.2 | 25.1 | 24.6 | 25.1 |
| 50% rule: failures per morning, all 145 | 249.8 | 259.2 | 278.5 | 314.5 | 340.4 | 345.6 |

- **The same pattern at four times the scale.** The plan beats no rebalancing
  on all 43 test mornings. The 50% rule is again worse than doing nothing, and
  more so the more bikes it moves.
- **Downtown benefits from a wider network.** Optimised alone, the 37 downtown
  stations bottom out at 27.2 failures per morning, because bikes cleared from
  the core have to fit into other downtown stations. In the wide model they
  reach 24.6 (−10%), because residential stations just outside downtown need
  those bikes for their own morning.
- **Small budgets are spent where they help most,** which is not always
  downtown. At 100 bikes, the downtown stations get less help than in the
  downtown-only plan.

Results: [rebalancing_results_wide.csv](outputs/tables/rebalancing_results_wide.csv).

### Routing the whole night with several van tours

**Method (cluster first, route second).**
1. **Seeds:** sort the plan's stations by compass angle around the depot and
   cut them into K wedges of equal work (the classic sweep heuristic). The
   wedge centres become seeds.
2. **Balanced assignment** (Fisher–Jaikumar style): a small MIP assigns each
   station to a tour. It minimises distance to the tour's seed, subject to
   each tour's net bikes (drops minus pickups) being within one van load, so
   the tour can start and end at the depot, and at most 12 stops per tour.
3. **Routing:** each tour is routed with the single-van MIP above.

A station needing more than one van load (for example +23 bikes) is visited
twice. One van can run several tours in a shift. Script:
[src/multivan.py](src/multivan.py).

![Multi-van downtown](outputs/figures/multivan_map.png)

| Plan | Tours | Total km | Longest tour | Driving time at 30 km/h | Pickups/drops done |
|---|---|---|---|---|---|
| Downtown (75 bikes, 24 stops) | 2 | 36.7 | 20.1 km | 1.2 h | 150 of 150 |
| Wide (300 bikes, 105 stops) | 9 | 168.7 | 23.8 km | 5.6 h | 600 of 600 |

**Balance matters more than geography.** Grouping downtown stations by angle
alone leaves 59 of 150 moves undone with 3 tours, and 30 with 4–5 tours. A wedge
that is mostly pickups fills the van after 20 bikes. With balanced assignment,
every tour count completes the plan, so the fewest tours is also the shortest
total distance. On the wide plan, angle-only wedges cannot even stay within
12 stops.

![Multi-van wide](outputs/figures/multivan_map_wide.png)

Stop lists: [multivan_tours.csv](outputs/tables/multivan_tours.csv),
[multivan_tours_wide.csv](outputs/tables/multivan_tours_wide.csv). All
tour counts: [multivan_results.csv](outputs/tables/multivan_results.csv),
[multivan_results_wide.csv](outputs/tables/multivan_results_wide.csv).

### Checked against observed station counts

Phase 3 never saw how many bikes a station really held. A community archive of
the live station-status feed has a snapshot of every station about every 16
minutes through the 2025 season (see [Data](#data)). Phase 4 uses it to test
the replay, to start every policy from the real 2025 state, and to score what
the operator actually did. Scripts: [src/snapshots.py](src/snapshots.py) (data),
[src/observed.py](src/observed.py) (analysis).

**The archive is usable.** It covers all 43 test mornings and 65 of 84 training
mornings. Its counts move with the trips: between consecutive morning
snapshots, the change in bikes docked equals arrivals minus departures exactly
in 76.7% of 56,205 cases, and within one bike in 96.2%. Shifting the snapshot
times by two minutes either way makes the match worse (65.1% and 53.3%), so the
two clocks agree.

**The replay works.** Each test morning was started from the observed 6am count
and replayed with the recorded trips. The replayed count is within one bike of
the later snapshots 89.5% of the time (mean error 0.7 bikes): 98.9% in the
first hour, then 94.8%, 85.0% and 78.0%. The replay is empty at 78% of the
moments a station was observed empty, and full at 81% of those it was observed
full. Measured directly, the 37 stations had no rentable bike at 8.6% of test-
morning snapshots and no free dock at 6.5%.

![Validation example](outputs/figures/observed_validation_example.png)

**Phase 3's simulated start was off.** Its 6am counts were a median 4 bikes
from the observed ones, and within 3 bikes on only 44% of station-mornings. On
the example morning above, Bathurst/Front really started with 25 bikes, not 10.

**Policies from observed starting states.** For each test night, the station
counts at 9pm the evening before are observed and rolled forward to 6am with
that night's trips and no vans. That is the "no overnight moves" state, and the
plans start from it too. The operator's real result is the observed 6am state.
Every policy is then replayed over the same real morning, with each station's
usable capacity (rentable bikes plus free docks) observed at 6am.

| Overnight policy | Bikes moved per night | Failed pickups | Failed returns | Total per morning | Mornings better than the operator |
|---|---|---|---|---|---|
| No overnight moves | 0 | 39.8 | 20.5 | 60.3 | 1 of 43 |
| What the operator actually did | 31 | 22.1 | 15.9 | 37.9 | |
| Optimised, same effort as the operator | 31 | 21.8 | 15.5 | 37.3 | 21 |
| Optimised | 25 | 23.7 | 15.4 | 39.1 | 19 |
| Optimised | 50 | 15.3 | 14.4 | 29.7 | 33 |
| Optimised | 75 | 13.2 | 15.6 | 28.8 | 33 |
| Optimised | 100 | 13.7 | 18.4 | 32.2 | 28 |
| Fill to 50% rule | 50 | 48.6 | 25.3 | 73.8 | 2 |

- **The operator's overnight work pays off:** from 60.3 to 37.9 failures per
  morning.
- **At the same effort, the plan only ties it.** The plan gains by moving more:
  with 50 bikes it reaches 29.7 (−22%). 75 bikes adds little and 100 is worse,
  because the plan fits May–Aug patterns that don't fully hold in Sep–Oct. From
  observed states, the diminishing-returns point is about 50 bikes, not 75 as in
  Phase 3. That holds for recorded trips only: with the missing riders added
  back, failures keep falling up to 100 bikes
  ([Phase 4b](#missing-demand-how-much-and-do-the-results-hold)).
- **The operator adds working bikes; the model does not.** Overnight trips
  drain about 26 bikes from this group (448 at 9pm, 421 by 6am without moves).
  In rentable bikes, the operator drops about 29 a night at these stations,
  mostly in one or two drops of 10 or more, and picks up about 7 (counting
  changes of 3 bikes or more). Net of every change, the group gains about 18
  working bikes. Bike IDs (Phase 5) show this is mostly a swap,
  not extra bikes: counting disabled bikes too, the group loses bikes
  overnight. The plan only moves bikes between the 37 stations, so the
  equal-effort comparison slightly favours the operator. "Bikes moved" for
  the operator is the larger of drops and pickups of 3 or more bikes at a
  station.
- **Like for like, but still replayed.** Every policy is replayed without vans
  during the morning, though the operator does move bikes then (below), so the
  operator's real morning was probably better than 37.9. The comparison
  between policies is fair; the absolute numbers are replayed estimates.

Results: [observed_results.csv](outputs/tables/observed_results.csv), per night:
[observed_by_night.csv](outputs/tables/observed_by_night.csv), per station and
night: [observed_station_states.csv](outputs/tables/observed_station_states.csv),
checks: [observed_validation.csv](outputs/tables/observed_validation.csv),
[observed_coverage.csv](outputs/tables/observed_coverage.csv).

**How the operator rebalances.** A change in a station's count that trips don't
explain, of 3 bikes or more between snapshots, is counted as an operator move:

![Operator moves](outputs/figures/observed_operator_moves.png)

- At the 37 modelled stations, bikes are added and removed around the clock,
  about 144 added and 156 removed per working day, including about 6 each way
  per hour during the morning peak.
- At the three valet-type stations from Phase 2, about 495 bikes a day leave
  without a trip, 470 of them between 6 and 11am, and about 238 come back,
  mostly between 3 and 8pm. This confirms finding 6: staff clear those
  stations during the morning; overnight vans could not.

Hourly figures: [observed_operator_moves.csv](outputs/tables/observed_operator_moves.csv).
Evening hours are scaled up for the archive's sparser snapshots.

### Missing demand: how much, and do the results hold?

The trip data records only riders who found a bike or a free dock. While a
station is empty its pickups go unrecorded, and while it is full its returns
do. The trips were recorded under the operator's real 2025 station counts, so
replaying them can never charge that operation for the riders it turned away,
or credit a plan for serving them. The Phase 4 comparison therefore leans
toward what the operator did. Phase 4b measures how often this happened and
reruns the comparison with the missing riders added back. Script:
[src/censored.py](src/censored.py).

**Measured: stations run out every morning.** This comes straight from the
snapshots, with no replay. On working-day mornings, May–Oct 2025, the 37
stations had no rentable bike at 7.5% of 6–10am snapshots and no free dock at
4.8%, so one or the other 12.3% of the time. Counting times with two or fewer
bikes or docks left, it was 36.0% (25.3% with one or fewer). Low is not always
bad, since office stations should start the morning nearly empty, so 12.3% stays
the main measure. Half of station-mornings (51.6%)
hit one at least once, and 34 of the 37 stations spend 5% or more of the
morning at one. Bikes are already gone at 6am at stations that ended the night
low, and run out again around 8:30. Docks run out after 8:30 as the office core
fills. Snapshots are taken about every 16 minutes, at times unrelated to a
station's state, so the shares of time are unbiased. The share of
station-mornings is a minimum, because a short spell can fall between two
snapshots.

![Time at the cap](outputs/figures/censored_time_at_cap.png)

**Filling in the missing riders.**

1. Rebuild each station's count minute by minute, 6–10am, twice: forward from
   the previous snapshot and back from the next, with the recorded trips. They
   disagree only when the operator moved bikes between snapshots, at a time
   the data doesn't show; such a minute counts as half empty (or half full).
   The rebuilt count is empty 8.9% and full 6.5% of test-morning minutes,
   against 8.6% and 6.5% of snapshots, and per station the two differ by under
   one percentage point on average.
2. Estimate each station's pickup rate per 15-minute slot from the minutes it
   had a bike, and its return rate from the minutes it had a free dock. Scale
   both by how busy that morning was.
3. Add random pickups during the minutes it was empty, and random returns
   during the minutes it was full.

What a turned-away rider did next is not recorded, so two versions bracket it:

- *Nothing removed:* each added pickup is a whole lost trip, so its return is
  added too, at a destination drawn from that station's recorded trips. A
  rider turned away from a full dock counts at the station they wanted and
  also keeps the recorded return at the one they used, so this version adds
  the most demand.
- *Moved from nearby:* the rider used another modelled station within 500 m,
  within 15 minutes. That recorded pickup or return is moved to the station
  they wanted. Added events with no such match are handled as above.

On a test morning this adds about 112 pickups and 80 returns, against 1,886
recorded at these stations (10%). In the second version, two thirds of them
match a recorded event nearby. Every policy is scored on 10 random filled-in versions
of each test morning; plans learn from filled-in training mornings made the
same way. Training uses the 65 May–Aug mornings the archive covers, since
without snapshots there is no way to tell when a station was capped, so the
recorded column below is rerun on those same 65 mornings.

| Overnight policy | Bikes moved per night | Recorded trips | Filled in, nothing removed | Filled in, moved from nearby | Mornings better than the operator (filled in) |
|---|---|---|---|---|---|
| No overnight moves | 0 | 60.3 | 228.8 | 204.0 | 9 / 9 of 43 |
| What the operator actually did | 31 | 37.9 | 216.3 | 192.1 | |
| Optimised, same effort as the operator | 31 | 37.9 | 182.3 (−16%) | 161.2 (−16%) | 43 / 43 |
| Optimised | 25 | 40.0 | 189.5 (−12%) | 167.4 (−13%) | 41 / 41 |
| Optimised | 50 | 30.0 | 159.9 (−26%) | 142.2 (−26%) | 43 / 43 |
| Optimised | 75 | 29.4 | 138.9 (−36%) | 125.6 (−35%) | 43 / 43 |
| Optimised | 100 | 32.6 | 126.6 (−41%) | 117.4 (−39%) | 43 / 43 |
| Fill to 50% rule | 50 | 73.8 | 230.4 | 204.3 | 13 / 13 |

Failed pickups + returns per morning, 6–10am; percentages are against the
operator in the same column. Across the 10 random fill-ins, every total stays
within 5 of its average. In every one of them each optimised plan beats the
operator and the operator beats no moves; only the 50% rule and no moves swap
places.

- **Replayed counts on recorded trips are far too low.** With the missing
  riders added back, the operator's mornings have 192–216 replayed failures,
  not 37.9. Recorded trips can rank policies, but cannot say how many riders
  were turned away.
- **The ranking holds.** The optimised plan beats the operator, which beats no
  overnight moves. The 50% rule is no better than no moves, and beats the
  operator on only 13 of 43 mornings.
- **Recorded trips understated the plan.** At the operator's effort the plan
  only tied it on recorded trips; with the missing riders it wins on every
  test morning, by about 16%.
- **The 50-bike ceiling does not hold.** On recorded trips, gains stop at about
  50 bikes. Filled in, failures keep falling to 100 bikes, the largest budget
  tested. Part of this may come from the fill-in itself: the plan learns from
  filled-in mornings made the same way as the test ones.
- **The plan's shape holds, and gets sharper.** Each station's best 6am level
  (the middle of its lowest-failure range, at its usual capacity) correlates
  0.94–0.95 between recorded and filled-in demand. The changes point the same
  way as before, only further: stations that run empty should start fuller,
  and stations that fill should start emptier. Bay St / College St had no bike
  in 26% of test-morning snapshots. Its recorded trips miss about 6 pickups a
  morning on top of the 22 recorded, so its best start rises from 18% full to
  32–39%. Widmer St / Adelaide St W rises from 55% to 91%; Queens Quay E /
  Lower Sherbourne, which fills, falls from 71% to 50%.

Results: [censored_results.csv](outputs/tables/censored_results.csv), per
station (time at the cap, missing riders, best 6am level):
[censored_stations.csv](outputs/tables/censored_stations.csv), fill-in counts:
[censored_fill.csv](outputs/tables/censored_fill.csv), by time of morning:
[censored_cap_by_slot.csv](outputs/tables/censored_cap_by_slot.csv), summary:
[censored_summary.csv](outputs/tables/censored_summary.csv).

### Where moved bikes go (bike IDs)

Snapshots show how many bikes a station gains or loses without a trip, but not
where they went. Every trip also records which bike was ridden. If a bike's
trip ends at one station and its next trip starts at another, someone moved it
in between. Script: [src/moves.py](src/moves.py).

**Moves.** In 2025, 528,773 of 7.78 million consecutive trip pairs (6.8%) don't
connect. Of the 413,198 in May–Oct:

| Kind of move | Share | Median idle time | Median distance |
|---|---|---|---|
| Same day | 36% | 3.7 h | 1.9 km |
| Overnight: left after 6pm, ridden the next working morning before 10am | 10% | 10.1 h | 2.6 km |
| Other, within 24 hours | 24% | 17.7 h | 2.9 km |
| Idle over 24 hours: likely repair or storage, left out below | 29% | 46.0 h | 3.3 km |

**Station ledger.** Every pickup, return, move and snapshot at every station
goes on one timeline (14.6 million rows, `data/processed/ledger_2025.parquet`).
A move happened at some time between the two rides. Where a station's snapshots
show a gain or loss that trips don't explain, inside that window, the move is
placed in that snapshot interval: for 42% of origins and 30% of destinations.

**Checks.**

- *Bike by bike.* A bike is certainly at a station between being returned
  there and next taken there (within 24 hours), and possibly there during a
  move or a longer stay. Built from bike IDs alone, that range contains the
  bikes docked in 94.9% of all 2.1 million May–Oct snapshots (98.0% within one
  bike, 96.6% at the 37 stations), though the range is wide (median 8 bikes).
- *Against the snapshots, at the 37 stations, 9pm–6am on the 43 test nights.*
  Bike IDs place about 28 drops and 36 removals a night, a net loss of about
  8. The snapshots give a net gain of about 25 rentable bikes, but a net loss
  of about 20 bikes docked (rentable plus disabled). That is the like-for-like
  count, since bike IDs follow physical bikes. Per station and night, the
  bike-ID net correlates 0.75 with it and has the same sign 81% of the time
  when the snapshots show a change of 3 or more. Bike IDs miss bikes taken
  away for repairs lasting over a day, which likely explains most of the gap.

**What it shows.**

- **The operator swaps bikes more than it adds them.** Overnight, the 37
  stations gain working bikes and lose bikes overall: broken bikes go out and
  working ones come in, or are fixed on the spot; the counts can't tell which.
  Phase 4's "about 18 a night from elsewhere" (net rentable bikes, after
  replaying the night's trips with dock limits) is real for riders, but it
  isn't extra bikes.
- **It moves bikes the way the plan says.** About 340 bikes a night move
  overnight across the system, 91% of them between neighbourhoods. The biggest
  net sources are the office core and waterfront: Yonge-Bay Corridor (−23 a
  night), St Lawrence–East Bayfront (−13) and Harbourfront–CityPlace (−9). The
  biggest net receivers are the residential edge: Church-Wellesley (+40),
  Bay-Cloverhill (+21), Annex (+17) and University (+15). That matches the
  optimised plan: start the core nearly empty and the edge nearly full.
- **Moves are not short.** Overnight moves have a median straight-line
  distance of 2.6 km; only 16% are within 1 km and 39% are over 3 km. A
  whole-city version of the model would need distance costs with a reach of
  about 6 km (90% of moves), not just nearby neighbours.
- **The 37 stations trade with their surroundings.** About 34 bikes a night
  arrive and about 33 leave on Sep–Oct test nights; 89% of arrivals come from
  outside the 37, mostly Fort York–Liberty Village, Yonge-Bay Corridor and
  Harbourfront–CityPlace.
- **South Riverdale is the largest net source (−27 a night), but it isn't
  riders.** Most of it leaves from Polson Pier (about 11 a night) and the
  station at the operator's depot, 25 Booth Ave (about 2), which look like
  operator staging points.
- **Not every move is rebalancing, but the picture holds without the doubtful
  ones.** A move is any bike that turns up elsewhere without a recorded ride.
  Of the overnight moves, 3.9% start or end at Polson Pier or 25 Booth Ave
  (repaired bikes going back out), and 2.7% contain a trip the cleaning step
  dropped (mostly records under 60 seconds that start and end at different
  stations, or bikes never returned to a dock). Leaving both out gives about
  316 likely rebalancing moves a night instead of 338. Net flows barely move:
  Church-Wellesley +36 (was +40), Bay-Cloverhill +20, Annex +16, Yonge-Bay
  Corridor −23, St Lawrence −13. Only South Riverdale changes much, from −27
  to −14. What can't be filtered out is a broken bike taken for repair and
  put back within a day: bike IDs show it as an ordinary move, so "taken
  away" also counts repair collection.

![Overnight flows](outputs/figures/moves_overnight_flows.png)

**Interactive map.** [Toronto rebalancing map](https://claude.ai/artifact/6YRwYT7Ls38134Qti1DNQv)
(source: [outputs/web/rebalancing_map.html](outputs/web/rebalancing_map.html), data from
[src/moves_web.py](src/moves_web.py)) shades every neighbourhood by net bikes moved,
overnight or during the day, for likely rebalancing or all moves. Clicking an area
draws where its bikes come from and go. An hour-of-day chart shows a spike of
about 230 bikes taken away at 9am, 84% of them at four Bay St stations led by
King St W / Bay St: morning clearing at the busiest office stations.

Results: [moves_summary.csv](outputs/tables/moves_summary.csv), by kind:
[moves_by_kind.csv](outputs/tables/moves_by_kind.csv), neighbourhood flows:
[moves_overnight_od.csv](outputs/tables/moves_overnight_od.csv), net by area:
[moves_balance.csv](outputs/tables/moves_balance.csv), into and out of the 37:
[moves_downtown37.csv](outputs/tables/moves_downtown37.csv), checks:
[moves_check_phase4.csv](outputs/tables/moves_check_phase4.csv),
[moves_inventory_check.csv](outputs/tables/moves_inventory_check.csv).

### Which stations to fix first

The plans above say how many bikes to move. This step asks where the operator's
real 6am counts are furthest off, and what a small addition would fix. Script:
[src/focus.py](src/focus.py).

**Method.** A station's best range is every 6am level whose expected failures,
from the May–Aug mornings, are within 0.25 of the lowest. A station is picked if
it was outside that range in the same direction on at least 60% of May–Aug
mornings, by 4 bikes or more on average. That gives four stations with too many
bikes and three with too few. On each Sep–Oct test morning, bikes are then moved
one at a time from the first group to the second, starting from the count the
operator really left at 6am.

| Station | Role | Median bikes at 6am, Sep–Oct | Best range | Mornings outside it (too many / too few) | Net change with 10 extra bikes |
|---|---|---|---|---|---|
| Queens Quay E / Lower Jarvis St | too many | 20 | 2–7 | 98% / 0% | −2.3 |
| York St / Queens Quay W | too many | 26 | 3–9 | 91% / 0% | −2.1 |
| Queens Quay / Yonge St | too many | 40 | 1–14 | 84% / 0% | −4.6 |
| Bay St / Queens Quay W (Ferry Terminal) | too many | 8 | 1–4 | 65% / 9% | −1.0 |
| Bay St / Wellesley St W | too few | 5 | 25–29 | 0% / 95% | +8.4 |
| King St W / Charlotte St | too few | 15 | 13–16 | 47% / 23% | +0.8 |
| King St W / Portland St | too few | 17 | 17–25 | 12% / 47% | +0.8 |

**With the operator's own morning moves (the main result).** The operator also
moves bikes between 6 and 10am, including about 21 a morning into Bay St /
Wellesley St W. Leaving those out, as Phases 3 and 4 do, overstates what extra
overnight bikes add, so they are replayed here. Failed pickups + returns per
morning, 43 test mornings, each move placed midway between its two snapshots:

| Extra bikes moved overnight | Filled in, nothing removed | Filled in, moved from nearby | Recorded trips |
|---|---|---|---|
| 0 | 188.3 | 168.6 | 12.6 |
| 10 | 174.8 (−7%) | 156.8 (−7%) | 11.9 |
| 20 | 166.5 (−12%) | 150.5 (−11%) | 12.3 |

With 10 extra bikes, 12–14 failures are avoided wherever in the gap the moves are
placed, and 42–43 of 43 mornings improve. Recorded trips show almost no gain
(0.4–1.4), and could not: they are the trips that succeeded under exactly those
moves. So the gain rests on the estimate of missing riders.

**Without morning moves,** as in Phase 4:

| Extra bikes moved, on top of the operator | Recorded trips | Filled in, nothing removed | Filled in, moved from nearby | Mornings better (recorded / filled in) |
|---|---|---|---|---|
| 0 | 37.9 | 216.3 | 192.1 | |
| 10 | 30.0 (−21%) | 199.7 (−8%) | 176.5 (−8%) | 35 / 43 |
| 20 | 26.0 (−31%) | 187.5 (−13%) | 166.4 (−13%) | 36 / 43 |

- **It is mostly one fix:** take bikes from Queens Quay and leave them at
  Bay St / Wellesley St W. The two King St W stations needed bikes in May–Aug but
  were mostly in range by Sep–Oct.
- **The operator already knows about Bay St / Wellesley St W:** it tops it up
  during the rush. The test keeps those top-ups and adds bikes the night
  before.
- **What this does not show.** The stations come from May–Aug data only, but the
  60% and 4-bike cut-offs were set after a first look at Sep–Oct, so read the
  result as a strong lead, not a clean test. Van time and cost are not
  modelled, and the operator may have reasons to keep bikes on the waterfront.

Results: [focus_stations.csv](outputs/tables/focus_stations.csv),
[focus_results.csv](outputs/tables/focus_results.csv), per morning:
[focus_by_morning.csv](outputs/tables/focus_by_morning.csv), with morning moves:
[focus_daytime.csv](outputs/tables/focus_daytime.csv),
[focus_morning_moves.csv](outputs/tables/focus_morning_moves.csv).

### Do more bikes mean more riders?

The missing-rider estimate assumes that people keep coming at the usual rate
while a station is empty. The 2025 data allows a check, because the same station
started some mornings with more bikes than others. Script:
[src/natural.py](src/natural.py).

**Method.** Each station's mornings are split at its median observed 6am count,
separately for May–Aug and Sep–Oct. Pickups are adjusted for how busy the other
stations were that morning. If the estimate is right, recorded pickups should
rise by about as much as estimated missed pickups fall.

Bay St / Wellesley St W, Sep–Oct, averages per morning, 6–10am:

| | Mornings with fewer bikes (21) | Mornings with more bikes (20) |
|---|---|---|
| Bikes at 6am | 1.0 | 15.3 |
| Time with no bike | 43% | 9% |
| Recorded pickups | 29.7 | 39.4 |
| Missed pickups (estimated) | 14.4 | 6.1 |
| Total | 44.1 | 45.5 |

Average change from fewer to more bikes, at the 16 stations with no bike at least
8% of the time (± standard error across stations):

| | May–Aug | Sep–Oct |
|---|---|---|
| Recorded pickups | +4.4 ± 0.5 | +4.2 ± 0.7 |
| Missed pickups (estimated) | −3.3 ± 0.3 | −3.9 ± 0.5 |
| Total | +1.0 ± 0.5 | +0.3 ± 0.6 |

- **More bikes went with more recorded rides,** at all 16 stations in May–Aug and
  15 of 16 in Sep–Oct. This part is measured, not estimated.
- **The rise is about the size the estimate predicts,** slightly larger in
  May–Aug. Total demand stays close to level, so the extra rides look like
  riders who would otherwise have been missed.
- **What this does not show.** The mornings were not chosen at random: the
  operator may leave more bikes when it expects more riders. It also cannot show
  whether new riders would come over months if a station became reliable. Only a
  trial could.

Results: [natural_stations.csv](outputs/tables/natural_stations.csv),
[natural_summary.csv](outputs/tables/natural_summary.csv).

### What an operator could take from this

1. **Set station-specific targets from history, not a uniform fill level.**
   This is the single biggest gain, and it costs nothing but analysis.
   Start with the waterfront and Bay St / Wellesley St W: 10 more bikes a night
   there is the smallest change tested, and is estimated to avoid 12–14 failures a morning.
2. **Move at least 50 bikes per night** for this downtown group, about 20 more
   than the operator moved at these stations overnight in 2025. That cuts
   replayed morning failures by about a fifth on recorded trips, and by about
   a quarter once the riders the data misses are added back. Recorded trips
   suggest little value beyond 50; with the missing riders, gains continue to
   at least 100. Where to stop is the least certain number here.
3. **Three stations need a daytime answer, and get one.** King/Bay, Temperance
   St and Front/Bay receive several times their dock count every morning, which
   no overnight plan can fix. The 2025 counts show staff clearing about 470
   bikes from them between 6 and 11am.
4. **Route with van capacity in mind.** A good plan carried out by a
   capacity-blind route loses about 30% of its moves.
5. **Plan across neighbourhood boundaries.** Downtown and the residential ring
   around it swap bikes every morning. Planning them together helps both.
6. **Build tours that balance pickups and drops,** not just tours that are
   close together. A full night across the 145 busiest stations is about nine
   20-bike van tours and roughly 5–6 hours of driving, plus handling time.

## Assumptions

Every assumption is set in [src/config.py](src/config.py) and can be changed there.

| Assumption | Value | Why |
|---|---|---|
| Study subset | 40 busiest downtown stations (13 City neighbourhoods; see Data) | Keeps every model inside Gurobi's free licence (≤ 2,000 variables), so either solver can reproduce the results |
| Season | Weekdays, May–October | Peak season, when imbalance is worst |
| Protected window | Weekdays, 6–10am | Commuter peak; confirmed or revised in Phase 2 |
| Van capacity | 10, 20 and 30 bikes (20 central) | No public figure exists, so it is run as scenarios ([current practice](docs/CURRENT_PRACTICE.md)) |
| Depot | 25 Booth Ave | Operator depot used in the prior Toronto study |
| Road distance | 1.3 × straight-line distance | Standard circuity approximation; no road network used |
| No-rebalancing 6am inventory (Phase 3) | Each station starts the previous day at 6am 50% full; that day's real trips are replayed to 6am | No inventory history is published. Over a full day, a station's swing (highest minus lowest running bike count) exceeds its dock count on 20.7% of station-days at the 37 stations (21.2% for the 6am-to-6am window replayed here), and on more than 10% of days at 23 of them. Those trips could only happen because bikes were moved during the day. So the baseline is a "no vans for a day" reference, not an estimate of the real 2025 6am state, and failures avoided are measured against that reference. Phase 4 replaces it with observed counts |
| Failure weights | A failed pickup and a failed return count equally | A choice, not a neutral default: a failed return usually means a detour to the next station, while a failed pickup may lose the trip. Weights are kept equal; results report each type separately so they can be weighed differently |
| Usable capacity (Phase 3) | Every dock is usable (`CAPACITY_BUFFER = 0`) | A disabled bike fills a dock and cannot be ridden. A live GBFS snapshot on 25 Nov 2026 found a disabled bike at 26 of the 40 study stations and a disabled dock at 5: 58 unusable docks, 4.7% of capacity, median 1 per station ([station_status_2026-11-25.csv](outputs/tables/station_status_2026-11-25.csv), from [src/status_snapshot.py](src/status_snapshot.py)). It is a November snapshot, not the 2025 season. Results with 1 and 2 unusable docks per station: [Sensitivity to usable capacity](#sensitivity-to-usable-capacity) |
| Train / test split | Plans learn from May–Aug mornings and are scored on Sep–Oct mornings | Mirrors planning from past weeks |
| Bike conservation | The overnight plan only moves bikes between the 37 stations | No bikes added to or removed from the group |
| Depot stock | In the routing model the van may leave the depot loaded and bring bikes back | The routed 12-station subset is not balanced on its own |
| Wide scope | 150 busiest stations system-wide, minus islands, stations with no 2025 history and valet-type stations (145 left) | Covers half of all trip ends; same rules as the downtown set |
| Tours | At most 12 stops per tour; a station needing more than one van load is visited twice; one van can run several tours | Keeps each route model quick; matches how a dispatcher would split work |
| Van speed | 30 km/h, driving only | As assumed in McNee & Miller (2023); handling time is not published |
| Unfinished-move penalty | 5 km-equivalent per pickup or drop not done | Makes completing the plan the priority; distance breaks ties |
| Overnight window (Phase 4) | 9pm the evening before to 6am | After the evening peak. Every test night has a snapshot within 16 minutes of 9pm; 10pm has gaps in the archive |
| Observed state (Phase 4) | Nearest snapshot within 16 minutes, moved to the exact time with the recorded trips | Snapshots arrive about every 16 minutes |
| Usable capacity (Phase 4) | Rentable bikes + free docks at 6am, per station and morning, for every policy | Disabled bikes and docks, and docks the feed doesn't account for, cannot be used |
| Operator move (Phase 4) | A change of 3 or more bikes that trips don't explain | Smaller changes are mostly a trip on the other side of a snapshot, or a bike becoming unrentable |
| Missing demand (Phase 4b) | Count rebuilt per minute forward from the previous snapshot and back from the next (a minute counts half where they disagree). Each station's rate per 15-minute slot, from the minutes it had a bike (pickups) or a free dock (returns), times that morning's busyness; added at random during empty or full minutes; 10 random fill-ins | Demand during a spell cannot be observed; the slot's average is the simplest estimate, and more likely too low than too high (see [Limitations](#limitations)) |
| Operator move from bike IDs (Phase 5) | A bike's next ride starts at a different station from where its last ride ended. Overnight: left after 6pm, next ridden on a working morning before 10am | The bike can only have got there by being moved |
| Repair or storage (Phase 5) | Moves after more than 24 hours idle are kept out of rebalancing figures | A bike idle that long was probably repaired or stored; 29% of moves |
| Likely rebalancing (Phase 5) | Also leaves out moves that start or end at Polson Pier or 25 Booth Ave, or that contain a trip the cleaning step dropped | Repaired bikes leave from the depot; a dropped trip may be the ride that explains the "move". 6.6% of overnight moves |
| Turned-away riders (Phase 4b) | Two versions: the trip is lost (nothing removed), or the rider used a modelled station within 500 m (straight line) and 15 minutes | What riders did is not recorded; the two versions bracket it |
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
  is an estimate that could be too high or too low. Measuring failures directly
  would need minute-by-minute station counts, which are not published.
  [Phase 4b](#missing-demand-how-much-and-do-the-results-hold) fills in the
  missing riders, which leaves four gaps:
  - Demand during an empty or full spell cannot be observed. The fill-in uses
    the station's average for that slot. In the 15 minutes before a spell
    starts, recorded demand runs 41–50% above that average, which suggests
    spells begin in surges and the fill-in is more likely too low than too
    high. That is not proof, because the pickups that empty a station also
    make the minutes before it busy.
  - Riders who have learned that a station is usually empty stop trying, and
    leave no trace in any public data.
  - What turned-away riders did next is bracketed by two versions, not known.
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
- **Daytime rebalancing is not modelled.** The real operator also moves bikes
  during the day, and often: over 24 hours the swing exceeds dock capacity on
  20.7% of station-days (see [Assumptions](#assumptions)). Phase 4 measures
  those moves but still replays every morning without them. So absolute failure
  counts are not a forecast of what riders experienced.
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
- **Season drift.** Plans learned on May–Aug lose a little accuracy on Sep–Oct,
  which shows up once more than about 100 bikes are moved (75 from observed
  states in Phase 4).
- **Whole-night routing is a heuristic.** Each tour is routed optimally, but
  the split into tours (sweep seeds plus balanced assignment) is not proven
  optimal, and neither is the total distance.
- **Tour times are driving only** (30 km/h). Loading and unloading time is not
  published, so real tours take longer.
- **Distances** are straight-line × 1.3, not road-network shortest paths.

## How to run

```bash
.venv/bin/pip install -r requirements.txt
./run_all.sh          # download → clean → EDA → optimise and evaluate → route → check against observed counts → missing demand → bike-ID moves → stations to fix first
```

**Solver.** The models are written once in PuLP ([src/solver.py](src/solver.py)).
By default they are solved with **HiGHS**, which is open source, needs no
licence and is installed by `requirements.txt`. To use **Gurobi** instead:

```bash
.venv/bin/pip install gurobipy
SOLVER=gurobi ./run_all.sh     # the free restricted licence is enough here
```

When Gurobi is available, [src/solver_check.py](src/solver_check.py) solves a
sample with both solvers. HiGHS and Gurobi reached the same optimal objective on
24/24 overnight instances and 3/3 routing instances
([solver_check.csv](outputs/tables/solver_check.csv)). When two plans tie on
expected failures, the solvers may pick different ones, so per-morning results can
differ by a fraction of a failure.

The first run downloads about 1.2 GB, of which 926 MB is the station-count
archive for Phase 4. The full pipeline takes about 15 minutes,
most of it the wide-network evaluation. The archive's maintainer refreshes the
file daily; its 2025 rows are history and should not change, but if they were
corrected, Phase 4 numbers could move slightly.

[src/status_snapshot.py](src/status_snapshot.py) is not part of the pipeline.
It saves one live GBFS station_status snapshot, used only to check the
usable-capacity assumption, and each run gives a new one.

## Repository layout

```
data/raw/          downloaded files (not committed)
data/processed/    cleaned tables (not committed; regenerated by the scripts)
src/               pipeline scripts; config.py holds paths and assumptions
outputs/figures/   charts (committed)
outputs/tables/    result tables (committed)
docs/PLAN.md       questions, formulations, evaluation design
```
