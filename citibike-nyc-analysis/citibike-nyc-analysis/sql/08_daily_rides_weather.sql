-- Q4b. Daily rides with weather, for scatter plots (temperature vs rides)
SELECT
    t.ride_date,
    t.year_month,
    COUNT(*)                                                    AS rides,
    SUM(CASE WHEN member_casual = 'member' THEN 1 ELSE 0 END)   AS member_rides,
    SUM(CASE WHEN member_casual = 'casual' THEN 1 ELSE 0 END)   AS casual_rides,
    ANY_VALUE(t.is_weekend)                                     AS is_weekend,
    ANY_VALUE(w.precip_in)                                      AS precip_in,
    ANY_VALUE(w.tavg_f)                                         AS tavg_f,
    ANY_VALUE(w.tmax_f)                                         AS tmax_f
FROM trips t
LEFT JOIN weather w ON w.date = t.ride_date
GROUP BY t.ride_date, t.year_month
ORDER BY t.ride_date;
