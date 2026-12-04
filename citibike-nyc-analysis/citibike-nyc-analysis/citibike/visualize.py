"""Static charts (PNG, for the README) and an interactive HTML dashboard."""
from __future__ import annotations

import html

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from . import config

BLUE, ORANGE, GREY = "#2563eb", "#f59e0b", "#9ca3af"
LOSS, GAIN = "#dc2626", "#2563eb"
RIDER_COLORS = {"member": BLUE, "casual": ORANGE}
DAYTYPE_COLORS = {"Weekday": BLUE, "Weekend": ORANGE}

plt.rcParams.update({
    "figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 13, "font.size": 10,
})


def _t(name: str) -> pd.DataFrame:
    return pd.read_csv(config.TABLES_DIR / f"{name}.csv")


def _save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(config.FIGURES_DIR / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- static PNGs
def plot_hourly_demand() -> None:
    df = _t("hourly_demand")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for day_type, g in df.groupby("day_type"):
        ax.plot(g["start_hour"], g["avg_rides"], marker="o", ms=3, lw=2,
                color=DAYTYPE_COLORS.get(day_type, GREY), label=day_type)
    ax.set(title="Average rides by hour: weekdays vs. weekends",
           xlabel="Hour of day (ride start)", ylabel="Avg rides per hour", xticks=range(0, 24, 2))
    ax.legend(frameon=False)
    _save(fig, "01_hourly_demand")


def plot_heatmap() -> None:
    df = _t("weekday_hour_heatmap")
    pivot = df.pivot_table(index=["day_of_week", "day_name"], columns="start_hour", values="avg_rides")
    fig, ax = plt.subplots(figsize=(11, 3.8))
    im = ax.imshow(pivot.values, aspect="auto", cmap="Blues")
    ax.set_yticks(range(len(pivot)), [n for _, n in pivot.index])
    ax.set_xticks(range(0, 24, 2), range(0, 24, 2))
    ax.set(title="When does NYC ride? Average rides by day and hour", xlabel="Hour of day")
    fig.colorbar(im, ax=ax, label="Avg rides")
    _save(fig, "02_weekday_hour_heatmap")


def plot_station_imbalance(top_n: int = 10) -> None:
    df = _t("station_net_flow")
    show = pd.concat([df.nsmallest(top_n, "avg_daily_net_flow"),
                      df.nlargest(top_n, "avg_daily_net_flow")]).drop_duplicates("station")
    show = show.sort_values("avg_daily_net_flow")
    colors = [LOSS if v < 0 else GAIN for v in show["avg_daily_net_flow"]]
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(show) + 1.2))
    ax.barh(show["station"], show["avg_daily_net_flow"], color=colors)
    ax.axvline(0, color="black", lw=0.8)
    ax.set(title=f"Station imbalance: top {top_n} bike losers (red) and gainers (blue)",
           xlabel="Avg daily net flow (arrivals - departures)")
    _save(fig, "03_station_imbalance")


def plot_member_vs_casual() -> None:
    df = _t("member_vs_casual").set_index("member_casual")
    metrics = [("pct_of_rides", "% of rides"), ("median_duration_min", "Median ride (min)"),
               ("pct_weekend", "% rides on weekends"), ("pct_round_trip", "% round trips")]
    fig, axes = plt.subplots(1, len(metrics), figsize=(12, 3.6))
    for ax, (col, label) in zip(axes, metrics):
        ax.bar(df.index, df[col], color=[RIDER_COLORS.get(i, GREY) for i in df.index])
        ax.set_title(label, fontsize=11)
        for i, v in enumerate(df[col]):
            ax.text(i, v, f"{v:g}", ha="center", va="bottom", fontsize=9)
    fig.suptitle("Members vs. casual riders", fontweight="bold")
    _save(fig, "04_member_vs_casual")


