from pathlib import Path

import pandas as pd

from session import load_csv

DATA = Path(__file__).resolve().parents[1] / "data"


def test_load_comma_csv():
    original, current = load_csv(DATA / "01_comma.csv")
    assert original is not None
    assert current.shape == (4, 5)
    assert list(current.columns) == [
        "ocean_proximity",
        "housing_median_age",
        "total_rooms",
        "median_income",
        "median_house_value",
    ]


def test_load_semicolon_csv():
    original, current = load_csv(DATA / "02_semicolon.csv")
    assert current is not None
    assert current.shape == (4, 5)


def test_comma_and_semicolon_same_values():
    _, a = load_csv(DATA / "01_comma.csv")
    _, b = load_csv(DATA / "02_semicolon.csv")
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b.reset_index(drop=True))


def test_load_keeps_raw_and_working_copies_separate():
    original, current = load_csv(DATA / "04_duplicates.csv")
    current.iloc[0, 0] = "CHANGED"
    assert original.iloc[0, 0] != "CHANGED"


def test_bad_row_returns_none():
    original, current = load_csv(DATA / "08_bad_row.csv")
    assert original is None
    assert current is None


def test_empty_file_returns_none():
    original, current = load_csv(DATA / "10_empty.csv")
    assert original is None
    assert current is None


def test_header_only_returns_none():
    original, current = load_csv(DATA / "11_header_only.csv")
    assert original is None
    assert current is None


def test_windows1250_without_utf8_handling():
    # File is cp1250; default load may fail depending on environment.
    # Function must not crash the process: either loads or returns None.
    original, current = load_csv(DATA / "09_windows1250.csv")
    assert (original is None and current is None) or (original is not None and current is not None)
