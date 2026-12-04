-- Q3. How do members and casual riders differ?
SELECT
    member_casual,
    COUNT(*)                                                         AS rides,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS pct_of_rides,
    ROUND(AVG(duration_min), 1)                                      AS avg_duration_min,
    ROUND(MEDIAN(duration_min), 1)                                   AS median_duration_min,
    ROUND(AVG(distance_km), 2)                                       AS avg_distance_km,
    ROUND(100.0 * AVG(CASE WHEN is_weekend THEN 1 ELSE 0 END), 1)    AS pct_weekend,
    ROUND(100.0 * AVG(CASE WHEN is_round_trip THEN 1 ELSE 0 END), 1) AS pct_round_trip,
    ROUND(100.0 * AVG(CASE WHEN rideable_type = 'electric_bike' THEN 1 ELSE 0 END), 1) AS pct_ebike
FROM trips
GROUP BY member_casual
ORDER BY rides DESC;
