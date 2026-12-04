-- Q4. How much does ridership drop on rainy or cold days?
-- Compared within each month so seasonality doesn't distort the rain effect.
WITH daily AS (
    SELECT ride_date, year_month, member_casual, COUNT(*) AS rides
    FROM trips GROUP BY ALL
)
SELECT
    d.year_month,
    d.member_casual,
    CASE
        WHEN w.precip_in = 0     THEN '1. Dry'
        WHEN w.precip_in < 0.25  THEN '2. Light rain (<0.25 in)'
        ELSE                          '3. Heavy rain (>=0.25 in)'
    END                               AS rain_bucket,
    COUNT(*)                          AS n_days,
    ROUND(AVG(d.rides), 0)            AS avg_daily_rides
FROM daily d
JOIN weather w ON w.date = d.ride_date
GROUP BY ALL
ORDER BY d.year_month, d.member_casual, rain_bucket;
