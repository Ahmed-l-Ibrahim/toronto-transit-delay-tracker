WITH daily AS (
    SELECT
        weather.day,
        weather.snow_cm,
        coalesce(sum(delays.delay_minutes), 0) AS minutes
    FROM weather
    LEFT JOIN delays ON delays.occurred_at::date = weather.day
    WHERE extract(month FROM weather.day) IN (12, 1, 2, 3)
    GROUP BY weather.day, weather.snow_cm
)
SELECT
    CASE
        WHEN snow_cm = 0 THEN '1. No snow'
        WHEN snow_cm < 5 THEN '2. Under 5 cm'
        ELSE '3. 5 cm or more'
    END AS snow,
    count(*) AS days,
    round(avg(minutes)) AS average_minutes,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY minutes) AS median_minutes
FROM daily
GROUP BY snow
ORDER BY snow;