SELECT
    extract(hour FROM occurred_at) AS hour,
    count(*) AS delays,
    sum(delay_minutes) AS total_minutes
FROM delays
WHERE delay_minutes > 0
  AND extract(isodow FROM occurred_at) < 6
GROUP BY hour
ORDER BY total_minutes DESC
LIMIT 6;