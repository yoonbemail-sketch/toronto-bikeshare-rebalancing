"""The replay is the measuring stick for every result, so it is checked by hand here."""
import numpy as np
import pytest

import morning as M


def replay(deltas, capacity, start):
    picks, returns, end = M.replay(deltas, capacity, start)
    return int(picks), int(returns), int(end)


def test_pickup_at_an_empty_station_fails_and_the_count_stays_at_zero():
    assert replay([-1, -1, -1], capacity=10, start=1) == (2, 0, 0)


def test_return_to_a_full_station_fails_and_the_count_stays_at_capacity():
    assert replay([1, 1, 1], capacity=5, start=4) == (0, 2, 5)


def test_order_matters():
    # One bike, two docks. Return first: both work. Pickups first: the second one fails.
    assert replay([1, -1, -1], capacity=2, start=1) == (0, 0, 0)
    assert replay([-1, -1, 1], capacity=2, start=1) == (1, 0, 1)


def test_no_events_and_zero_capacity():
    assert replay([], capacity=10, start=3) == (0, 0, 3)
    assert replay([-1, 1], capacity=0, start=0) == (1, 1, 0)


def test_many_starting_levels_at_once_match_one_at_a_time():
    rng = np.random.default_rng(1)
    for _ in range(50):
        cap = int(rng.integers(1, 30))
        deltas = rng.choice([-1, 1], size=int(rng.integers(0, 80)), p=[0.6, 0.4])
        together = M.replay(deltas, cap, np.arange(cap + 1))
        for y in range(cap + 1):
            assert replay(deltas, cap, y) == tuple(int(a[y]) for a in together)


def test_bikes_are_conserved():
    # end = start + returns that worked - pickups that worked
    rng = np.random.default_rng(2)
    for _ in range(200):
        cap = int(rng.integers(1, 40))
        start = int(rng.integers(0, cap + 1))
        deltas = rng.choice([-1, 1], size=60)
        picks, returns, end = replay(deltas, cap, start)
        assert end == start + ((deltas > 0).sum() - returns) - ((deltas < 0).sum() - picks)
        assert 0 <= end <= cap


def test_failure_curve_is_convex():
    """Each extra bike helps no more than the one before (Raviv & Kolka 2013, Theorem 1).
    This is why greedy_plan and the integer program agree (tests/test_plan.py)."""
    rng = np.random.default_rng(3)
    for _ in range(500):
        cap = int(rng.integers(2, 50))
        deltas = rng.choice([-1, 1], size=int(rng.integers(0, 120)), p=(lambda p: [p, 1 - p])(rng.random()))
        picks, returns, _ = M.replay(deltas, cap, np.arange(cap + 1))
        assert (np.diff(picks + returns, n=2) >= 0).all()


@pytest.mark.parametrize("start", [0, 3, 10])
def test_replay_does_not_change_its_input(start):
    levels = np.array([start, start])
    M.replay([-1, 1, -1], 10, levels)
    assert (levels == start).all()
