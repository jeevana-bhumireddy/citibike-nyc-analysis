"""Clean raw Citi Bike trips and NOAA weather into analysis-ready Parquet files.

Every cleaning rule is applied as a separate step so the number of rows it
removes can be logged (outputs/cleaning_log.csv). Interviewers often ask
"how did you clean the data and how much did you drop?", and the log answers it.
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from . import config

RAW_COLUMNS = [
    "ride_id", "rideable_type", "started_at", "ended_at",
    "start_station_name", "start_station_id", "end_station_name", "end_station_id",
    "start_lat", "start_lng", "end_lat", "end_lng", "member_casual",
]


def find_trip_csvs(months: list[str], sample: bool = False) -> list[Path]:
    if sample:
        files = sorted(config.SAMPLE_DIR.glob("*tripdata*.csv"))
    else:
        files = [f for ym in months for f in sorted((config.RAW_DIR / ym).glob("*.csv"))]
    if not files:
        where = config.SAMPLE_DIR if sample else config.RAW_DIR
        raise FileNotFoundError(f"No trip CSVs found under {where}. Run the download step first.")
    return files


def clean_weather(weather_csv: Path, out_path: Path) -> pd.DataFrame:
    w = pd.read_csv(weather_csv)
    w.columns = [c.upper() for c in w.columns]
    w = w.reindex(columns=["DATE", "PRCP", "SNOW", "TMAX", "TMIN", "AWND"])
    w = w.rename(columns={
        "DATE": "date", "PRCP": "precip_in", "SNOW": "snow_in",
        "TMAX": "tmax_f", "TMIN": "tmin_f", "AWND": "wind_mph",
    })
    w["date"] = pd.to_datetime(w["date"]).dt.date
    for c in ["precip_in", "snow_in", "tmax_f", "tmin_f", "wind_mph"]:
        w[c] = pd.to_numeric(w[c], errors="coerce")
    w["precip_in"] = w["precip_in"].fillna(0)
    w["snow_in"] = w["snow_in"].fillna(0)
    w["tavg_f"] = (w["tmax_f"] + w["tmin_f"]) / 2
    w = w.drop_duplicates("date").sort_values("date")
    w.to_parquet(out_path, index=False)
    return w


def clean_trips(
    csv_files: list[Path],
    months: list[str] | None,
    out_path: Path,
    log_path: Path | None = None,
) -> pd.DataFrame:
    """Apply cleaning rules step by step, write Parquet, return the cleaning log."""
    con = duckdb.connect()
    files = [str(f) for f in csv_files]
    log: list[tuple[str, int]] = []

    def count(table: str) -> int:
        return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    # 1. Load everything as text first, so one malformed value can't crash the load
    con.execute(
        "CREATE TABLE raw AS SELECT * FROM read_csv(?, union_by_name=true, "
        "all_varchar=true, header=true)",
        [files],
    )
    missing = [c for c in RAW_COLUMNS if c not in [r[0] for r in con.execute("DESCRIBE raw").fetchall()]]
    if missing:
        raise ValueError(f"Raw files are missing expected columns: {missing}")
    log.append(("raw rows loaded", count("raw")))

    # 2. Cast types; unparseable values become NULL
    con.execute("""
        CREATE TABLE typed AS
        SELECT
            ride_id,
            LOWER(TRIM(rideable_type))              AS rideable_type,
            TRY_CAST(started_at AS TIMESTAMP)       AS started_at,
            TRY_CAST(ended_at   AS TIMESTAMP)       AS ended_at,
            NULLIF(TRIM(start_station_name), '')    AS start_station_name,
            NULLIF(TRIM(start_station_id), '')      AS start_station_id,
            NULLIF(TRIM(end_station_name), '')      AS end_station_name,
            NULLIF(TRIM(end_station_id), '')        AS end_station_id,
            TRY_CAST(start_lat AS DOUBLE)           AS start_lat,
            TRY_CAST(start_lng AS DOUBLE)           AS start_lng,
            TRY_CAST(end_lat   AS DOUBLE)           AS end_lat,
            TRY_CAST(end_lng   AS DOUBLE)           AS end_lng,
            LOWER(TRIM(member_casual))              AS member_casual
        FROM raw
    """)

    def step(label: str, sql_where: str) -> None:
        before = count("typed")
        con.execute(f"DELETE FROM typed WHERE NOT ({sql_where})")
        log.append((label, before - count("typed")))

    # 3. Cleaning rules (each logged)
    step("dropped: duplicate ride_id",
         "rowid IN (SELECT MIN(rowid) FROM typed GROUP BY ride_id)")
    step("dropped: missing or unparseable timestamps",
         "started_at IS NOT NULL AND ended_at IS NOT NULL")
    if months:
        month_list = ", ".join(f"'{m}'" for m in months)
        step("dropped: started outside the selected months",
             f"strftime(started_at, '%Y%m') IN ({month_list})")
    step(f"dropped: duration < {config.MIN_DURATION_MIN} min",
         f"epoch(ended_at - started_at) >= {config.MIN_DURATION_MIN * 60}")
    step(f"dropped: duration > {config.MAX_DURATION_MIN // 60} h",
         f"epoch(ended_at - started_at) <= {config.MAX_DURATION_MIN * 60}")
    step("dropped: missing start or end station",
         "start_station_name IS NOT NULL AND end_station_name IS NOT NULL")
    step("dropped: unknown rider type",
         "member_casual IN ('member', 'casual')")

    # 4. Derived columns used throughout the analysis
    con.execute("""
        CREATE TABLE trips AS
        SELECT
            *,
            epoch(ended_at - started_at) / 60.0                     AS duration_min,
            CAST(started_at AS DATE)                                AS ride_date,
            hour(started_at)                                        AS start_hour,
            isodow(started_at)                                      AS day_of_week,   -- 1 = Mon
            strftime(started_at, '%a')                              AS day_name,
            isodow(started_at) >= 6                                 AS is_weekend,
            strftime(started_at, '%Y-%m')                           AS year_month,
            start_station_name = end_station_name                   AS is_round_trip,
            -- straight-line (haversine) distance in km
            2 * 6371 * asin(sqrt(
                pow(sin(radians(end_lat - start_lat) / 2), 2) +
                cos(radians(start_lat)) * cos(radians(end_lat)) *
                pow(sin(radians(end_lng - start_lng) / 2), 2)
            ))                                                      AS distance_km
        FROM typed
    """)
    final_rows = count("trips")
    log.append(("clean rows kept", final_rows))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY trips TO '{out_path.as_posix()}' (FORMAT PARQUET)")
    con.close()

    log_df = pd.DataFrame(log, columns=["step", "rows"])
    raw_rows = log_df.loc[0, "rows"]
    log_df["pct_of_raw"] = (log_df["rows"] / raw_rows * 100).round(2) if raw_rows else 0
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_df.to_csv(log_path, index=False)
    return log_df


def run(months: list[str], sample: bool = False) -> pd.DataFrame:
    csvs = find_trip_csvs(months, sample=sample)
    print(f"[clean] loading {len(csvs)} trip file(s)")
    log_df = clean_trips(
        csvs,
        months=None if sample else months,
        out_path=config.TRIPS_PARQUET,
        log_path=config.CLEANING_LOG,
    )
    weather_csv = (config.SAMPLE_DIR if sample else config.WEATHER_DIR) / "central_park_daily.csv"
    clean_weather(weather_csv, config.WEATHER_PARQUET)
    print(log_df.to_string(index=False))
    return log_df
