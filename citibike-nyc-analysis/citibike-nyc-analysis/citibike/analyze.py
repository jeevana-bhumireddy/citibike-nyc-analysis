"""Run every query in sql/ against the cleaned data and save results as CSV."""
from __future__ import annotations

import duckdb
import pandas as pd

from . import config


def connect() -> duckdb.DuckDBPyConnection:
    """DuckDB connection with `trips` and `weather` views over the Parquet files."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW trips AS SELECT * FROM read_parquet('{config.TRIPS_PARQUET.as_posix()}')")
    con.execute(f"CREATE VIEW weather AS SELECT * FROM read_parquet('{config.WEATHER_PARQUET.as_posix()}')")
    return con


def run_query(con: duckdb.DuckDBPyConnection, sql_file) -> pd.DataFrame:
    sql = sql_file.read_text().replace("{min_station_days}", str(config.MIN_STATION_DAYS))
    return con.execute(sql).df()


def run() -> dict[str, pd.DataFrame]:
    con = connect()
    results: dict[str, pd.DataFrame] = {}
    for sql_file in sorted(config.SQL_DIR.glob("*.sql")):
        name = sql_file.stem.split("_", 1)[1]  # "02_hourly_demand" -> "hourly_demand"
        df = run_query(con, sql_file)
        df.to_csv(config.TABLES_DIR / f"{name}.csv", index=False)
        results[name] = df
        print(f"[analyze] {sql_file.name}: {len(df)} row(s)")
    con.close()
    return results
