"""Project-wide settings and paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
SAMPLE_DIR = RAW_DIR / "sample"
WEATHER_DIR = RAW_DIR / "weather"
PROCESSED_DIR = DATA_DIR / "processed"

SQL_DIR = ROOT / "sql"
OUTPUT_DIR = ROOT / "outputs"
TABLES_DIR = OUTPUT_DIR / "tables"
FIGURES_DIR = OUTPUT_DIR / "figures"
TABLEAU_DIR = OUTPUT_DIR / "tableau"

TRIPS_PARQUET = PROCESSED_DIR / "trips.parquet"
WEATHER_PARQUET = PROCESSED_DIR / "weather.parquet"
CLEANING_LOG = OUTPUT_DIR / "cleaning_log.csv"

# Default months to analyze (YYYYMM). Two summer months + one winter month
# lets you compare seasons. Change these or pass --months on the command line.
DEFAULT_MONTHS = ["202501", "202506", "202507"]

# Citi Bike public trip data bucket (index page: https://s3.amazonaws.com/tripdata/index.html)
TRIPDATA_BASE_URL = "https://s3.amazonaws.com/tripdata"

# NOAA daily summaries for Central Park (GHCND:USW00094728). No API token needed.
NOAA_URL = "https://www.ncei.noaa.gov/access/services/data/v1"
NOAA_STATION = "USW00094728"

# Cleaning thresholds
MIN_DURATION_MIN = 1      # shorter rides are usually false starts / re-docks
MAX_DURATION_MIN = 24 * 60  # longer rides are usually lost or unreturned bikes

# A station needs at least this many active days to appear in imbalance rankings
MIN_STATION_DAYS = 10

for _d in (RAW_DIR, WEATHER_DIR, PROCESSED_DIR, TABLES_DIR, FIGURES_DIR, TABLEAU_DIR):
    _d.mkdir(parents=True, exist_ok=True)
