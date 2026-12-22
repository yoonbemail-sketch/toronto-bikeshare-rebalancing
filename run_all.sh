#!/usr/bin/env bash
# Run the full pipeline end to end.
# Solver: HiGHS by default; SOLVER=gurobi ./run_all.sh to use Gurobi instead.
set -euo pipefail
cd "$(dirname "$0")/src"
PY=../.venv/bin/python

$PY download.py   # Phase 1: raw trips, GBFS stations, neighbourhood boundaries
$PY clean.py      # Phase 1: clean, join, choose study stations, log data issues
$PY eda.py        # Phase 2: charts and per-station morning profile
$PY rebalance.py downtown  # Phase 3a: overnight plans (MIP) vs baselines on held-out mornings
$PY sensitivity.py         # Phase 3a: same evaluation with 1-2 unusable docks per station
$PY routing.py    # Phase 3b: van route for one cluster of the example plan
$PY multivan.py downtown   # Phase 3c: whole downtown plan in balanced van tours
$PY rebalance.py wide      # Phase 3d: same model on the 145 busiest stations
$PY multivan.py wide       # Phase 3d: whole wide plan in van tours
$PY snapshots.py  # Phase 4: observed station counts for 2025 (926 MB archive, downloaded once)
$PY observed.py   # Phase 4: validate the replay; compare plans with what the operator did
$PY censored.py   # Phase 4b: time at the cap; fill in missing riders and rerun Phase 4
$PY focus.py      # Phase 6: stations wrong almost every morning; 10-20 extra bikes a night
$PY natural.py    # Phase 6b: do more bikes at 6am mean more recorded pickups?
$PY moves.py      # Phase 5: operator moves from bike IDs; station ledger; checks vs snapshots
$PY moves_web.py  # Phase 5: data for the interactive map (outputs/web/rebalancing_map.html)
$PY solver_check.py  # HiGHS vs Gurobi on a sample (skipped if Gurobi is absent)
