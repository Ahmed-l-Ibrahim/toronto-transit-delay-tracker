import os
from pathlib import Path

import psycopg

DELAYS = """
SELECT
    occurred_at::date AS day,
    extract(hour FROM occurred_at)::int AS hour,
    station,
    line,
    cause,
    delay_minutes
FROM delays
WHERE delay_minutes > 0
"""

DAILY = """
SELECT
    weather.day,
    weather.snow_cm,
    CASE
        WHEN snow_cm = 0 THEN '1. No snow'
        WHEN snow_cm < 5 THEN '2. Under 5 cm'
        ELSE '3. 5 cm or more'
    END AS snow,
    CASE
        WHEN extract(month FROM weather.day) IN (12, 1, 2, 3) THEN 'Winter'
        ELSE 'Rest of year'
    END AS season,
    coalesce(sum(delays.delay_minutes), 0) AS minutes
FROM weather
LEFT JOIN delays ON delays.occurred_at::date = weather.day
GROUP BY weather.day, weather.snow_cm
"""

TABLES = {"ttc_delays.csv": DELAYS, "ttc_daily.csv": DAILY}


def export():
    Path("data").mkdir(exist_ok=True)
    with psycopg.connect(os.environ["TRANSIT_DB_URL"]) as db:
        for name, query in TABLES.items():
            with open(f"data/{name}", "wb") as file:
                with db.cursor().copy(f"COPY ({query}) TO STDOUT WITH (FORMAT csv, HEADER)") as copy:
                    for block in copy:
                        file.write(block)
            print("Exported", name)


if __name__ == "__main__":
    export()