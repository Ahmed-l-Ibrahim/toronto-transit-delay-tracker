import os

import psycopg
import requests

API = "https://archive-api.open-meteo.com/v1/archive"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS weather (
    day DATE PRIMARY KEY,
    min_temp_c REAL,
    max_temp_c REAL,
    precipitation_mm REAL,
    snow_cm REAL
)
"""

SAVE_DAY = """
INSERT INTO weather (day, min_temp_c, max_temp_c, precipitation_mm, snow_cm)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (day) DO UPDATE SET
    min_temp_c = EXCLUDED.min_temp_c,
    max_temp_c = EXCLUDED.max_temp_c,
    precipitation_mm = EXCLUDED.precipitation_mm,
    snow_cm = EXCLUDED.snow_cm
"""

COLUMNS = ["temperature_2m_min", "temperature_2m_max", "precipitation_sum", "snowfall_sum"]


def load_weather():
    with psycopg.connect(os.environ["TRANSIT_DB_URL"]) as db:
        first, last = db.execute(
            "SELECT min(occurred_at)::date, max(occurred_at)::date FROM delays"
        ).fetchone()

        response = requests.get(API, timeout=60, params={
            "latitude": 43.65,
            "longitude": -79.38,
            "start_date": first.isoformat(),
            "end_date": last.isoformat(),
            "daily": ",".join(COLUMNS),
            "timezone": "America/Toronto",
        })
        response.raise_for_status()
        daily = response.json()["daily"]

        rows = list(zip(daily["time"], *(daily[column] for column in COLUMNS)))
        db.execute(CREATE_TABLE)
        db.cursor().executemany(SAVE_DAY, rows)
        print("Days of weather saved:", len(rows))


if __name__ == "__main__":
    load_weather()