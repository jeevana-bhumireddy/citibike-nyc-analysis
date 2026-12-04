# Cleaning decisions

Each rule runs as its own step in `citibike/clean.py`, and the number of rows it removes is written to `outputs/cleaning_log.csv`.

| Step | Rule | Why |
|---|---|---|
| Load | Read every CSV as text, then `TRY_CAST` to proper types | One malformed value shouldn't crash the load. Bad values become NULL and are handled by the rules below |
| 1 | Remove duplicate `ride_id`s (keep the first) | Each ride should be counted once |
| 2 | Drop rows with missing or unparseable `started_at` / `ended_at` | Duration and time-of-day can't be computed without both |
| 3 | Keep only rides that **started** in the selected months | Monthly files can include a few rides from neighboring months |
| 4 | Drop rides shorter than **1 minute** | Mostly false starts or a rider re-docking a bike that didn't feel right |
| 5 | Drop rides longer than **24 hours** | Usually lost, stolen or unreturned bikes, not real trips |
| 6 | Drop rides with no start or end station name | Station-level analysis needs both ends. Mostly dockless e-bike trips ending away from a dock |
| 7 | Keep only `member` / `casual` rider types | Anything else is a data error |

## Derived columns

| Column | Definition |
|---|---|
| `duration_min` | `ended_at - started_at`, in minutes |
| `ride_date`, `start_hour` | Date and hour the ride started (NYC local time) |
| `day_of_week`, `day_name`, `is_weekend` | ISO weekday (1 = Monday); weekend = Saturday or Sunday |
| `year_month` | e.g. `2025-06` |
| `is_round_trip` | Start station = end station |
| `distance_km` | Straight-line (haversine) distance between start and end coordinates. The real route is longer |

## Weather

NOAA daily summaries for Central Park: precipitation (in), snowfall (in), max/min temperature (°F), average wind (mph). Missing precipitation and snow are treated as 0. `tavg_f` is the mean of max and min.
