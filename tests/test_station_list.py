"""The committed station list must be the one the committed results were made with."""
import pandas as pd

import config


def test_station_list_matches_the_results():
    now = pd.read_csv(config.STATION_LIST, index_col="station_id")
    assert now.index.is_unique and (now.capacity > 0).all()
    for table in ("study_stations.csv", "plan_example_wide.csv"):
        then = pd.read_csv(config.TABLES / table, index_col="station_id")
        same = now.loc[then.index]
        assert (same.capacity == then.capacity).all() and (same.name == then.name).all()
        assert (same[["lat", "lon"]] - then[["lat", "lon"]]).abs().max().max() < 1e-9
    missing = pd.read_csv(config.TABLES / "stations_missing_from_gbfs.csv", index_col=0)
    assert not now.index.intersection(missing.index).size
