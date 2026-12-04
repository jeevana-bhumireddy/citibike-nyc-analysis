"""Unit tests for the cleaning rules, using a tiny hand-made CSV."""
import csv
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from citibike.clean import RAW_COLUMNS, clean_trips  # noqa: E402

GOOD = {
    "rideable_type": "classic_bike", "start_station_name": "A", "start_station_id": "1",
    "end_station_name": "B", "end_station_id": "2", "start_lat": "40.75", "start_lng": "-73.98",
    "end_lat": "40.76", "end_lng": "-73.97", "member_casual": "member",
}


def _row(ride_id, start, end, **overrides):
    return {**GOOD, "ride_id": ride_id, "started_at": start, "ended_at": end, **overrides}


def _write(tmp_path, rows):
    path = tmp_path / "test-citibike-tripdata.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RAW_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return path


def _run(tmp_path, rows, months=None):
    out = tmp_path / "trips.parquet"
    log = clean_trips([_write(tmp_path, rows)], months=months, out_path=out)
    return pd.read_parquet(out), log


def test_keeps_valid_ride_and_derives_columns(tmp_path):
    trips, _ = _run(tmp_path, [_row("r1", "2025-06-02 08:00:00", "2025-06-02 08:15:00")])
    assert len(trips) == 1
    r = trips.iloc[0]
    assert r.duration_min == 15
    assert r.start_hour == 8
    assert r.day_of_week == 1 and not r.is_weekend  # 2 June 2025 is a Monday
    assert 0.5 < r.distance_km < 2


def test_drops_short_long_and_bad_rides(tmp_path):
    rows = [
        _row("ok", "2025-06-02 08:00:00", "2025-06-02 08:10:00"),
        _row("short", "2025-06-02 08:00:00", "2025-06-02 08:00:30"),
        _row("long", "2025-06-02 08:00:00", "2025-06-04 08:00:00"),
        _row("no_station", "2025-06-02 08:00:00", "2025-06-02 08:10:00", end_station_name=""),
        _row("bad_time", "not a date", "2025-06-02 08:10:00"),
        _row("bad_rider", "2025-06-02 08:00:00", "2025-06-02 08:10:00", member_casual="unknown"),
    ]
    trips, log = _run(tmp_path, rows)
    assert list(trips.ride_id) == ["ok"]
    assert log.loc[log.step == "clean rows kept", "rows"].item() == 1


def test_removes_duplicate_ride_ids(tmp_path):
    row = _row("dup", "2025-06-02 08:00:00", "2025-06-02 08:10:00")
    trips, _ = _run(tmp_path, [row, row])
    assert len(trips) == 1


def test_month_filter(tmp_path):
    rows = [
        _row("june", "2025-06-30 23:50:00", "2025-07-01 00:05:00"),
        _row("july", "2025-07-01 09:00:00", "2025-07-01 09:20:00"),
    ]
    trips, _ = _run(tmp_path, rows, months=["202506"])
    assert list(trips.ride_id) == ["june"]
