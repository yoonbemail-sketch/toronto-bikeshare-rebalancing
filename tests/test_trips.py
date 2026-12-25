"""Whole van trips: the rule finds the best trip, and no bike appears, disappears or overfills."""
import numpy as np
import pandas as pd
import pytest

pytest.importorskip("matplotlib")
pytest.importorskip("pulp")
pytest.importorskip("highspy")

import trips as T  # noqa: E402


def problem(seed, stations=6):
    """Random convex failure curves, counts and docks."""
    rng = np.random.default_rng(seed)
    docks = pd.Series(rng.integers(8, 30, stations), index=range(stations))
    start = pd.Series([int(rng.integers(0, d + 1)) for d in docks], index=docks.index)
    g = {i: np.cumsum(np.r_[rng.uniform(0, 5), np.sort(rng.normal(0, 0.5, d))]) for i, d in docks.items()}
    return g, start, docks


def cost(g, y):
    return sum(g[i][y[i]] for i in y.index)


@pytest.mark.parametrize("seed", range(20))
def test_one_trip_is_the_best_possible_trip(seed):
    g, start, docks = problem(seed)
    van = 10
    best = cost(g, start)
    for i in start.index:
        for j in start.index:
            for q in range(1, van + 1):
                if i != j and start[i] >= q and start[j] + q <= docks[j]:
                    y = start.copy()
                    y[i] -= q
                    y[j] += q
                    best = min(best, cost(g, y))
    y, _ = T.best_trips(g, start, docks, van, 1)
    assert cost(g, y) == pytest.approx(best)


@pytest.mark.parametrize("seed", range(20))
def test_trips_keep_every_bike_and_fit_the_van_and_docks(seed):
    g, start, docks = problem(seed)
    y, route = T.best_trips(g, start, docks, 10, 4)
    assert y.sum() == start.sum()
    assert (y >= 0).all() and (y <= docks).all()
    assert all(i != j and 1 <= q <= 10 for i, j, q in route)
    assert cost(g, y) <= cost(g, start)


@pytest.mark.parametrize("seed", range(5))
def test_no_plan_beats_the_best_possible(seed):
    g, start, docks = problem(seed, 4)
    bound = T.best_possible(g, start, docks, 10, 2)
    assert bound <= cost(g, T.best_trips(g, start, docks, 10, 2)[0]) + 1e-6
    # With one trip and one load, the two are the same problem
    assert T.best_possible(g, start, docks, 10, 1) == pytest.approx(cost(g, T.best_trips(g, start, docks, 10, 1)[0]))


def test_a_van_with_nothing_useful_to_do_stays_parked():
    flat = {i: np.zeros(11) for i in range(3)}
    start, docks = pd.Series([5, 5, 5]), pd.Series([10, 10, 10])
    y, route = T.best_trips(flat, start, docks, 20, 2)
    assert route == [] and y.equals(start)


def test_the_plan_pays_for_the_moves_it_replaces_but_an_extra_trip_does_not():
    key = dict(version="v", replay="r", from_loading=0, from_drops=0, bikes=1, stops=2)
    days = pd.date_range("2025-09-01", periods=3)
    levels = {T.NO_VAN: 20, T.OPERATOR: 10, T.INSTEAD: 6, T.ON_TOP: 6}
    df = pd.DataFrame([dict(day=d, plan=p, van=20, trips=1, failures=f, **key) for d in days for p, f in levels.items()])
    # Half of the operator's bikes were traced, and without them the other stations have 1 more failure
    out = pd.DataFrame([dict(day=d, version="v", replay="r", failures=5, without_moves=6, share=0.5) for d in days])
    r = T.summarise(df, out).set_index("plan")
    assert r.fewer_than_operator[T.INSTEAD] == 4 and r.fewer_fair[T.INSTEAD] == 2
    assert r.fewer_than_operator[T.ON_TOP] == 4 and r.fewer_fair[T.ON_TOP] == 4
