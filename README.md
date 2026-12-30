# Toronto Transit Delay Tracker

![Tests](https://github.com/Ahmed-l-Ibrahim/toronto-transit-delay-tracker/actions/workflows/tests.yml/badge.svg)

A data pipeline that combines 53,000 TTC subway delay records with daily weather to find out what really slows down the subway.

![Dashboard of TTC delays by station, snow, cause and hour](dashboard.png)

## What I found

- **Heavy snow nearly doubles delays.** On winter days with 5 cm of snow or more, the median day had 349 minutes of delays, compared to 186 on dry winter days.
- **Light snow barely matters.** Under 5 cm, the median day was only 9% worse than a dry winter day.
- **Disorderly patrons cost the most time** of any single cause, at 9.8% of all delay minutes.
- **5 AM is the worst weekday hour.** There are fewer delays than at 5 PM, but they last about twice as long.
- **Two out of three records have a 0 minute delay,** so counting rows would badly overstate the problem.

## How it works

| Step | File | What it does |
|---|---|---|
| 1 | `download.py` | Gets the latest delays from the City of Toronto |
| 2 | `clean.py` | Turns 1,298 station spellings into 70 stations, removes copies and fixes broken text |
| 3 | `load.py` | Loads the data into PostgreSQL |
| 4 | `weather.py` | Adds temperature, rain and snow for each day |

`pipeline.py` runs all four. GitHub Actions rebuilds everything from scratch every Monday and shows the results of each query in `sql/`.

## Checking my own answer

At first, light snow looked 21% worse than no snow. But snow only falls in winter, so I compared winter days with other winter days, and most of that difference went away. The effect of heavy snow stayed.

## Limits

- Only 8 winter days had 5 cm of snow or more, so the size of that effect could change with more data.
- About 4.5% of records don't name a clear station. They are marked "Unknown" instead of guessed.
- The weather is an estimate for downtown Toronto, not a reading at each station.

## Run it

You need Python and PostgreSQL.

```bash
pip install -r requirements.txt
export TRANSIT_DB_URL=postgresql://user:password@localhost/transit
python3 pipeline.py
psql "$TRANSIT_DB_URL" -f sql/snow_effect_winter_only.sql
```

Run the tests with `python3 -m pytest`.

## Data

- Delays: [TTC Subway Delay Data](https://open.toronto.ca/dataset/ttc-subway-delay-data/). Contains information licensed under the Open Government Licence - Toronto.
- Weather: [Open-Meteo.com](https://open-meteo.com/), CC BY 4.0.