def plot_weather() -> None:
    df = _t("weather_impact")
    agg = df.groupby(["year_month", "rain_bucket"], as_index=False)["avg_daily_rides"].sum()
    pivot = agg.pivot(index="year_month", columns="rain_bucket", values="avg_daily_rides")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    pivot.plot(kind="bar", ax=ax, color=["#93c5fd", "#3b82f6", "#1e3a8a"][: pivot.shape[1]], rot=0)
    ax.set(title="Avg daily rides by rain level, within each month",
           xlabel="Month", ylabel="Avg daily rides")
    ax.legend(title="", frameon=False)
    _save(fig, "05_weather_impact")

    daily = _t("daily_rides_weather").dropna(subset=["tavg_f"])
    fig, ax = plt.subplots(figsize=(7, 4.5))
    rainy = daily["precip_in"] >= 0.1
    ax.scatter(daily.loc[~rainy, "tavg_f"], daily.loc[~rainy, "rides"], color=BLUE, alpha=0.7, label="Dry / trace")
    ax.scatter(daily.loc[rainy, "tavg_f"], daily.loc[rainy, "rides"], color=ORANGE, alpha=0.8, label="Rain >= 0.1 in")
    ax.set(title="Daily rides vs. average temperature", xlabel="Avg temperature (°F)", ylabel="Rides per day")
    ax.legend(frameon=False)
    _save(fig, "06_temperature_vs_rides")


def plot_ebike() -> None:
    df = _t("ebike_share")
    pivot = df.pivot(index="year_month", columns="member_casual", values="pct_ebike")
    fig, ax = plt.subplots(figsize=(8, 4))
    pivot.plot(kind="bar", ax=ax, rot=0, color=[RIDER_COLORS.get(c, GREY) for c in pivot.columns])
    ax.set(title="E-bike share of rides by month and rider type", xlabel="Month", ylabel="% of rides on e-bikes")
    ax.legend(title="", frameon=False)
    _save(fig, "07_ebike_share")


