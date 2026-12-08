from pathlib import Path

import pandas as pd

from session import get_columns_types, load_csv

DATA = Path(__file__).resolve().parents[1] / "data"


def test_get_columns_types_pairs():
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    types = get_columns_types(df)
    assert types[0][0] == "a"
    assert types[1][0] == "b"
    assert len(types) == 2


def test_missing_profile_counts():
    _, df = load_csv(DATA / "03_missing.csv")
    assert df.shape == (5, 5)
    missing = df.isna().sum()
    assert int(missing["ocean_proximity"]) == 1
    assert int(missing["housing_median_age"]) == 1
    assert int(missing["total_rooms"]) == 0
    assert int(missing["median_income"]) == 1
    assert int(missing["median_house_value"]) == 1
    assert int(missing.sum()) == 4


def test_missing_percent():
    _, df = load_csv(DATA / "03_missing.csv")
    pct = (df.isna().sum() / df.shape[0]) * 100
    assert float(pct["median_income"]) == 20.0


def test_duplicate_count():
    _, df = load_csv(DATA / "04_duplicates.csv")
    assert int(df.duplicated().sum()) == 1


def test_nunique_on_constant_file():
    _, df = load_csv(DATA / "07_constant_and_text.csv")
    assert int(df["ocean_proximity"].nunique()) == 1
    assert int(df["median_income"].nunique()) == 1
    assert int(df["notes"].nunique()) == 3


def test_describe_has_expected_stats():
    _, df = load_csv(DATA / "01_comma.csv")
    stats = df.describe()
    for name in ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]:
        assert name in stats.index
