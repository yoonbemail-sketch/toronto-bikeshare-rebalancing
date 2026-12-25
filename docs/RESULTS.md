# Results, phase by phase

The [README](../README.md) has the short version. This page keeps every phase in the
order it was done, including the results that later phases corrected. Data, assumptions
and limits are in [METHODS.md](METHODS.md).

**Phases 3 to 4b flatter the plan.** They give it two advantages the operator did not have.
It starts from a 6am count that already includes that night's real trips, and it is
replayed as if no van worked after 6am. [Phase 8](#a-plan-without-hindsight) removes both.
With missing riders added, the plan's lead at the same number of bikes falls from 16% to 10%.
On recorded trips alone, the plan no longer beats the operator.

## Summary

The test set is 43 held-out working-day mornings in Sep–Oct 2025, at the 37 downtown
stations that overnight repositioning can help. Each night starts from the station counts
actually observed in 2025 ([Phase 4](#checked-against-observed-station-counts)), and the plan
knows only what is known at 9pm ([Phase 8](#a-plan-without-hindsight)). Failures are failed
pickups plus failed returns per morning, 6–10am. The trip data leaves out riders who found a
station empty or full, so the last column adds them back
([Phase 4b](#missing-demand-how-much-and-do-the-results-hold)). It is a range, because what
those riders did next is not recorded:

| Overnight policy (9pm–6am) | Bikes moved | Stops | Recorded trips only, no morning moves | Missing riders added, operator's morning moves replayed |
|---|---|---|---|---|
| No overnight moves | 0 | 0 | 60.3 | 181–202 |
| **What the operator actually did** | about 31 | about 4 | **37.9** | **169–188** |
| **Plan (MIP), at most the operator's bikes** | about 27 | about 13 | 42.5 (+12%, worse) | **152–169 (−10%)** |
| Plan (MIP), at most the operator's bikes and stops | about 23 | about 4 | 42.9 (+13%, worse) | 157–175 (−7%) |
| Plan (MIP), up to 50 bikes | about 43 | about 18 | 37.0 (−2%, level) | 140–154 (−17% to −18%) |
| **Two whole van trips, 20 bikes each** ([Phase 9](#same-stops-better-places)) | about 30 | about 4 | 41.1 (+8%, within noise) | **156–171 (−8% to −9%)** |

Filling every station to 50% is worse than doing nothing on recorded trips (73.8 with 50 bikes
moved) and no better with missing riders added (Phase 4b).

- **The case for the plan rests on the missing riders.** Recorded trips lean toward the
  operator, because they are the rides that worked under what it did. With missing riders added,
  the plan does better, but it also makes three times as many stops.
- **The same number of stops goes further when the van loads where docks are full.** Two trips a
  night, mostly from Queens Quay to Bay / Wellesley and the station next to it, avoid an estimated
  28–34 failures a morning. The operator's moves avoid 15–17 with the same stops and bikes. A van
  bigger than 20 bikes adds about 1 ([Phase 9](#same-stops-better-places)).
- **Bay St / Wellesley St W runs short, and it is getting worse.** Between 6 and
  10am it had no bike 10% of the time in fall 2024, 24% in fall 2025 and 37% in
  fall 2026. In all three falls, mornings that started with 10 or more bikes ran
  empty far less than mornings that started with 0 to 2. This is measured, with no
  model ([Phase 7](#other-years-and-other-stations)).
- **Among the 37 busiest stations, a few were wrong almost every morning in fall
  2025.** Stations on Queens Quay held far too many bikes at 6am and Bay St /
  Wellesley St W far too few (a median of 5). The operator added about 21 bikes
  there between 6 and 10am, and it still had no bike 24% of that time. Moving 10
  more bikes overnight, picked with what is known at 9pm, is estimated to avoid 10–12
  failures a morning (−6%), with the operator's morning moves replayed and missing riders
  added back. Recorded
  trips alone cannot confirm this ([Phase 6](#which-stations-to-fix-first)).
- **Half of all station-mornings run out of bikes or docks.** Measured
  straight from the 2025 station snapshots, with no model: the 37 stations had
  no rentable bike or no free dock 12.3% of the 6–10am time, and 51.6% of
  station-mornings hit one or the other at least once. Bikes run out from 6am
  at stations that ended the night low; docks run out after 8:30 as the
  office core fills.
- **The trip data misses about 190 riders a morning, and adding them back
  favours the plan.** About 112 pickups and 80 returns per
  test morning are missing, 10% on top of the recorded ones. With them added
  back, the plan beats the operator on 39 of 43 mornings with the same number of
  bikes, and each station's best starting level hardly changes (correlation
  0.94–0.95 with recorded trips). Replayed failure counts on recorded trips are about
  five times too low, so compare policies, not absolute counts.
- **The replay matches real station counts.** Started from the observed 6am
  count, the replayed count is within one bike of the later snapshots 89.5% of
  the time: 98.9% in the first hour, falling to 78.0% in the fourth as
  unrecorded changes such as daytime van moves build up. Guessing that the count
  never changes after 6am is right 41% of the time, and 18% in the fourth hour.
- **On recorded trips alone, the plan does not beat the operator.** With at most the
  operator's number of bikes it has 4.6 more failures a morning (95% range 1.4 to 7.6). With
  up to 50 bikes it is level (0.9 fewer, range from 4.6 fewer to 2.7 more). Phase 4's earlier
  figures, a tie at the operator's number of bikes and 22% fewer failures with 50, came from
  hindsight.
- **How many bikes to move is still open.** Recorded trips show little gain beyond about 50
  bikes. With missing riders added, failures keep falling up to 100, the largest budget tested
  (Phase 4b, with hindsight). The 50-bike ceiling partly comes from demand the trip data hides.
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
- **"The same number of bikes" is not the same work.** The operator changed about 4 of
  the 37 stations a night, about 9 bikes at each. The 75-bike example plan stops at 23
  stations, five of them for a single bike
  ([checks_summary.csv](../outputs/tables/checks_summary.csv)). A van crew would feel
  that difference, and Phases 3 to 4b do not charge for it.
- Failure counts are replayed estimates. On recorded trips they are far too
  low; with missing riders added back they depend on how those riders are
  modelled. Compare policies, not absolute counts; see
  [Limitations](METHODS.md#limitations).

## Key findings from the data

All figures are for 2025. "Working days" means Monday–Friday excluding the five
statutory holidays in May–Oct; the data confirms holidays behave like weekends
(2.8% of holiday trips start 7–9am, vs 3.7% on weekends and 11.8% on working days).
Script: [src/eda.py](../src/eda.py). Per-station numbers:
[outputs/tables/station_morning_profile.csv](../outputs/tables/station_morning_profile.csv).

**1. Demand is seasonal: May–October carries 76.5% of the year's 7.79M trips.**
July peaks at 1.19M. That is why the study uses May–Oct.

![Trips by month](../outputs/figures/trips_by_month.png)

**2. Working days and weekends have similar volume but a different shape.**
Both average about 32,000 trips a day. Working days have sharp commuter peaks
at 8am and 5pm; weekends have one broad afternoon hump. Members (annual pass
holders) make 83% of 6–10am working-day trips, compared with 73% of all trips.
Commuters repeat the same journeys, so the morning pattern recurs day after day.
That makes a fixed overnight plan reasonable, and it confirms 6–10am as the
window to protect.

![Trips by hour and rider type](../outputs/figures/trips_by_hour_user.png)

**3. The study stations are the busiest in the system, which is also a blind spot.** 16 of the 20 busiest
stations are study stations. The other four are seasonal Toronto Island
stations, a station removed after 2025, and one station just west of the
downtown boundary. "Busiest" is counted in recorded trips, so a station that is often
empty records few trips and can't be chosen. [Phase 7](#other-years-and-other-stations)
measures what that leaves out.

![Busiest stations](../outputs/figures/top_stations.png)

**4. In the morning, the downtown edges empty and the core fills, and this
reverses in the evening.** On an average working morning, 10 study stations
lose bikes and 24 gain them. The biggest losers are residential edges: Fort
York/CityPlace (−32 bikes), Bathurst/Front (−26), Regent Park (−17) and
Bay/Wellesley (−16). The biggest gainers are offices and transit: Bay/Albert (+32),
York/Queens Quay (+25) and Union Station (+18). Morning and evening net flows
are strongly negatively correlated (−0.76, excluding the two extreme stations
below).

![Net flow heatmap](../outputs/figures/net_flow_heatmap.png)
![Morning vs evening](../outputs/figures/am_vs_pm_net_flow.png)

**5. The imbalance is consistent enough to plan for, and overnight
repositioning can absorb it at 37 of the 40 stations.** For the strongly
imbalanced stations, the direction of the morning flow is the same on almost
every day (the 10th–90th percentile range stays on one side of zero). For 37
stations, the morning swing fits within dock capacity on more than 90% of
mornings. So a suitable 6am starting level can prevent failures. Taken
together, 98.8% of station-mornings at those 37 fit. Over a full 24 hours only
79.3% do: the rest needed bikes moved during the day, which this project does
not model ([swing_vs_capacity.csv](../outputs/tables/swing_vs_capacity.csv)). For example,
Fort York needs about 34 of its 47 docks filled on a typical morning.

**6. Three stations cannot be fixed overnight: King St W / Bay St, Temperance St
and Front St W / Bay St.** They gain 255, 175 and 56 bikes per morning, against
39, 55 and 19 docks. The recorded trips there could only have ended at those
stations if bikes were being cleared throughout the morning, which looks like
the operator's valet service or daytime vans. The station feed does not mark them
as valet stations, but it is a winter snapshot. These are daytime or valet
stations, not overnight ones. Phase 4 confirms it from observed station counts:
staff clear about 470 bikes a day from them between 6 and 11am.

![Stability and feasibility](../outputs/figures/morning_stability_feasibility.png)

**What this means for the optimization**

- Model the 37 stations that overnight repositioning can help. Report the three
  valet-type stations separately instead of letting them dominate the objective.
- Starting levels must be uneven: near-full at the residential edges and
  near-empty in the core. A uniform rule such as "fill everything to 50%" should
  do poorly. Phase 3 tests this directly.

## Optimization results

Scripts: [src/morning.py](../src/morning.py) (replay and failure curves),
[src/rebalance.py](../src/rebalance.py) (overnight plan and evaluation),
[src/routing.py](../src/routing.py) (van route). The formulations are written out
in [docs/PLAN.md](PLAN.md). Both models are solved with HiGHS; Gurobi reaches
the same optimal objective (see [How to run](METHODS.md#how-to-run)).

### Overnight repositioning

**Model.** For each station and each possible 6am level *y*, replaying the
May–Aug training mornings gives the expected failures *g(y)*. The model picks
one level per station to minimise total expected failures. Bikes can only be
moved between stations, and at most a budget *B* of bikes can be moved per
night. The model has 1,225 variables and 76 constraints and solves in under a
second per night with HiGHS. It is also small enough for Gurobi's free licence.

**Does this need an integer program?** Not in this simplest form. A station's failure
curve is convex: each extra bike helps no more than the one before. Raviv and Kolka
[proved it in 2013](https://www.eng.tau.ac.il/~tzur/Bike%20Sharing%202013.pdf), and
[tests/test_replay.py](../tests/test_replay.py) checks it on random mornings. So moving
the best single bike, again and again, gives the same plan, and
[tests/test_plan.py](../tests/test_plan.py) confirms that on 37 stations. The integer
program is needed once a stop has a cost, because the first bike at a station then costs
more than the second. `solve_plan` can charge for each stop or limit the number of stops,
and [Phase 8](#a-plan-without-hindsight) uses both.

**Evaluation.** For each Sep–Oct test night:
1. Estimate the no-rebalancing 6am inventory.
2. Compute a plan with each policy.
3. Replay that real morning from the planned levels and count failures.

The failure curves never use the test mornings. The starting count does: step 1 replays
that night's real trips, which a planner could not know at 9pm.
[Phase 8](#a-plan-without-hindsight) replaces it with a forecast, from the observed counts.

> These Phase 3 results start from a *simulated* 6am state, because the open
> data has no station counts. [Phase 4](#checked-against-observed-station-counts)
> replaces it with the counts observed in 2025. The ranking of the policies
> holds, but the baseline and the size of the improvement change.

![Budget curve](../outputs/figures/budget_curve.png)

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

Full results: [rebalancing_results.csv](../outputs/tables/rebalancing_results.csv),
per night: [rebalancing_by_night.csv](../outputs/tables/rebalancing_by_night.csv).

**What a plan looks like.** On Friday 26 Sep 2025 (the median test night), the
plan fills the residential edges (Bathurst/Front 10 → 31 bikes, Bay/Wellesley
2 → 21) and empties the core (Bay/Albert 33 → 16). Failures that morning: 75
with no rebalancing, 65 with the 50% rule, 17 with the plan.

![Example plan](../outputs/figures/plan_example.png)

### Sensitivity to usable capacity

Disabled bikes and docks leave fewer usable docks than GBFS lists (see
[Assumptions](METHODS.md#assumptions)). The downtown evaluation was rerun with every
station's capacity cut by 1 or 2 docks, in the failure curves, the baseline,
both plans and the test replay. Script: [src/sensitivity.py](../src/sensitivity.py).

| Unusable docks per station | Bikes moved per night | 0 | 25 | 50 | 75 | 100 |
|---|---|---|---|---|---|---|
| 0 (as reported) | Optimised | 73.7 | 46.3 | 32.9 | 27.7 | 27.2 |
| | 50% rule | 73.7 | 74.9 | 79.3 | 82.1 | 84.0 |
| 1 | Optimised | 75.8 | 49.2 | 35.9 | 31.0 | 30.7 |
| | 50% rule | 75.8 | 80.0 | 84.2 | 89.3 | 91.8 |
| 2 | Optimised | 79.5 | 53.0 | 40.2 | 35.3 | 35.4 |
| | 50% rule | 79.5 | 86.4 | 92.9 | 98.1 | 101.6 |

Failed pickups + returns per morning, 43 held-out mornings. Each failure type
separately: [capacity_sensitivity.csv](../outputs/tables/capacity_sensitivity.csv).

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

![Route map](../outputs/figures/route_map.png)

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
[route_stops_Q20.csv](../outputs/tables/route_stops_Q20.csv).

### Wider network: the 145 busiest stations

**Set-up.** The same model and evaluation, applied to the 150 busiest stations
system-wide (51% of May–Oct working-day trip ends). The same rule removes 5
valet-type stations, leaving 145: 117 downtown and 28 just outside it, mainly
in Liberty Village, West Queen West and Little Italy. The model has 4,062 variables,
about twice the free Gurobi licence's limit, and HiGHS solves each night in
under a second. Run with `python src/rebalance.py wide`.

![Budget curve, wide](../outputs/figures/budget_curve_wide.png)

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

Results: [rebalancing_results_wide.csv](../outputs/tables/rebalancing_results_wide.csv).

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
[src/multivan.py](../src/multivan.py).

![Multi-van downtown](../outputs/figures/multivan_map.png)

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

![Multi-van wide](../outputs/figures/multivan_map_wide.png)

Stop lists: [multivan_tours.csv](../outputs/tables/multivan_tours.csv),
[multivan_tours_wide.csv](../outputs/tables/multivan_tours_wide.csv). All
tour counts: [multivan_results.csv](../outputs/tables/multivan_results.csv),
[multivan_results_wide.csv](../outputs/tables/multivan_results_wide.csv).

### Checked against observed station counts

Phase 3 never saw how many bikes a station really held. A community archive of
the live station-status feed has a snapshot of every station about every 16
minutes through the 2025 season (see [Data](METHODS.md#data)). Phase 4 uses it to test
the replay, to start every policy from the real 2025 state, and to score what
the operator actually did. Scripts: [src/snapshots.py](../src/snapshots.py) (data),
[src/observed.py](../src/observed.py) (analysis).

**The archive is usable.** It covers all 43 test mornings and 65 of 84 training
mornings. Its counts move with the trips: between consecutive morning
snapshots, the change in bikes docked equals arrivals minus departures exactly
in 76.7% of 56,205 cases, and within one bike in 96.2%. Shifting the snapshot
times by two minutes either way makes the match worse (65.1% and 53.3%), so the
two clocks agree.

**The replay works.** Each test morning was started from the observed 6am count
and replayed with the recorded trips. The replayed count is within one bike of
the later snapshots 89.5% of the time (mean error 0.7 bikes): 98.9% in the
first hour, then 94.8%, 85.0% and 78.0%. For comparison, assuming the count never
changes after 6am gets within one bike 41% of the time: 76%, 41%, 23% and 18% by hour
([checks.py](../src/checks.py), same 23,589 comparisons). The replay is empty at 78% of the
moments a station was observed empty, and full at 81% of those it was observed
full. Measured directly, the 37 stations had no rentable bike at 8.6% of test-
morning snapshots and no free dock at 6.5%.

![Validation example](../outputs/figures/observed_validation_example.png)

**Phase 3's simulated start was off.** Its 6am counts were a median 4 bikes
from the observed ones, and within 3 bikes on only 44% of station-mornings. On
the example morning above, Bathurst/Front really started with 25 bikes, not 10.

**Policies from observed starting states.** For each test night, the station
counts at 9pm the evening before are observed and rolled forward to 6am with
that night's trips and no vans. That is the "no overnight moves" state, and the
plans start from it too. The operator's real result is the observed 6am state.
Every policy is then replayed over the same real morning, with each station's
usable capacity (rentable bikes plus free docks) observed at 6am.

Two things here favour the plans. The rolled-forward count includes the night's real
trips and the morning's real docks, which nobody knows at 9pm. Those trips are far from
routine: a night's changes differ from each station's own average by about 149 bikes in
total, against 31 bikes moved. And no vans run after 6am in the replay, while Phase 6
shows that the operator's morning moves cut its failures from 192–216 to 169–188.

| Overnight policy | Bikes moved per night | Failed pickups | Failed returns | Total per morning | Mornings better than the operator |
|---|---|---|---|---|---|
| No overnight moves | 0 | 39.8 | 20.5 | 60.3 | 1 of 43 |
| What the operator actually did | 31 | 22.1 | 15.9 | 37.9 | |
| Optimised, same number of bikes as the operator | 31 | 21.8 | 15.5 | 37.3 | 21 |
| Optimised | 25 | 23.7 | 15.4 | 39.1 | 19 |
| Optimised | 50 | 15.3 | 14.4 | 29.7 | 33 |
| Optimised | 75 | 13.2 | 15.7 | 28.9 | 33 |
| Optimised | 100 | 13.7 | 18.4 | 32.2 | 28 |
| Fill to 50% rule | 50 | 48.6 | 25.3 | 73.8 | 2 |

- **The operator's overnight work pays off:** from 60.3 to 37.9 failures per
  morning.
- **With the same number of bikes, the plan only ties it,** even with hindsight. Without it,
  the plan is 12% worse ([Phase 8](#a-plan-without-hindsight)). The plan gains by moving more:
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
  overnight. The plan only moves bikes between the 37 stations, which
  slightly favours the operator in the same-number comparison. "Bikes moved" for
  the operator is the larger of drops and pickups of 3 or more bikes at a
  station.
- **Like for like, but still replayed.** Every policy is replayed without vans
  during the morning, though the operator does move bikes then (below), so the
  operator's real morning was probably better than 37.9. Every policy gets the
  same treatment, but it helps the plans more, because the operator relied on
  those morning moves.

Results: [observed_results.csv](../outputs/tables/observed_results.csv), per night:
[observed_by_night.csv](../outputs/tables/observed_by_night.csv), per station and
night: [observed_station_states.csv](../outputs/tables/observed_station_states.csv),
checks: [observed_validation.csv](../outputs/tables/observed_validation.csv),
[observed_coverage.csv](../outputs/tables/observed_coverage.csv).

**How the operator rebalances.** A change in a station's count that trips don't
explain, of 3 bikes or more between snapshots, is counted as an operator move:

![Operator moves](../outputs/figures/observed_operator_moves.png)

- At the 37 modelled stations, bikes are added and removed around the clock,
  about 144 added and 156 removed per working day, including about 6 each way
  per hour during the morning peak.
- At the three valet-type stations from Phase 2, about 495 bikes a day leave
  without a trip, 470 of them between 6 and 11am, and about 238 come back,
  mostly between 3 and 8pm. This confirms finding 6: staff clear those
  stations during the morning; overnight vans could not.

Hourly figures: [observed_operator_moves.csv](../outputs/tables/observed_operator_moves.csv).
Evening hours are scaled up for the archive's sparser snapshots.

### Missing demand: how much, and do the results hold?

The trip data records only riders who found a bike or a free dock. While a
station is empty its pickups go unrecorded, and while it is full its returns
do. The trips were recorded under the operator's real 2025 station counts, so
replaying them can never charge that operation for the riders it turned away,
or credit a plan for serving them. The Phase 4 comparison therefore leans
toward what the operator did. Phase 4b measures how often this happened and
reruns the comparison with the missing riders added back. Script:
[src/censored.py](../src/censored.py).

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

![Time at the cap](../outputs/figures/censored_time_at_cap.png)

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

What a turned-away rider did next is not recorded, so there are two versions. They
cover what those riders did, not how many there were: both use the same demand rate,
so the true number could lie outside the range.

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
| Optimised, same number of bikes as the operator | 31 | 37.9 | 182.3 (−16%) | 161.2 (−16%) | 43 / 43 |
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
- **Recorded trips understated the plan.** With the operator's number of bikes the
  plan only tied it on recorded trips; with the missing riders it wins on every
  test morning, by about 16%. [Phase 8](#a-plan-without-hindsight) takes out the hindsight and
  adds the operator's morning moves: the lead falls to 10%, on 39 of 43 mornings.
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

Results: [censored_results.csv](../outputs/tables/censored_results.csv), per
station (time at the cap, missing riders, best 6am level):
[censored_stations.csv](../outputs/tables/censored_stations.csv), fill-in counts:
[censored_fill.csv](../outputs/tables/censored_fill.csv), by time of morning:
[censored_cap_by_slot.csv](../outputs/tables/censored_cap_by_slot.csv), summary:
[censored_summary.csv](../outputs/tables/censored_summary.csv).

### Where moved bikes go (bike IDs)

Snapshots show how many bikes a station gains or loses without a trip, but not
where they went. Every trip also records which bike was ridden. If a bike's
trip ends at one station and its next trip starts at another, someone moved it
in between. Script: [src/moves.py](../src/moves.py).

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

![Overnight flows](../outputs/figures/moves_overnight_flows.png)

**Interactive map.** [Toronto rebalancing map](https://yoonlee.dev/bikeshare/index.html)
(source: [outputs/web/rebalancing_map.html](../outputs/web/rebalancing_map.html), data from
[src/moves_web.py](../src/moves_web.py)) shades every neighbourhood by net bikes moved,
overnight or during the day, for likely rebalancing or all moves. Clicking an area
draws where its bikes come from and go. An hour-of-day chart shows a spike of
about 230 bikes taken away at 9am, 84% of them at four Bay St stations led by
King St W / Bay St: morning clearing at the busiest office stations.

Results: [moves_summary.csv](../outputs/tables/moves_summary.csv), by kind:
[moves_by_kind.csv](../outputs/tables/moves_by_kind.csv), neighbourhood flows:
[moves_overnight_od.csv](../outputs/tables/moves_overnight_od.csv), net by area:
[moves_balance.csv](../outputs/tables/moves_balance.csv), into and out of the 37:
[moves_downtown37.csv](../outputs/tables/moves_downtown37.csv), checks:
[moves_check_phase4.csv](../outputs/tables/moves_check_phase4.csv),
[moves_inventory_check.csv](../outputs/tables/moves_inventory_check.csv).

### Which stations to fix first

The plans above say how many bikes to move. This step asks where, among the 37 modelled
stations, the operator's real 6am counts are furthest off, and what a small addition
would fix. "First" means first among those 37: they are the busiest by recorded trips,
and [Phase 7](#other-years-and-other-stations) finds emptier stations outside them. Script:
[src/focus.py](../src/focus.py).

**Method.** A station's best range is every 6am level whose expected failures,
from the May–Aug mornings, are within 0.25 of the lowest. It assumes nobody moves bikes
after 6am; adding the operator's morning moves changes it little (below). A station is picked if
it was outside that range in the same direction on at least 60% of May–Aug
mornings, by 4 bikes or more on average. That gives four stations with too many
bikes and three with too few. On each Sep–Oct test morning, bikes are then moved
one at a time from the first group to the second, starting from the count the
operator really left at 6am.

| Station | Role | Median bikes at 6am, Sep–Oct | Best range if nobody moves bikes after 6am | Mornings outside it (too many / too few) | Net change with 10 extra bikes |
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

| Overnight change, on top of the operator | Bikes really moved | Filled in, nothing removed | Filled in, moved from nearby | Mornings better |
|---|---|---|---|---|
| None | 0 | 188.4 | 168.7 | |
| **10 more bikes, picked at 9pm** | 9.4 | **176.4 (−6%)** | **158.6 (−6%)** | **43 / 43** |
| 20 more bikes, picked at 9pm | 17.4 | 170.5 (−9%) | 155.0 (−8%) | 43 / 43 |
| 10 more bikes, the same order every night | 9.0 | 177.6 (−6%) | 159.9 (−5%) | 43 / 43 |
| 10 more bikes, picked from the real 6am count | 10 | 174.9 (−7%) | 156.9 (−7%) | 43 / 42 |
| The same, without the Ferry Terminal | 10 | 174.9 (−7%) | 157.0 (−7%) | 43 / 42 |
| **No extra bikes: part of the morning delivery to Bay St / Wellesley St W comes before 6am** | 8.2 | 184.4 (−2%) | 164.8 (−2%) | 29 / 29 |

- **Ten more bikes avoid 10–12 failures a morning** (95% ranges 8.7–11.5 and 10.5–13.4). They
  are picked at 9pm from the count then plus each station's average overnight change, so
  nothing in them needs hindsight. Picking from the real 6am count, which nobody has the night
  before, gives 12–14.
- **A drop that is only earlier is not enough.** Bringing about 8 of the operator's own
  morning bikes forward avoids about 4 failures. The gain needs more bikes, not only an
  earlier van.
- **The rule can be simple.** The same moves every night, fixed in advance from May–August, keep
  most of the gain.
- **The Ferry Terminal is not needed.** Leaving it out changes the result by 0.1.
- **Recorded trips show almost no gain** (0.8 failures, 95% range 0.4–1.3), and could not: they are the
  trips that succeeded under exactly those moves. So the gain rests on the estimate of missing
  riders.

**The best starting level hardly depends on the morning moves.** The operator adds about 21
bikes to Bay St / Wellesley St W during the rush, but counting them barely lowers how many it
needs at 6am. Best range on the Sep–Oct mornings, over both versions of missing riders:

| Station | Usual bikes at 6am | Without morning moves | With the operator's morning moves |
|---|---|---|---|
| Queens Quay E / Lower Jarvis St | 20 | 0–3 | 1–4 |
| Queens Quay / Yonge St | 40 | 1–18 | 1–18 |
| York St / Queens Quay W | 26 | 2–13 | 2–14 |
| Bay St / Wellesley St W | 5 | 29–31 | 26–31 |

The morning bikes lower the cost of a bad start more than they move the best one: at its usual
5 bikes the station has 10–13 failures a morning with them and 18–24 without, against about 1
from its best level. Eight more bikes fix part of that, not all of it.

**Without morning moves,** as in Phase 4:

| Extra bikes moved, on top of the operator | Recorded trips | Filled in, nothing removed | Filled in, moved from nearby | Mornings better (recorded / filled in) |
|---|---|---|---|---|
| 0 | 37.9 | 216.3 | 192.1 | |
| 10 | 30.0 (−21%) | 199.7 (−8%) | 176.5 (−8%) | 35 / 43 |
| 20 | 26.0 (−31%) | 187.5 (−13%) | 166.4 (−13%) | 36 / 43 |

- **It is mostly one fix:** take bikes from Queens Quay and leave them at
  Bay St / Wellesley St W. The two King St W stations needed bikes in May–Aug but
  were mostly in range by Sep–Oct.
- **The season moved.** Applied to Sep–Oct, the same rule picks Bay St / Wellesley St W,
  Spadina Ave / Harbord St, College Park and Wellesley Station as short of bikes, and
  neither King St W station. A plan that learns from recent weeks would follow this;
  Phase 8 tests one.
- **Leave the Ferry Terminal out.** It gives about 1 of the 10 bikes, leaving it out costs
  nothing, and it is the one donor that runs short later: in fall 2025 it had no bike 12% of the time after 7pm. The
  other three had no bike less than 2% of the time in every part of the day
  ([years_time_of_day.csv](../outputs/tables/years_time_of_day.csv)).
- **The operator already knows about Bay St / Wellesley St W:** it tops it up
  during the rush. The test keeps those top-ups and adds bikes the night
  before.
- **What this does not show.** The stations come from May–Aug data only, but the
  60% and 4-bike cut-offs were set after a first look at Sep–Oct, so read the
  result as a strong lead, not a clean test. Van time and cost are not
  modelled, and the operator may have reasons to keep bikes on the waterfront.
- **A small double count, now fixed.** When a delivery fell between the last snapshot before
  6am and the first one after it, the replay could count it twice: in the 6am count and again
  as a morning move. That was 5 deliveries and 24 bikes over 43 mornings, and fixing it moved
  the results by 0.1.

**Is it worth it?** Van and staff costs are not public, but there is an upper limit on the
fares. Bike Share Toronto earned $17.1 million on 7.8 million trips in 2025
([annual report](https://parking.greenp.com/app/uploads/2026/06/TPA_2025_Annual_Report.pdf)),
about $2.19 a trip. If every avoided failure were a lost trip, 10–12 of them are worth $22–26
a morning. Most morning riders are members, who bring in less per trip, so the real figure is
lower. That is unlikely to pay for a separate van run. The operator brought
bikes to Bay St / Wellesley St W overnight on 16 of the 43 nights, so the case is to make that
drop bigger and regular, or to value a station people can rely on.

Results: [focus_stations.csv](../outputs/tables/focus_stations.csv),
[focus_results.csv](../outputs/tables/focus_results.csv), per morning:
[focus_by_morning.csv](../outputs/tables/focus_by_morning.csv), with morning moves:
[focus_daytime.csv](../outputs/tables/focus_daytime.csv),
[focus_variants.csv](../outputs/tables/focus_variants.csv),
[focus_ranges.csv](../outputs/tables/focus_ranges.csv),
[focus_morning_moves.csv](../outputs/tables/focus_morning_moves.csv).

### Do more bikes mean more riders?

The missing-rider estimate assumes that people keep coming at the usual rate
while a station is empty. The 2025 data allows a check, because the same station
started some mornings with more bikes than others. Script:
[src/natural.py](../src/natural.py).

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

Results: [natural_stations.csv](../outputs/tables/natural_stations.csv),
[natural_summary.csv](../outputs/tables/natural_summary.csv).

### Other years and other stations

Phases 1 to 6 use 2025 only, and only the busiest stations. This phase checks both choices
with the station counts alone: no model, no estimate of missing riders, no trip data.
"Fall" is September–October, working days, 6–10am. Script:
[src/years.py](../src/years.py).

**The problem at Bay St / Wellesley St W holds in three falls, and it is growing.**

![Bay / Wellesley by month](../outputs/figures/bay_wellesley_by_month.svg)

| Fall, 6–10am | 2024 | 2025 | 2026 |
|---|---|---|---|
| Bay St / Wellesley St W: time with no bike | 10% (7–14%) | 24% (17–32%) | 37% (29–46%) |
| Bay St / Wellesley St W: median bikes at 6am, of 35 docks | 10 | 5 | 2 |
| Queens Quay E / Lower Jarvis St: time with no free dock | 16% | 53% | 29% |
| Queens Quay E / Lower Jarvis St: median bikes at 6am | 14 of 23 docks | 20 of 22 | 44 of 49 |
| Queens Quay / Yonge St: time with no free dock | 6% | 27% | 11% |
| York St / Queens Quay W: time with no free dock | 4% | 5% | 5% |
| Mornings covered | 42 | 43 | 38 |

In brackets: 95% ranges from resampling mornings. Queens Quay E / Lower Jarvis St went from
23 to 49 docks in March 2026. It still starts the morning almost full, so more docks alone
did not solve it.

**What matters is how many bikes are there at 6am.** Share of 6–10am with no bike, by the
number of bikes at 6am:

| Bikes at 6am | Fall 2024 | Fall 2025 | Fall 2026 |
|---|---|---|---|
| 0–2 | 21% (13 mornings) | 48% (18) | 49% (20) |
| 3–9 | 8% (8) | 7% (9) | 29% (6) |
| 10 or more | 4% (21) | 8% (16) | 18% (9) |

- **The same pattern in three separate falls.** Mornings that start with 10 or more bikes run
  empty far less than mornings that start with 0–2.
- **Bad starts became more common.** 31% of mornings started with 0–2 bikes in fall 2024, 42%
  in 2025 and 57% in 2026.
- **It is not only the start.** In 2026 even mornings that started with 10 or more bikes were
  empty 18% of the time, so demand there has probably grown as well. The mornings were not
  chosen at random, so this is strong evidence, not proof.

**The hour of the delivery is not the whole story.** In May–June 2025 the operator brought
about 18 bikes to this station overnight and 2 during the rush, and the station was empty 4%
of the time. In September–October it brought 7 overnight and 15 during the rush, and the
station was empty 24% of the time. That looks like a case for delivering earlier. But fall
2024 had the same split as fall 2025 (7 and 16) and the station was empty only 10% of the time.
So the counts don't show that timing alone caused the rise. The simulation agrees: bringing
part of the morning delivery forward, with no extra bikes, avoids about 4 failures a morning,
against 10–12 for 10 extra bikes ([Phase 6](#which-stations-to-fix-first)). The operator delivered
overnight on 23 of 42 nights in fall 2024, 34 of 42 in spring 2025 and 16 of 43 in fall 2025.
(Deliveries are rises of 5 or more bikes between
two snapshots, not adjusted for rides:
[years_deliveries.csv](../outputs/tables/years_deliveries.csv).)

**The study leaves out the emptiest stations.** The 40 study stations are the busiest by
recorded trips. A station that is always empty records few trips, so it can't be on that list.
It is the same blind spot as the missing riders. In fall 2025, 49 of 262 downtown stations had
no bike more of the time than Bay St / Wellesley St W, and 47 of them are outside the 37
modelled stations. Bay St / St. Joseph St, about 160 m away, had no bike 70% of the time.

| Downtown neighbourhood, fall 2025 | Stations | In the study | Time with no bike | Emptier than Bay / Wellesley |
|---|---|---|---|---|
| Bay-Cloverhill | 11 | 1 | 38% | 8 |
| Church-Wellesley | 13 | 2 | 31% | 7 |
| North St. James Town | 10 | 0 | 30% | 8 |
| University | 23 | 3 | 24% | 9 |
| Cabbagetown–South St. James Town | 8 | 0 | 19% | 3 |
| Kensington-Chinatown | 27 | 3 | 15% | 6 |
| Regent Park | 7 | 1 | 14% | 0 |
| Wellington Place | 23 | 10 | 11% | 3 |
| Yonge-Bay Corridor | 45 | 5 | 11% | 4 |
| Harbourfront-CityPlace | 20 | 4 | 8% | 1 |
| Downtown Yonge East | 21 | 2 | 8% | 0 |
| Moss Park | 19 | 1 | 6% | 0 |
| St Lawrence–East Bayfront–The Islands | 35 | 5 | 3% | 0 |

- **The shortage covers an area, not one corner.** It is the north side of downtown, and the
  waterfront is the opposite. Some riders at Bay St / Wellesley St W have probably walked from
  an empty station nearby.
- **Time empty is not riders lost.** Many of these stations are small or quiet. An empty station
  "may reflect either low demand or a service gap, depending on whether users attempted to rent
  bikes", as the operator's owner puts it
  ([network expansion report](https://parking.greenp.com/app/uploads/2026/01/FINAL_BST-Network-Expansion-Report.pdf),
  section 5.4). Phase 4b's estimate of missing riders is one way to tell them apart, and it
  could be run for these stations next.

**Nothing after 10am is scored, so here is the rest of the day.** Taking bikes from the
waterfront overnight looks safe at three of the four donor stations: in fall 2025, York St,
Yonge St and Lower Jarvis St had no bike less than 2% of the time in every part of the day. The
Ferry Terminal did run out in the evening (12% after 7pm). Bay St / Wellesley St W is short all
day, 14–24% of the time in every part of the day.

Results: [years_stations.csv](../outputs/tables/years_stations.csv),
[years_start.csv](../outputs/tables/years_start.csv),
[years_months.csv](../outputs/tables/years_months.csv),
[years_neighbourhoods.csv](../outputs/tables/years_neighbourhoods.csv), every downtown station:
[years_downtown_2025.csv](../outputs/tables/years_downtown_2025.csv).

### A plan without hindsight

Phases 3 to 4b let the plan see that night's real trips and replayed mornings without vans.
This phase takes both away. Script: [src/planner.py](../src/planner.py).

**Method.** A plan "known at 9pm" uses only the bikes and docks at 9pm, each station's average
overnight change over the last 20 working nights, and failure curves from May–August mornings.
Its moves are then applied to the counts that were really there at 6am, and each morning is
replayed with the operator's own 6–10am moves. [Tests](../tests/test_no_hindsight.py) change
everything after 9pm and check that the forecast stays the same.

**The result depends on whether missing riders are counted.** Failures per morning, with the
change against the operator:

| Policy | Stops | Recorded trips, no morning moves | Missing riders added, morning moves replayed | Mornings better (same column) |
|---|---|---|---|---|
| What the operator did | 4 | 37.9 | 169–188 | |
| At most the operator's bikes, with hindsight | 12–13 | 37.9 (level) | 143–159 (−15%) | 43 / 43 |
| **At most the operator's bikes, known at 9pm** | 13 | **42.5 (+12%)** | **152–169 (−10%)** | 39 / 39 |
| At most the operator's bikes and stops, known at 9pm | 4 | 42.9 (+13%) | 157–175 (−7%) | 34 / 33 |
| Up to 50 bikes, with hindsight | 18 | 30.0 (−21%) | 127–140 (−25% to −26%) | 43 / 43 |
| **Up to 50 bikes, known at 9pm** | 18 | **37.0 (−2%)** | **140–154 (−17% to −18%)** | 42 / 42 |

- **Hindsight was worth more than the morning moves.** At the operator's number of bikes, adding
  the morning moves alone leaves the plan's lead at 15%. Taking away the hindsight as well brings
  it to 10%.
- **With missing riders added, the lead is larger than day-to-day noise.** It is 12 to 25 failures
  a morning at the operator's number of bikes, and 24 to 40 with up to 50 (95% ranges over
  mornings, both versions).
- **On recorded trips alone, the plan does not beat the operator.** It has 1.4 to 7.6 more
  failures at the operator's number of bikes, and is level with up to 50. Those trips lean toward
  the operator, because they are the rides that worked under what it did.
- **One comparison to leave alone:** recorded trips with the morning moves replayed. The operator
  has 12.6 failures there and the plan 24.3. Those are the trips that succeeded under exactly
  those moves, so the comparison is stacked for the operator.
- **The plan makes about 13 stops, the operator 4.** Held to the operator's stops, its lead is
  7%. A small cost per stop helps: at half a failure per stop, the 50-bike plan drops from about
  18 stops to 12 and loses at most 0.6 failures. This is where the integer program is needed.
- **The nights are hard to forecast.** The 9pm forecast misses by 134 bikes a night over 37
  stations, 3.6 each. Assuming no change overnight misses by 164.
- **Learning from recent weeks helps a little.** Curves from the last 40 working mornings instead
  of May–August lower the plan's failures by about 2 to 3 a morning. (One small piece of
  hindsight is left in this version, worth 0.4 or less: see the note in
  [src/planner.py](../src/planner.py).)
- **What the ranges leave out.** Both versions use the same estimate of missing riders. If it is
  off, every figure with missing riders moves with it.

Results: [planner_results.csv](../outputs/tables/planner_results.csv), per morning:
[planner_by_morning.csv](../outputs/tables/planner_by_morning.csv), costs per stop:
[planner_stops.csv](../outputs/tables/planner_stops.csv), forecast errors:
[planner_forecast.csv](../outputs/tables/planner_forecast.csv).

### Same stops, better places

More bikes always mean fewer failures, so the useful question is what each stop and each bike
buys. Phase 8's plan spreads its bikes over many stations. This phase plans whole van trips
instead: load at one station, drop at one other. Script: [src/trips.py](../src/trips.py).

**Method.** With only what is known at 9pm, find the station that suffers least from giving up
some bikes and the one that gains most from getting them, for every load up to the van's
capacity. Send the van on the best trip, then repeat. The trips replace all of the operator's
overnight moves, and each morning is replayed with the operator's own 6–10am moves. Two trips are
four stops, the operator's average in these 37 stations.

**Two things are charged to the plan, to make the comparison fair.**

- **Small overnight changes.** Counts also drift by a bike or two, mostly bikes breaking down or
  coming back. The operator's real counts include that drift, so the plan gets the same drift. It
  costs the plan about 2.3 failures. (Phase 8 leaves this out, so its leads are about that much
  too large.)
- **The other end of the operator's moves.** The operator loads most of its bikes outside the 37.
  Without its moves, those bikes would stay where they were, and the stations outside that it
  supplies would miss theirs. Bike IDs trace 69% of the moved bikes. I replayed the stations at
  the other end without them and scaled up for the rest: 0.3 to 1.4 failures.

**Failures avoided per morning**, against no overnight van, on 43 mornings with missing riders
added:

| Overnight van work | Stops | Bikes | Failures avoided | Per bike | Fewer than the operator (95% range) | Mornings better |
|---|---|---|---|---|---|---|
| What the operator did | 4 | 29 | 15–17 | 0.5–0.6 | | |
| Two trips, van of 10 | 4 | 16 | 20–23 | 1.2–1.4 | 5 (0 to 10) | 30–32 |
| **Two trips, van of 20** | **4** | **29–31** | **28–34** | **1.0–1.1** | **13–17 (8 to 23)** | **37–39** |
| Two trips, van of 30 | 4 | 33–36 | 29–36 | 0.9–1.0 | 14–18 (9 to 24) | 37–38 |
| Three trips, van of 20 | 6 | 42–43 | 37–44 | 0.9–1.0 | 22–26 (17 to 32) | 40–41 |

- **The same stops and bikes avoid about twice as many failures.** That is 13–17 fewer than the
  operator, or 8–9%.
- **The difference is mostly where the van loads.** Three loads in four are on Queens Quay, where
  riders can't find a free dock. Loading avoids 10–13 failures by itself, before any bike is
  dropped. The operator brings only about 1% of its overnight bikes from there, and its loading
  inside the 37 avoids 1 to 2. Drops matter less: 18–21 failures for the plan and about 14 for the operator.
- **The drops are places the operator already goes.** The plan drops at Bay / Wellesley on 36 of
  43 nights and at Wellesley Station, 300 m away, on 27 to 30. The operator brought bikes to
  Bay / Wellesley on 16 nights ([Phase 7](#other-years-and-other-stations)).
- **A bigger van helps up to about 20 bikes.** On the same two trips, going from 10 to 20 avoids
  8–12 more failures and going from 20 to 30 about 1 more. A third trip avoids about 9 more, for two more stops. The real van size is not public. The
  operator left 20 to 26 more bikes at one station on 9 nights, so 20 looks possible.
- **The trips are about as long.** A trip is 2.5 km in a straight line. The operator's bikes come
  from 2.2 km away (median). No route, driving time or cost is modelled here.
- **The shortcut costs almost nothing.** Taking the best trip first reaches 99.4% of the expected
  gain an integer program finds possible (92% on the worst night).

**On recorded trips alone, the plan does not win.** Without the operator's morning moves, it has
41.1 failures and the operator 37.9, which is within day-to-day noise (3.2 more, −1.8 to 8.6).
With those moves replayed, the operator is far ahead, 12.6 to 25.8. Recorded trips are the ones
that worked under exactly what the operator did, so they lean its way, the second case most of all.
But it means the gain rests on the riders I estimate are missing.

**One more trip on top of what the operator does** avoids 8–10 more failures with a load of up to
10 bikes, and 11–13 with up to 20. This needs no guess about what would happen without the
operator's moves. On recorded trips it makes no difference (0.0 and −0.5).

Results: [trips_results.csv](../outputs/tables/trips_results.csv), per morning:
[trips_by_morning.csv](../outputs/tables/trips_by_morning.csv), every trip:
[trips_routes.csv](../outputs/tables/trips_routes.csv), stations outside the 37:
[trips_outside.csv](../outputs/tables/trips_outside.csv).

### What an operator could take from this

1. **Load on Queens Quay, drop at Bay St / Wellesley St W and Wellesley Station.** Two trips of up
   to 20 bikes a night use the stops and bikes the operator already uses. They are estimated to
   avoid 13–17 more failures a morning than its present moves. If those moves must stay as they
   are, one more trip of 10 bikes avoids 8–10. Test it on nights picked at random first, because
   recorded trips alone can't confirm the gain.
2. **Set targets station by station, not one fill level for all.** Filling every station to half
   is no better than doing nothing. How many bikes to move in total is the least certain number
   here: up to 50 a night looks better than 31 only once missing riders are added, and it takes
   about 18 stops instead of 4.
3. **Three stations need a daytime answer, and get one.** King/Bay, Temperance
   St and Front/Bay receive several times their dock count every morning, which
   no overnight plan can fix. The 2025 counts show staff clearing about 470
   bikes from them between 6 and 11am.
4. **Plan the route ahead, not stop by stop.** On the example night, always driving to the
   nearest useful station left 36 of 126 pickups and drops undone with a 20-bike van. That rule
   does respect the van's load, but it doesn't look ahead. One night is an example, not an average.
5. **Plan across neighbourhood boundaries.** Downtown and the residential ring
   around it swap bikes every morning. Planning them together helps both.
6. **Build tours that balance pickups and drops,** not just tours that are
   close together. A full night across the 145 busiest stations is about nine
   20-bike van tours and roughly 5–6 hours of driving, plus handling time.

