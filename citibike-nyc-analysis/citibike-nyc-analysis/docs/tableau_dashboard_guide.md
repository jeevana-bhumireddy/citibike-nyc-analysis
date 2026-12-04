# Building the Tableau Public dashboard

Running `python run_pipeline.py` writes three Tableau-ready files to `outputs/tableau/`:

| File | Grain | Use for |
|---|---|---|
| `rides_by_station_hour.csv` | station × date × hour × rider type × bike type | KPI tiles, hourly charts, heatmap, filters |
| `station_net_flow.csv` | one row per station | Imbalance map |
| `daily_rides_weather.csv` | one row per day | Weather charts |

Tableau Public is free: [public.tableau.com](https://public.tableau.com/). Download the desktop app and sign in.

## Steps

1. **Connect data:** *Connect → Text file →* `rides_by_station_hour.csv`. Add the other two files as separate data sources.
2. **KPI tiles** (one sheet each, shown as large text):
   - Total rides = `SUM([rides])`
   - % member rides = `SUM(IF [member_casual]="member" THEN [rides] END) / SUM([rides])`
   - Avg duration = `SUM([avg_duration_min]*[rides]) / SUM([rides])` (weighted, because the file is pre-aggregated)
3. **Hourly demand line:** Columns = `start_hour`, Rows = `SUM(rides)`, Color = `is_weekend`. Divide by the number of days if you want averages.
4. **Heatmap:** Columns = `start_hour`, Rows = `day_name` (sort Mon→Sun), Color = `SUM(rides)`, Mark = Square.
5. **Imbalance map** (from `station_net_flow.csv`): put `lng` on Columns and `lat` on Rows and set both to *Geographic Role → Longitude / Latitude*. Color = `avg_daily_net_flow` using a diverging red–blue palette centered at 0. Size = `avg_daily_departures`. Tooltip = station name and flows.
6. **Weather scatter** (from `daily_rides_weather.csv`): Columns = `tavg_f`, Rows = `rides`, Color = a calculated field `IF [precip_in] >= 0.1 THEN "Rain" ELSE "Dry" END`.
7. **Dashboard:** *New Dashboard*, size 1200 × 900. KPI tiles go across the top, the map in the middle, and hourly/heatmap/weather charts below. Add filters for `year_month`, `member_casual` and `rideable_type`, and set them to *Apply to all worksheets using this data source*.
8. **Publish:** *File → Save to Tableau Public*. Copy the link into the README's "Interactive dashboard" line and onto your resume.

**Tip:** give the dashboard a one-line title that states the main insight, for example "Midtown empties out by 9 AM; parks fill up on weekends." Hiring managers remember insights, not chart types.
