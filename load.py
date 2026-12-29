import os

import psycopg

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS delays (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    occurred_at TIMESTAMP NOT NULL,
    station TEXT NOT NULL,
    line TEXT NOT NULL,
    direction TEXT,
    code TEXT NOT NULL,
    cause TEXT NOT NULL,
    delay_minutes INTEGER NOT NULL,
    gap_minutes INTEGER NOT NULL
)
"""

COPY_DELAYS = """
COPY delays (occurred_at, station, line, direction, code, cause, delay_minutes, gap_minutes)
FROM STDIN WITH (FORMAT csv, HEADER)
"""


def load():
    with psycopg.connect(os.environ["TRANSIT_DB_URL"]) as db:
        db.execute(CREATE_TABLE)
        db.execute("TRUNCATE delays")

        with open("data/clean.csv") as file:
            with db.cursor().copy(COPY_DELAYS) as copy:
                while chunk := file.read(65536):
                    copy.write(chunk)

        count = db.execute("SELECT count(*) FROM delays").fetchone()[0]
        print("Rows loaded:", count)


if __name__ == "__main__":
    load()