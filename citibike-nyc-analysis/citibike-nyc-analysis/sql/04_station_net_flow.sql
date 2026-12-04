-- Q2. Station imbalance: average daily net flow per station
-- net_flow = arrivals - departures. Negative = the station loses bikes
-- (needs restocking); positive = it fills up (needs bikes removed).
WITH departures AS (
    SELECT start_station_name AS station, ride_date, COUNT(*) AS departures
    FROM trips GROUP BY ALL
),
arrivals AS (
    SELECT end_station_name AS station, ride_date, COUNT(*) AS arrivals
    FROM trips GROUP BY ALL
),
daily AS (
    SELECT
        COALESCE(d.station, a.station)     AS station,
        COALESCE(d.ride_date, a.ride_date) AS ride_date,
        COALESCE(d.departures, 0)          AS departures,
        COALESCE(a.arrivals, 0)            AS arrivals
    FROM departures d
    FULL OUTER JOIN arrivals a
      ON d.station = a.station AND d.ride_date = a.ride_date
),
coords AS (
    SELECT start_station_name AS station,
           MEDIAN(start_lat) AS lat, MEDIAN(start_lng) AS lng
    FROM trips GROUP BY ALL
)
SELECT
    daily.station,
    c.lat,
    c.lng,
    COUNT(*)                                   AS active_days,
    ROUND(AVG(departures), 1)                  AS avg_daily_departures,
    ROUND(AVG(arrivals), 1)                    AS avg_daily_arrivals,
    ROUND(AVG(arrivals - departures), 1)       AS avg_daily_net_flow,
    -- rank stations from biggest loser (1) upward
    RANK() OVER (ORDER BY AVG(arrivals - departures)) AS loss_rank
FROM daily
LEFT JOIN coords c USING (station)
GROUP BY daily.station, c.lat, c.lng
HAVING COUNT(*) >= {min_station_days}
ORDER BY avg_daily_net_flow;
