-- Q1b. Heatmap: average rides by day of week x hour
WITH per_day_hour AS (
    SELECT ride_date, day_of_week, day_name, start_hour, COUNT(*) AS rides
    FROM trips
    GROUP BY ALL
),
n_days AS (
    SELECT day_of_week, COUNT(DISTINCT ride_date) AS n
    FROM trips
    GROUP BY day_of_week
)
SELECT
    p.day_of_week,
    p.day_name,
    p.start_hour,
    ROUND(SUM(p.rides) * 1.0 / n.n, 1) AS avg_rides
FROM per_day_hour p
JOIN n_days n USING (day_of_week)
GROUP BY p.day_of_week, p.day_name, p.start_hour, n.n
ORDER BY p.day_of_week, p.start_hour;
