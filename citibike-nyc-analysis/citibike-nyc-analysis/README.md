# NYC Citi Bike Demand & Station-Imbalance Analysis

![tests](https://github.com/YOUR-GITHUB-USERNAME/citibike-nyc-analysis/actions/workflows/tests.yml/badge.svg)

**Business question:** *When and where does Citi Bike run out of bikes or docks, and what drives demand?*

Citi Bike spends a lot of money moving bikes by truck from stations that fill up to stations that run empty. This project analyzes millions of NYC Citi Bike trips, plus daily weather, to find:

- when demand peaks (commuting vs. leisure),
- which stations consistently lose or gain bikes (rebalancing hotspots),
- how members and casual riders behave differently,
- how rain and temperature change ridership,
- how e-bike adoption differs by rider type and season.

> 📊 **Interactive dashboard:** [Tableau Public link](#) · or open `outputs/dashboard.html`

---

## Key findings

> **TODO:** replace each bracket with your real numbers from `outputs/tables/` after running the pipeline.

| # | Finding | Evidence |
|---|---------|----------|
| 1 | Weekday demand peaks at **[hour] AM** and **[hour] PM**; weekends peak at **[hour]** | `hourly_demand.csv` |
| 2 | **[Station name]** loses about **[N] bikes/day** on average, the largest deficit in the system | `station_net_flow.csv` |
| 3 | Casual riders take **[X]×** longer rides than members (median **[a]** vs **[b]** min) | `member_vs_casual.csv` |
| 4 | Heavy-rain days cut ridership by **[X]%** compared with dry days in the same month | `weather_impact.csv` |
| 5 | E-bikes make up **[X]%** of rides, and casual riders use them [more / less] than members | `ebike_share.csv` |

## Recommendations

> **TODO:** write 3–5 recommendations based on your findings. Example structure:

1. **Pre-position bikes before the morning rush** at [top AM-deficit stations] (`am_peak_imbalance.csv`).
2. **Schedule truck pickups** at [top gainer stations], which fill up and block returns.
3. **Adjust staffing and rebalancing on rainy days**, when demand drops [X]%.
4. **Target casual riders with membership offers** at [stations / times where casual riders cluster].

---

## Charts

| | |
|---|---|
| ![Hourly demand](outputs/figures/01_hourly_demand.png) | ![Heatmap](outputs/figures/02_weekday_hour_heatmap.png) |
| ![Station imbalance](outputs/figures/03_station_imbalance.png) | ![Members vs casual](outputs/figures/04_member_vs_casual.png) |
| ![Weather impact](outputs/figures/05_weather_impact.png) | ![Temperature vs rides](outputs/figures/06_temperature_vs_rides.png) |

---

## Tech stack

| Purpose | Tools |
|---|---|
| Data processing | Python, Pandas |
| SQL analytics | DuckDB (CTEs, window functions, full outer joins) |
| Visualization | Matplotlib, Plotly, Tableau Public |
| Testing / CI | pytest, GitHub Actions |

## Data

| Source | What | Link |
|---|---|---|
| Citi Bike System Data | Monthly trip records: start/end time and station, coordinates, bike type, rider type | [citibikenyc.com/system-data](https://citibikenyc.com/system-data) |
| NOAA GHCN-Daily | Daily precipitation and temperature at Central Park (USW00094728) | [ncei.noaa.gov](https://www.ncei.noaa.gov/) |

Default months: **January, June and July 2025** (one winter month and two summer months for a seasonal comparison). You can change them with `--months`.

Trip data is provided by Citi Bike under the data license agreement linked on its [System Data page](https://citibikenyc.com/system-data).

## Methodology

1. **Download:** monthly trip zips from Citi Bike's public bucket and daily weather from NOAA (`citibike/download.py`).
2. **Clean:** DuckDB loads every file as text, casts types, then applies each cleaning rule as a separate logged step (`citibike/clean.py`). See [docs/cleaning_decisions.md](docs/cleaning_decisions.md) and `outputs/cleaning_log.csv` for rows removed at each step.
3. **Analyze:** 10 SQL queries in [`sql/`](sql/) answer the business questions. Results are saved to `outputs/tables/`.
4. **Visualize:** PNG charts for this README, a self-contained Plotly dashboard, and aggregated CSVs for Tableau Public ([guide](docs/tableau_dashboard_guide.md)).

### Station imbalance metric

For every station and day: **net flow = arrivals − departures**. Averaging across days gives a stable measure of whether a station tends to *empty out* (negative, needs bikes delivered) or *fill up* (positive, needs bikes removed). Stations active on fewer than 10 days are excluded so new or temporary stations don't distort the ranking.

### Weather comparison

Rain impact is compared **within each month** (rainy June days vs. dry June days), so the summer/winter difference doesn't get mistaken for a rain effect.

## Project structure

```
citibike-nyc-analysis/
├── run_pipeline.py          # one command runs everything
├── citibike/
│   ├── config.py            # paths, default months, thresholds
│   ├── download.py          # Citi Bike + NOAA downloaders
│   ├── clean.py             # logged cleaning steps -> Parquet
│   ├── analyze.py           # runs sql/*.sql -> outputs/tables/
│   ├── visualize.py         # PNG charts + HTML dashboard
│   ├── export_tableau.py    # aggregated CSVs for Tableau Public
│   └── sample_data.py       # synthetic data for tests / CI
├── sql/                     # one file per business question
├── tests/                   # pytest unit tests for cleaning rules
├── docs/                    # cleaning decisions, Tableau guide
├── outputs/                 # tables, figures, dashboard (generated)
└── data/                    # raw + processed data (git-ignored)
```

## How to run

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/citibike-nyc-analysis.git
cd citibike-nyc-analysis
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python run_pipeline.py             # downloads 3 months of data (a few GB unzipped), then runs everything
```

Other options:

```bash
python run_pipeline.py --months 202406 202407 202412   # choose months
python run_pipeline.py --skip-download                 # reuse files already in data/raw/
python run_pipeline.py --sample                        # synthetic data, to test the code quickly
pytest -q                                              # unit tests
```

If a download fails because Citi Bike renamed a file, download the month's zip by hand from the [file index](https://s3.amazonaws.com/tripdata/index.html), unzip the CSVs into `data/raw/YYYYMM/`, and run with `--skip-download`.

## Limitations

- Net flow measures **rider-driven** imbalance. Citi Bike's own truck rebalancing isn't in the trip data, so a station can look balanced in reality while still showing a large deficit here.
- Dockless e-bike trips that end away from a station are dropped (no end station), which slightly undercounts e-bike use.
- Three months show seasonal contrast but not long-term trends.

## Author

**Jeevana** · MS Computer Engineering, NYU · [LinkedIn](#) · [Email](#)
