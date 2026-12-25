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

**I recommend putting about 8 more bikes there the night before, taken from Queens Quay.** In
fall 2025, two stations there started the same mornings nearly full. I simulated 10 more bikes a
night, about 8 of them to Bay / Wellesley, on 43 working days, using only what is known at 9pm.
That avoids an estimated 10–12 failed pickups and returns each morning, about 6%.

## Is it worth it?

Not as a separate van run. Bike Share Toronto earned about $2.19 a trip in 2025, so 10–12
failures are worth $22–26 a morning at the very most. The operator brought bikes there overnight
on 16 of the 43 nights, so the case is to make that drop bigger and regular. Only bringing the
morning drop forward, with no extra bikes, avoids about 4.

## How sure is this?

| Claim | Evidence |
| --- | --- |
| Bay / Wellesley runs out more each fall | Measured. 95% ranges: 7–14%, 17–32%, 29–46% |
| Starting with more bikes means less time empty | Measured in three separate falls. The mornings were not chosen at random |
| 10 more bikes avoid 10–12 failures | Simulated, and it depends on an estimate of riders who left without a bike |
| A full plan for all 37 stations beats the operator | **Only if missing riders are counted.** Then it has 10% fewer failures with the same number of bikes, but makes about 13 stops instead of 4. On recorded trips alone it does not beat the operator ([details](docs/RESULTS.md#a-plan-without-hindsight)) |

- **Nobody records a rider who gives up.** I estimate them from each station's usual demand, then
  check the estimate: on mornings with more bikes, recorded rides rise by about as much as the
  estimate of missed riders falls.
- **I studied the 37 busiest stations I could model, and that hides some of the emptiest ones.** In
  fall 2025, 49 of 262 downtown stations were empty more of the time than Bay / Wellesley. The
  shortage covers the north side of downtown.
- **The simulation tracks real counts.** Started from the real 6am count, it stays within one bike
  89.5% of the time. Guessing that the count never changes gets 41%.
- **Costs and reasons are missing.** Van costs are not public, and the operator may have a reason
  to keep bikes on the waterfront.

## How it works

1. **Data.** 7.8 million trips from 2025, and station counts from April 2024 to now.
2. **Failure curve.** For each station and each number of bikes at 6am, replay past mornings and
   count the riders who would find no bike or no free dock.
3. **Plan.** An integer program picks how many bikes each station should start with, within a limit
   on bikes moved. A second one routes the vans.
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
