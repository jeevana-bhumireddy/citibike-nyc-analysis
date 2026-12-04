-- Q0. Headline KPIs for the dashboard
SELECT
    COUNT(*)                                                    AS total_rides,
    COUNT(DISTINCT ride_date)                                   AS days_covered,
    ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT ride_date), 0)        AS avg_rides_per_day,
    ROUND(AVG(duration_min), 1)                                 AS avg_duration_min,
    ROUND(MEDIAN(duration_min), 1)                              AS median_duration_min,
    ROUND(100.0 * AVG(CASE WHEN member_casual = 'member' THEN 1 ELSE 0 END), 1) AS pct_member_rides,
    ROUND(100.0 * AVG(CASE WHEN rideable_type = 'electric_bike' THEN 1 ELSE 0 END), 1) AS pct_ebike_rides,
    COUNT(DISTINCT start_station_name)                          AS active_stations
FROM trips;
