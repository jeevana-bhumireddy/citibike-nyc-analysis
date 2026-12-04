"""Export aggregated CSVs sized for Tableau Public.

Tableau Public struggles with millions of trip rows, so these files aggregate
trips to station x date x hour level, which keeps every dashboard filter working.
"""
from __future__ import annotations

from . import analyze, config


def run() -> None:
    con = analyze.connect()

    con.execute(f"""
        COPY (
            SELECT
                ride_date,
                year_month,
                day_name,
                is_weekend,
                start_hour,
                start_station_name                AS station,
                MEDIAN(start_lat)                 AS lat,
                MEDIAN(start_lng)                 AS lng,
                member_casual,
                rideable_type,
                COUNT(*)                          AS rides,
                ROUND(AVG(duration_min), 2)       AS avg_duration_min
            FROM trips
            GROUP BY ALL
        ) TO '{(config.TABLEAU_DIR / "rides_by_station_hour.csv").as_posix()}' (HEADER, DELIMITER ',')
    """)

    # Station-level net flow and daily weather are already produced by the SQL step
    for name in ["station_net_flow", "daily_rides_weather"]:
        src = config.TABLES_DIR / f"{name}.csv"
        if src.exists():
            (config.TABLEAU_DIR / src.name).write_bytes(src.read_bytes())

    con.close()
    print(f"[tableau] wrote files to {config.TABLEAU_DIR}")
