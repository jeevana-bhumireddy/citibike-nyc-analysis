-- Q1. What are the busiest hours on weekdays vs. weekends?
-- Average rides per hour of day, so weekday and weekend lines are comparable
-- even though there are more weekdays than weekend days.
WITH per_day_hour AS (
    SELECT ride_date, is_weekend, start_hour, COUNT(*) AS rides
    FROM trips
    GROUP BY ride_date, is_weekend, start_hour
),
day_counts AS (
    SELECT is_weekend, COUNT(DISTINCT ride_date) AS n_days
    FROM trips
    GROUP BY is_weekend
)
SELECT
    CASE WHEN p.is_weekend THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    p.start_hour,
    ROUND(SUM(p.rides) * 1.0 / d.n_days, 1)                    AS avg_rides
FROM per_day_hour p
JOIN day_counts d USING (is_weekend)
GROUP BY day_type, p.start_hour, d.n_days
ORDER BY day_type, p.start_hour;
