import re

import pandas as pd

from stations import STATIONS

LONGEST_FIRST = sorted(STATIONS, key=len, reverse=True)

NOT_A_STATION = re.compile(
    r"YARD|CARHOUSE|WYE|SUBWAY|^LINE|^BLOOR[ /-]+DANFORTH|^YONGE[ /-]+UNIV"
)

LINES = {
    "Line 1": re.compile(r"YU|YONGE|LINE ?1"),
    "Line 2": re.compile(r"BD|BLOOR|LINE ?2|1/2"),
    "Line 4": re.compile(r"SHP|SHEPPARD|LINE ?4"),
}


def clean_station(text):
    name = str(text).upper().replace("ST.", "ST").strip()
    if NOT_A_STATION.search(name):
        return "Unknown"
    for start in LONGEST_FIRST:
        next_letter = name[len(start):len(start) + 1]
        if name.startswith(start) and not next_letter.isalpha():
            return STATIONS[start]
    return "Unknown"


def clean_line(text):
    name = str(text).upper()
    found = [line for line, pattern in LINES.items() if pattern.search(name)]
    if len(found) == 1:
        return found[0]
    return "Multiple" if found else "Unknown"


def clean(delays, codes):
    delays = delays.drop(columns="_id").drop_duplicates()
    causes = codes.drop_duplicates("CODE").set_index("CODE")["DESCRIPTION"]

    return pd.DataFrame({
        "occurred_at": pd.to_datetime(delays["Date"] + " " + delays["Time"]),
        "station": delays["Station"].map(clean_station),
        "line": delays["Line"].map(clean_line),
        "direction": delays["Bound"].where(delays["Bound"].isin(list("NSEW"))),
        "code": delays["Code"],
        "cause": delays["Code"].map(causes).fillna("Unknown"),
        "delay_minutes": delays["Min Delay"],
        "gap_minutes": delays["Min Gap"],
    })


if __name__ == "__main__":
    raw = pd.read_csv("data/delays.csv")
    codes = pd.read_csv("data/codes.csv")

    cleaned = clean(raw, codes)
    cleaned.to_csv("data/clean.csv", index=False)

    print("Rows before:", len(raw))
    print("Rows after:", len(cleaned))
    print("Station names before:", raw["Station"].nunique())
    print("Station names after:", cleaned["station"].nunique())
    print(f"Unknown station: {(cleaned['station'] == 'Unknown').mean():.1%}")
    print(f"Unknown cause: {(cleaned['cause'] == 'Unknown').mean():.1%}")
    print(cleaned["line"].value_counts())