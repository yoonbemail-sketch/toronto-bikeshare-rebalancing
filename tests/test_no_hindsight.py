"""Nothing that happens after 9pm may reach a plan, and no morning delivery may count twice."""
import numpy as np
import pandas as pd
import pytest

pytest.importorskip("matplotlib")
pytest.importorskip("pulp")
pytest.importorskip("highspy")

import focus as F  # noqa: E402
import observed as O  # noqa: E402

DAY = pd.Timestamp("2025-09-02")
T = lambda hm: DAY + pd.Timedelta(hm + ":00")  # noqa: E731


def night(rng, ids):
    usable = rng.integers(10, 40, len(ids))
    bikes = lambda: pd.Series(rng.integers(0, usable + 1), index=ids)  # noqa: E731
    return pd.DataFrame({"bikes_9pm": bikes(), "usable_9pm": usable, "usable_6am": usable,
                         "no_moves_6am": bikes(), "observed_6am": bikes()})


@pytest.mark.parametrize("end", ["no_moves_6am", "observed_6am"])
def test_forecast_uses_only_what_is_known_at_9pm(end):
    rng = np.random.default_rng(5)
    ids, days = list(range(6)), pd.bdate_range("2025-08-01", periods=30)
    nights = {d: night(rng, ids) for d in days}
    day = days[24]
    before = O.forecast(nights, day, end)
    # Change that night's morning and every later night: the forecast must not move
    later = {d: n if d < day else night(rng, ids) for d, n in nights.items()}
    later[day][["bikes_9pm", "usable_9pm"]] = nights[day][["bikes_9pm", "usable_9pm"]]
    assert before.equals(O.forecast(later, day, end))
    assert (before >= 0).all() and (before <= nights[day].usable_9pm).all()


def test_forecast_is_the_9pm_count_plus_the_average_change():
    days = pd.bdate_range("2025-08-01", periods=3)
    n = lambda nine, six: pd.DataFrame({"bikes_9pm": [nine], "usable_9pm": [20], "no_moves_6am": [six]}, index=[1])  # noqa: E731
    nights = {days[0]: n(10, 6), days[1]: n(10, 8), days[2]: n(12, 0)}
    assert O.forecast(nights, days[2])[1] == 9          # 12 - (4 + 2) / 2


def snapshots(rows):
    return pd.DataFrame([dict(station_id=1, t=T(hm), bikes=b, usable=30) for hm, b in rows])


def test_a_delivery_already_in_the_6am_count_is_not_replayed_again():
    trips = O.Trips(pd.DataFrame({"station_id": [], "time": pd.to_datetime([]), "d": []}))
    day = pd.DatetimeIndex([DAY])
    # Ten bikes arrive between 5:50 and 6:04. The 6am count is read at 6:04, bikes included.
    s = snapshots([("05:35", 2), ("05:50", 2), ("06:04", 12), ("06:20", 12)])
    assert O.state_at(s, trips, T("06:00")).bikes[1] == 12
    assert F.morning_moves(s, trips, day).empty
    # Here the 6am count is read at 5:56, before the bikes came, so they are replayed.
    s = snapshots([("05:40", 2), ("05:56", 2), ("06:12", 12), ("06:28", 12)])
    assert O.state_at(s, trips, T("06:00")).bikes[1] == 2
    assert F.morning_moves(s, trips, day).moved.tolist() == [10]


def test_bringing_a_delivery_forward_adds_no_bikes():
    ops = {1: [(T("07:00").to_datetime64(), 6), (T("08:00").to_datetime64(), -2), (T("09:00").to_datetime64(), 7)]}
    y, cap = pd.Series({1: 5, 2: 9}), pd.Series({1: 30, 2: 20})
    moved, start = F.earlier(ops, 1, 10, y, cap)
    assert start[1] == 15 and start[2] == 9
    assert [k for _, k in moved[1]] == [3, -2, 0]       # the last delivery goes first
    moved, start = F.earlier(ops, 1, 10, y, pd.Series({1: 8, 2: 20}))
    assert start[1] == 8 and sum(k for _, k in moved[1]) == 11 - 3      # no more than the free docks
