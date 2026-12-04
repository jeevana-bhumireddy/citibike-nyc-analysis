"""Generate a small SYNTHETIC dataset in the real Citi Bike file format.

This is only for testing the pipeline before downloading real data (or in CI).
The numbers it produces are made up. Never report them as findings.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

RNG = np.random.default_rng(42)

# (area, lat, lng, kind): "home" stations send riders out in the morning,
# "work" stations receive them, "park" stations attract leisure rides.
AREAS = [
    ("Upper West Side", 40.787, -73.975, "home"), ("Upper East Side", 40.773, -73.957, "home"),
    ("Harlem", 40.811, -73.946, "home"), ("Williamsburg", 40.714, -73.957, "home"),
    ("Park Slope", 40.672, -73.978, "home"), ("Astoria", 40.764, -73.923, "home"),
    ("Midtown", 40.754, -73.984, "work"), ("Financial District", 40.707, -74.011, "work"),
    ("Flatiron", 40.741, -73.990, "work"), ("Hudson Yards", 40.754, -74.001, "work"),
    ("Central Park South", 40.766, -73.976, "park"), ("Brooklyn Bridge Park", 40.700, -73.997, "park"),
]


def _stations(per_area: int = 5) -> pd.DataFrame:
    rows = []
    for area, lat, lng, kind in AREAS:
        for i in range(per_area):
            rows.append({
                "name": f"Sample {area} {i + 1}", "id": f"S{len(rows):04d}",
                "lat": lat + RNG.normal(0, 0.004), "lng": lng + RNG.normal(0, 0.004), "kind": kind,
            })
    return pd.DataFrame(rows)


def _weather(dates: pd.DatetimeIndex) -> pd.DataFrame:
    month_temp = {1: 36, 6: 76, 7: 82}
    tavg = np.array([month_temp.get(d.month, 60) for d in dates]) + RNG.normal(0, 5, len(dates))
    rain = RNG.random(len(dates)) < 0.3
    prcp = np.where(rain, RNG.gamma(1.2, 0.3, len(dates)), 0).round(2)
    return pd.DataFrame({
        "STATION": config.NOAA_STATION, "DATE": dates.strftime("%Y-%m-%d"),
        "AWND": RNG.normal(9, 3, len(dates)).round(1), "PRCP": prcp, "SNOW": 0.0,
        "TMAX": (tavg + 7).round(0), "TMIN": (tavg - 7).round(0),
    })


def generate(months: tuple[str, ...] = ("202501", "202506"), base_rides_per_day: int = 1500) -> None:
    config.SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    st = _stations()
    homes, works, parks = (st[st.kind == k].index.values for k in ("home", "work", "park"))

    dates = pd.DatetimeIndex([])
    for ym in months:
        start = pd.Timestamp(f"{ym[:4]}-{ym[4:]}-01")
        dates = dates.append(pd.date_range(start, start + pd.offsets.MonthEnd(0), freq="D"))
    weather = _weather(dates)
    weather.to_csv(config.SAMPLE_DIR / "central_park_daily.csv", index=False)

    frames = []
    for d, w in zip(dates, weather.itertuples()):
        weekend = bool(d.dayofweek >= 5)
        tavg = (w.TMAX + w.TMIN) / 2
        n = base_rides_per_day * (0.4 + tavg / 100) * (1 - min(w.PRCP, 1) * 0.6) * (0.85 if weekend else 1)
        n = int(RNG.poisson(max(n, 50)))

        if weekend:
            hours = RNG.normal(14, 3.5, n)
        else:
            mix = RNG.random(n)
            hours = np.where(mix < 0.35, RNG.normal(8.3, 1.0, n),
                     np.where(mix < 0.7, RNG.normal(17.8, 1.2, n), RNG.uniform(6, 23, n)))
        hours = np.clip(hours, 0, 23.99)
        member = RNG.random(n) < (0.6 if weekend else 0.8)

        start_idx = RNG.choice(st.index, n)
        end_idx = RNG.choice(st.index, n)
        am = (hours >= 7) & (hours < 10) & (not weekend)
        pm = (hours >= 16) & (hours < 19) & (not weekend)
        start_idx[am] = RNG.choice(homes, am.sum()); end_idx[am] = RNG.choice(works, am.sum())
        start_idx[pm] = RNG.choice(works, pm.sum()); end_idx[pm] = RNG.choice(homes, pm.sum())
        leisure = ~member & (RNG.random(n) < 0.4)
        end_idx[leisure] = RNG.choice(parks, leisure.sum())

        started = d + pd.to_timedelta(hours * 3600, unit="s")
        dur_min = np.where(member, RNG.lognormal(2.3, 0.5, n), RNG.lognormal(2.9, 0.6, n))
        s, e = st.loc[start_idx].reset_index(drop=True), st.loc[end_idx].reset_index(drop=True)
        frames.append(pd.DataFrame({
            "ride_id": [f"{d:%Y%m%d}{i:06d}{RNG.integers(1e6):06d}" for i in range(n)],
            "rideable_type": np.where(RNG.random(n) < (0.55 if d.month >= 6 else 0.45), "electric_bike", "classic_bike"),
            "started_at": started.strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3],
            "ended_at": (started + pd.to_timedelta(dur_min * 60, unit="s")).strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3],
            "start_station_name": s["name"], "start_station_id": s["id"],
            "end_station_name": e["name"], "end_station_id": e["id"],
            "start_lat": s["lat"].round(6), "start_lng": s["lng"].round(6),
            "end_lat": e["lat"].round(6), "end_lng": e["lng"].round(6),
            "member_casual": np.where(member, "member", "casual"),
        }))

    trips = pd.concat(frames, ignore_index=True)

    # Inject realistic dirt so the cleaning steps have something to remove
    k = max(len(trips) // 200, 5)
    dirty = trips.sample(k * 4, random_state=1).index
    a, b, c, dd = np.array_split(dirty, 4)
    trips.loc[a, "ended_at"] = trips.loc[a, "started_at"]                 # 0-second rides
    trips.loc[b, "end_station_name"] = ""                                  # missing end station
    trips.loc[c, "ended_at"] = "2099-01-01 00:00:00.000"                  # absurd duration
    trips = pd.concat([trips, trips.loc[dd]], ignore_index=True)           # duplicate ride_ids

    out = config.SAMPLE_DIR / "sample-citibike-tripdata.csv"
    trips.to_csv(out, index=False)
    print(f"[sample] wrote {len(trips):,} synthetic trips to {out}")
