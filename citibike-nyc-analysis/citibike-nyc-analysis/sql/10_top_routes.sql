-- Q6. Most popular station-to-station routes (excluding round trips)
SELECT
    start_station_name,
    end_station_name,
    COUNT(*)                                                          AS rides,
    ROUND(MEDIAN(duration_min), 1)                                    AS median_duration_min,
    ROUND(100.0 * AVG(CASE WHEN member_casual = 'member' THEN 1 ELSE 0 END), 1) AS pct_member
FROM trips
WHERE NOT is_round_trip
GROUP BY start_station_name, end_station_name
ORDER BY rides DESC
LIMIT 20;
