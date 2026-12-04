-- Q5. Is e-bike use growing, and for what kind of trips?
SELECT
    year_month,
    member_casual,
    COUNT(*)                                                               AS rides,
    ROUND(100.0 * AVG(CASE WHEN rideable_type = 'electric_bike' THEN 1 ELSE 0 END), 1) AS pct_ebike,
    ROUND(AVG(CASE WHEN rideable_type = 'electric_bike' THEN distance_km END), 2) AS avg_ebike_km,
    ROUND(AVG(CASE WHEN rideable_type <> 'electric_bike' THEN distance_km END), 2) AS avg_classic_km
FROM trips
GROUP BY year_month, member_casual
ORDER BY year_month, member_casual;