# ------------------------------------------------------- interactive dashboard
def build_dashboard() -> None:
    kpi = _t("kpis").iloc[0]
    tiles = [
        ("Total rides", f"{int(kpi.total_rides):,}"),
        ("Avg rides / day", f"{int(kpi.avg_rides_per_day):,}"),
        ("Median ride", f"{kpi.median_duration_min:g} min"),
        ("Member rides", f"{kpi.pct_member_rides:g}%"),
        ("E-bike rides", f"{kpi.pct_ebike_rides:g}%"),
        ("Active stations", f"{int(kpi.active_stations):,}"),
    ]

    figs: list[tuple[str, go.Figure]] = []

    hourly = _t("hourly_demand")
    figs.append(("Rides by hour", px.line(
        hourly, x="start_hour", y="avg_rides", color="day_type", markers=True,
        color_discrete_map=DAYTYPE_COLORS,
        labels={"start_hour": "Hour of day", "avg_rides": "Avg rides", "day_type": ""})))

    hm = _t("weekday_hour_heatmap").pivot_table(index="day_name", columns="start_hour", values="avg_rides")
    hm = hm.reindex(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]).dropna(how="all")
    figs.append(("Day x hour heatmap", px.imshow(
        hm, color_continuous_scale="Blues", aspect="auto",
        labels={"x": "Hour of day", "y": "", "color": "Avg rides"})))

    flow = _t("station_net_flow").dropna(subset=["lat", "lng"])
    lim = max(abs(flow["avg_daily_net_flow"].min()), abs(flow["avg_daily_net_flow"].max()), 1)
    map_fig = px.scatter_map(
        flow, lat="lat", lon="lng", color="avg_daily_net_flow",
        size=flow["avg_daily_departures"].clip(lower=1), size_max=14,
        color_continuous_scale="RdBu", range_color=(-lim, lim),
        hover_name="station",
        hover_data={"avg_daily_net_flow": True, "avg_daily_departures": True,
                    "avg_daily_arrivals": True, "lat": False, "lng": False},
        zoom=11, height=560, map_style="carto-positron",
        labels={"avg_daily_net_flow": "Net flow / day"})
    figs.append(("Station imbalance map (red = loses bikes, blue = fills up)", map_fig))

    mvc = _t("member_vs_casual")
    figs.append(("Members vs. casual riders", px.bar(
        mvc.melt(id_vars="member_casual",
                 value_vars=["median_duration_min", "pct_weekend", "pct_round_trip", "pct_ebike"]),
        x="variable", y="value", color="member_casual", barmode="group",
        color_discrete_map=RIDER_COLORS, labels={"variable": "", "value": "", "member_casual": ""})))

    daily = _t("daily_rides_weather").dropna(subset=["tavg_f"])
    daily["rain"] = daily["precip_in"].apply(lambda p: "Rain >= 0.1 in" if p >= 0.1 else "Dry / trace")
    figs.append(("Daily rides vs. temperature", px.scatter(
        daily, x="tavg_f", y="rides", color="rain", hover_data=["ride_date", "precip_in"],
        color_discrete_map={"Dry / trace": BLUE, "Rain >= 0.1 in": ORANGE},
        labels={"tavg_f": "Avg temperature (°F)", "rides": "Rides per day", "rain": ""})))

    routes = _t("top_routes").head(10)
    routes["route"] = routes["start_station_name"] + " → " + routes["end_station_name"]
    figs.append(("Top 10 routes", px.bar(
        routes.iloc[::-1], x="rides", y="route", orientation="h",
        color_discrete_sequence=[BLUE], labels={"route": "", "rides": "Rides"})))

    parts = []
    for i, (title, fig) in enumerate(figs):
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), template="plotly_white",
                          legend=dict(orientation="h", y=1.08))
        body = fig.to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False)
        wide = " wide" if "map" in title.lower() else ""
        parts.append(f'<section class="card{wide}"><h2>{html.escape(title)}</h2>{body}</section>')

    tiles_html = "".join(
        f'<div class="tile"><div class="label">{html.escape(l)}</div><div class="value">{html.escape(v)}</div></div>'
        for l, v in tiles)

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NYC Citi Bike Demand Dashboard</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }}
  header {{ padding: 24px 32px 8px; }}
  h1 {{ margin: 0 0 4px; font-size: 26px; }}
  header p {{ margin: 0; color: #475569; }}
  .tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; padding: 16px 32px; }}
  .tile {{ background: white; border-radius: 10px; padding: 14px 16px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .label {{ font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: .04em; }}
  .value {{ font-size: 24px; font-weight: 700; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(480px, 1fr)); gap: 16px; padding: 0 32px 32px; }}
  .card {{ background: white; border-radius: 10px; padding: 12px 16px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .card.wide {{ grid-column: 1 / -1; }}
  .card h2 {{ font-size: 15px; margin: 4px 0 8px; }}
  footer {{ padding: 0 32px 24px; color: #64748b; font-size: 12px; }}
</style></head>
<body>
<header><h1>NYC Citi Bike Demand &amp; Station Imbalance</h1>
<p>{int(kpi.days_covered)} days of trips · Data: Citi Bike System Data, NOAA (Central Park)</p></header>
<div class="tiles">{tiles_html}</div>
<div class="grid">{''.join(parts)}</div>
<footer>Built with Python, DuckDB and Plotly.</footer>
</body></html>"""
    out = config.OUTPUT_DIR / "dashboard.html"
    out.write_text(page, encoding="utf-8")
    print(f"[visualize] dashboard -> {out}")


def run() -> None:
    plot_hourly_demand()
    plot_heatmap()
    plot_station_imbalance()
    plot_member_vs_casual()
    plot_weather()
    plot_ebike()
    print(f"[visualize] charts -> {config.FIGURES_DIR}")
    build_dashboard()
