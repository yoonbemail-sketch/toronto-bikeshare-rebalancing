"""The overnight plan: the solver, the greedy version and brute force must agree."""
import itertools

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("matplotlib")
pytest.importorskip("pulp")
pytest.importorskip("highspy")

import config  # noqa: E402
import focus as F  # noqa: E402
import morning as M  # noqa: E402
import rebalance as R  # noqa: E402


def instance(rng, n, cap_max):
    """n stations with random docks, starting counts and riders."""
    cap = rng.integers(2, cap_max + 1, n)
    st = pd.DataFrame({"capacity": cap}, index=range(100, 100 + n))
    g = {}
    for i, c in st.capacity.items():
        p = rng.uniform(0.2, 0.8)
        mornings = [rng.choice([-1, 1], size=rng.integers(5, 40), p=[p, 1 - p]) for _ in range(6)]
        g[i] = np.mean([np.add(*M.replay(m, int(c), np.arange(c + 1))[:2]) for m in mornings], axis=0)
    b = pd.Series([int(rng.integers(0, c + 1)) for c in cap], index=st.index)
    return st, g, b


def cost(g, b, y, stop_cost=0.0):
    return (sum(g[i][y[i]] for i in b.index) + config.MOVE_COST * (b - y).clip(lower=0).sum()
            + stop_cost * (b != y).sum())


def brute_force(st, g, b, budget, stop_cost=0.0, max_stops=None):
    best = np.inf
    for levels in itertools.product(*[range(c + 1) for c in st.capacity]):
        y = pd.Series(levels, index=st.index)
        if (y.sum() == b.sum() and (b - y).clip(lower=0).sum() <= budget
                and (max_stops is None or (b != y).sum() <= max_stops)):
            best = min(best, cost(g, b, y, stop_cost))
    return best


def test_solver_and_greedy_match_brute_force():
    rng = np.random.default_rng(10)
    for _ in range(12):
        st, g, b = instance(rng, n=4, cap_max=6)
        budget = int(rng.integers(0, 8))
        best = brute_force(st, g, b, budget)
        assert cost(g, b, R.solve_plan(st, g, b, budget)[0]) == pytest.approx(best)
        assert cost(g, b, R.greedy_plan(st, g, b, budget)) == pytest.approx(best)


def test_greedy_matches_the_solver_at_full_size():
    rng = np.random.default_rng(11)
    for budget in (10, 31, 50, None):
        st, g, b = instance(rng, n=37, cap_max=60)
        assert cost(g, b, R.greedy_plan(st, g, b, budget)) == pytest.approx(cost(g, b, R.solve_plan(st, g, b, budget)[0]))


def test_stop_cost_and_stop_limit_match_brute_force():
    rng = np.random.default_rng(12)
    for _ in range(8):
        st, g, b = instance(rng, n=4, cap_max=6)
        y = R.solve_plan(st, g, b, 6, stop_cost=0.4)[0]
        assert cost(g, b, y, 0.4) == pytest.approx(brute_force(st, g, b, 6, stop_cost=0.4))
        y = R.solve_plan(st, g, b, 6, max_stops=2)[0]
        assert (y != b).sum() <= 2
        assert cost(g, b, y) == pytest.approx(brute_force(st, g, b, 6, max_stops=2))


def test_carrying_out_a_plan_never_creates_bikes_or_overfills():
    rng = np.random.default_rng(13)
    for _ in range(200):
        n = int(rng.integers(2, 10))
        cap = pd.Series(rng.integers(1, 40, n))
        b = pd.Series([int(rng.integers(0, c + 1)) for c in cap])
        change = pd.Series(rng.integers(-15, 16, n))
        y = F.carry_out(b, cap, change)
        assert y.sum() == b.sum() and (y >= 0).all() and (y <= cap).all()
        assert ((y - b) * change >= 0).all() and ((y - b).abs() <= change.abs()).all()


def test_operator_moves_in_the_replay():
    t = lambda m: np.datetime64("2025-09-02T06:00") + np.timedelta64(m, "m")  # noqa: E731
    times, riders = np.array([t(10), t(20), t(30)]), np.array([-1, -1, -1])
    # Empty station: three riders fail. Five bikes delivered at 6:15 save the last two.
    assert int(F.failures_with_moves(times, riders, [], 10, 0)) == 3
    assert int(F.failures_with_moves(times, riders, [(t(15), 5)], 10, 0)) == 1
    # Without moves it is the plain replay, for every starting level at once
    picks, returns, _ = M.replay(riders, 10, np.arange(11))
    assert (F.failures_with_moves(times, riders, [], 10, np.arange(11)) == picks + returns).all()
