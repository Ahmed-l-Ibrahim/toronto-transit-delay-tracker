import pandas as pd
import pytest

from clean import clean, clean_line, clean_station, fix_text


@pytest.mark.parametrize("raw, expected", [
    ("BAY STATION", "Bay"),
    ("BAYVIEW STATION - DEPA", "Bayview"),
    ("SHEPPARD WEST STATION", "Sheppard West"),
    ("ST. CLAIR STATION", "St Clair"),
    ("DUNDAS STATION", "TMU"),
    ("YONGE BD STATION", "Bloor-Yonge"),
    ("BLOOR DANFORTH SUBWAY", "Unknown"),
    ("GREENWOOD YARD", "Unknown"),
])
def test_clean_station(raw, expected):
    assert clean_station(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("YU", "Line 1"),
    ("LINE 2 - BLOOR DANFORT", "Line 2"),
    ("SHP", "Line 4"),
    ("YUS/ BD", "Multiple"),
    ("116 MORNINGSIDE", "Unknown"),
])
def test_clean_line(raw, expected):
    assert clean_line(raw) == expected


def test_broken_dash_is_fixed():
    broken = "WORK ZONES – TRACK".encode("utf-8").decode("latin-1")
    assert fix_text(broken) == "WORK ZONES - TRACK"


def test_copies_are_removed_and_storms_are_kept():
    row = {
        "Date": "2025-02-16", "Time": "05:00", "Day": "Sunday",
        "Station": "SHEPPARD WEST STATION", "Code": "MUWEA", "Min Delay": 900,
        "Min Gap": 0, "Bound": "N", "Line": "YU", "Vehicle": 0,
    }
    delays = pd.DataFrame([{"_id": 1, **row}, {"_id": 2, **row}])
    codes = pd.DataFrame({"_id": [1], "CODE": ["MUWEA"], "DESCRIPTION": ["WEATHER"]})

    result = clean(delays, codes)

    assert len(result) == 1
    assert result.iloc[0]["delay_minutes"] == 900
    assert result.iloc[0]["cause"] == "WEATHER"