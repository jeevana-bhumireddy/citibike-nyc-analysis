"""Download Citi Bike monthly trip data and NOAA Central Park weather."""
from __future__ import annotations

import calendar
import io
import zipfile
from pathlib import Path

import requests

from . import config

# Citi Bike has changed its file naming over the years, so try each pattern.
FILENAME_PATTERNS = [
    "{ym}-citibike-tripdata.zip",
    "{ym}-citibike-tripdata.csv.zip",
]


def _extract_zip(data: bytes, dest: Path) -> list[Path]:
    """Extract a zip (including any zips nested inside it) and return CSV paths."""
    csvs: list[Path] = []
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for member in zf.namelist():
            if member.startswith("__MACOSX") or member.endswith("/"):
                continue
            name = Path(member).name
            if name.lower().endswith(".zip"):
                csvs += _extract_zip(zf.read(member), dest)
            elif name.lower().endswith(".csv"):
                out = dest / name
                out.write_bytes(zf.read(member))
                csvs.append(out)
    return csvs


def download_month(ym: str, force: bool = False) -> list[Path]:
    """Download and unzip one month of trips into data/raw/<ym>/."""
    dest = config.RAW_DIR / ym
    existing = sorted(dest.glob("*.csv"))
    if existing and not force:
        print(f"[download] {ym}: already have {len(existing)} CSV file(s), skipping")
        return existing

    dest.mkdir(parents=True, exist_ok=True)
    for pattern in FILENAME_PATTERNS:
        url = f"{config.TRIPDATA_BASE_URL}/{pattern.format(ym=ym)}"
        print(f"[download] trying {url}")
        resp = requests.get(url, timeout=600)
        if resp.status_code == 200:
            csvs = _extract_zip(resp.content, dest)
            print(f"[download] {ym}: extracted {len(csvs)} CSV file(s)")
            return csvs
    raise RuntimeError(
        f"Could not find trip data for {ym}. Check the file list at "
        f"{config.TRIPDATA_BASE_URL}/index.html, download the zip by hand and "
        f"unzip its CSVs into {dest}"
    )


def download_weather(months: list[str], force: bool = False) -> Path:
    """Download daily weather for Central Park covering all requested months."""
    out = config.WEATHER_DIR / "central_park_daily.csv"
    if out.exists() and not force:
        print(f"[download] weather: already have {out.name}, skipping")
        return out

    months = sorted(months)
    start = f"{months[0][:4]}-{months[0][4:]}-01"
    y, m = int(months[-1][:4]), int(months[-1][4:])
    end = f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"
    params = {
        "dataset": "daily-summaries",
        "stations": config.NOAA_STATION,
        "startDate": start,
        "endDate": end,
        "dataTypes": "PRCP,SNOW,TMAX,TMIN,AWND",
        "units": "standard",
        "format": "csv",
    }
    print(f"[download] weather {start} to {end}")
    resp = requests.get(config.NOAA_URL, params=params, timeout=120)
    resp.raise_for_status()
    out.write_text(resp.text)
    return out


def download_all(months: list[str], force: bool = False) -> None:
    for ym in months:
        download_month(ym, force=force)
    download_weather(months, force=force)
