# Bike Share Toronto: overnight rebalancing

Every morning, some downtown stations run out of bikes while others have no room to return
one. This project uses public data to find where that happens, whether it holds from year to
year, and what a few bikes moved the night before would change.

[Read the post](https://yoonlee.dev/blog/toronto-bikeshare-rebalancing) ·
[Open the map](https://yoonlee.dev/bikeshare/index.html)

## The answer

**Bay / Wellesley runs out of bikes in the morning, and it is getting worse.** Between 6 and
10am on working days it had no bike 10% of the time in fall 2024, 24% in fall 2025 and 37% in
fall 2026.

<img src="outputs/figures/bay_wellesley_by_month.svg" width="600" alt="Share of 6–10am with no bike at Bay / Wellesley, by month: 10% in fall 2024, 24% in fall 2025, 37% in fall 2026">

**What matters is how many bikes are there at 6am.** Share of 6–10am with no bike:

| Bikes at 6am | Fall 2024 | Fall 2025 | Fall 2026 |
| --- | ---: | ---: | ---: |
| 0–2 | 21% | 48% | 49% |
| 3–9 | 8% | 7% | 29% |
| 10 or more | 4% | 8% | 18% |

The chart and the table are measured from station counts, with no model.

**I recommend changing where the van loads, not how much it moves.** Load on Queens Quay, where
docks fill up, and drop at Bay / Wellesley and the subway station next to it. One bike then helps
twice: it frees a dock where riders can't return one and is there where riders can't find one.

| Overnight work, 4 stops a night | Bikes | Failures avoided a morning | Per bike |
| --- | ---: | ---: | ---: |
| What the operator did | 29 | 15–17 | 0.5–0.6 |
| Two trips, van of 10 bikes | 16 | 20–23 | 1.2–1.4 |
| **Two trips, van of 20 bikes** | **about 30** | **28–34** | **1.0–1.1** |
| Two trips, van of 30 bikes | about 34 | 29–36 | 0.9–1.0 |

A failure is a rider who finds no bike or no free dock. I simulated 43 working mornings in fall
2025, planning only with what is known at 9pm. **These gains rest on riders I estimate are missing
from the trip data. On recorded trips alone, the plan does not beat the operator.**

## Is it worth it?

It needs no extra stops or bikes, so it only has to beat the present routine. Bike Share Toronto
earned about $2.19 a trip in 2025, so 13–17 fewer failures are worth at most $29–38 a morning. A
van bigger than 20 bikes adds only about 1, and a third trip about 9. I would try it on nights
picked at random first.

## How sure is this?

| Claim | Evidence |
| --- | --- |
| Bay / Wellesley runs out more each fall | Measured. 95% ranges: 7–14%, 17–32%, 29–46% |
| Starting with more bikes means less time empty | Measured in three separate falls. The mornings were not chosen at random |
| The same 4 stops avoid 13–17 more failures | Simulated, and **only if missing riders are counted** (95% range 8–23). On recorded trips alone the plan has 41 failures and the operator 38 ([details](docs/RESULTS.md#same-stops-better-places)) |
| One more trip of 10 bikes on top avoids 8–10 | Simulated, with missing riders. It changes nothing on recorded trips |

- **Nobody records a rider who gives up.** I estimate them from each station's usual demand, then
  check the estimate: on mornings with more bikes, recorded rides rise by about as much as the
  estimate of missed riders falls.
- **I studied the 37 busiest stations I could model, and that hides some of the emptiest ones.** In
  fall 2025, 49 of 262 downtown stations were empty more of the time than Bay / Wellesley. The
  shortage covers the north side of downtown.
- **The simulation tracks real counts.** Started from the real 6am count, it stays within one bike
  89.5% of the time. Guessing that the count never changes gets 41%.
- **Costs and reasons are missing.** Van costs and sizes are not public, and the operator may have
  a reason to load elsewhere or keep bikes on the waterfront.

## How it works

1. **Data.** 7.8 million trips from 2025, and station counts from April 2024 to now.
2. **Failure curve.** For each station and each number of bikes at 6am, replay past mornings and
   count the riders who would find no bike or no free dock.
3. **Plan.** Pick the best place to load and the best place to drop, then the next best. An integer
   program confirms this reaches 99% of the best possible gain. Others set every station's stock
   and route the vans.
4. **Check.** Replay 43 mornings the curves have never seen, beside what the operator really did.

Python, pandas, DuckDB, and PuLP with HiGHS (checked against Gurobi).

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run_all.sh                      # everything: about 1.6 GB of downloads
.venv/bin/python -m pytest tests  # the core logic, in seconds
```

## More detail

| | |
| --- | --- |
| [docs/RESULTS.md](docs/RESULTS.md) | Every phase, including results that later phases corrected |
| [docs/METHODS.md](docs/METHODS.md) | Data, cleaning, assumptions, limits, how to reproduce |
| [docs/PLAN.md](docs/PLAN.md) | The models in mathematical notation |
| [docs/CURRENT_PRACTICE.md](docs/CURRENT_PRACTICE.md) | How the operator rebalances today, from public sources and the data |
| [src/](src) · [tests/](tests) · [outputs/tables/](outputs/tables) | Code, tests and every result table |

Not affiliated with Bike Share Toronto. Station counts come from a
[community archive](https://github.com/MaxHalford/bike-sharing-history) of the public feed.
