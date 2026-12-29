SELECT
    cause,
    count(*) AS delays,
    sum(delay_minutes) AS total_minutes,
    round(100.0 * sum(delay_minutes) / sum(sum(delay_minutes)) OVER (), 1) AS percent_of_all
FROM delays
WHERE delay_minutes > 0
GROUP BY cause
ORDER BY total_minutes DESC
LIMIT 10;