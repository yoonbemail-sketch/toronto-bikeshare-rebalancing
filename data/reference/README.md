# Reference data

`stations_2026-11-24.csv`: the 1,075 Bike Share Toronto stations as the live feed
listed them at 2:59pm on 24 November 2026, with location and dock count. Every
result in this repo is based on this list. The feed only shows the present, so it
is committed: a fresh download would change which stations are studied and how
many docks they have.

**Where it comes from.** The original download was not saved. This copy was read
from the community archive of the same feed
([toronto-bikeshare-data](https://github.com/ThatRandomUser23/toronto-bikeshare-data)),
at the snapshot closest to the original run.

**How it was checked against the committed results:**

- Names, coordinates and dock counts match all 148 stations in
  `study_stations.csv` and `plan_example_wide.csv`.
- That match holds only from 1:21am on 24 November to 4:55am on 25 November. Just
  outside that window, at least one dock count differs.
- None of the 64 stations in `stations_missing_from_gbfs.csv` is in the list, as
  expected.

The station data is published by Bike Share Toronto under the
Open Government Licence – Toronto.
