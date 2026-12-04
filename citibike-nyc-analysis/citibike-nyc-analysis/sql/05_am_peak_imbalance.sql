-- Q2b. Weekday morning rush (7-10 AM): which stations empty out fastest?
-- This is when rebalancing trucks matter most.
WITH am AS (
    SELECT * FROM trips
    WHERE NOT is_weekend AND start_hour BETWEEN 7 AND 9
),
dep AS (SELECT start_station_name AS station, COUNT(*) AS departures FROM am GROUP BY ALL),
arr AS (SELECT end_station_name   AS station, COUNT(*) AS arrivals   FROM am GROUP BY ALL),
n AS   (SELECT COUNT(DISTINCT ride_date) AS weekdays FROM am)
SELECT
    COALESCE(dep.station, arr.station)                                   AS station,
    ROUND(COALESCE(dep.departures, 0) * 1.0 / n.weekdays, 1)             AS avg_am_departures,
    ROUND(COALESCE(arr.arrivals, 0)   * 1.0 / n.weekdays, 1)             AS avg_am_arrivals,
    ROUND((COALESCE(arr.arrivals, 0) - COALESCE(dep.departures, 0)) * 1.0 / n.weekdays, 1)
                                                                         AS avg_am_net_flow
FROM dep
FULL OUTER JOIN arr ON dep.station = arr.station
CROSS JOIN n
ORDER BY avg_am_net_flow
LIMIT 20;
