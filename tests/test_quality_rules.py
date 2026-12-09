from pathlib import Path

import pandas as pd

from session import find_out_of_range, find_outliers_iqr, load_csv

DATA = Path(__file__).resolve().parents[1] / "data"


def test_find_out_of_range_age():
    _, df = load_csv(DATA / "05_out_of_range.csv")
    before = df.copy()
    bad = find_out_of_range(df, "housing_median_age", 1, 52)
    assert len(bad) == 2
    assert set(bad["housing_median_age"].tolist()) == {0, 99}
    pd.testing.assert_frame_equal(df, before)


def test_find_out_of_range_rooms():
    _, df = load_csv(DATA / "05_out_of_range.csv")
    bad = find_out_of_range(df, "total_rooms", 1, 10**9)
    assert len(bad) == 1
    assert int(bad.iloc[0]["total_rooms"]) == -10


def test_find_out_of_range_keeps_boundary():
    _, df = load_csv(DATA / "05_out_of_range.csv")
    bad = find_out_of_range(df, "housing_median_age", 1, 52)
    assert 52 not in bad["housing_median_age"].tolist()


def test_find_outliers_income():
    _, df = load_csv(DATA / "06_outliers.csv")
    before = len(df)
    bad = find_outliers_iqr(df, "median_income")
    assert len(bad) == 1
    assert int(bad.iloc[0]["median_income"]) == 100
    assert len(df) == before


def test_find_outliers_iqr_zero_returns_empty():
    df = pd.DataFrame({"x": [3, 3, 3, 3]})
    bad = find_outliers_iqr(df, "x")
    assert len(bad) == 0


def test_mixed_file_age_and_income_outliers():
    _, df = load_csv(DATA / "12_mixed.csv")
    age_bad = find_out_of_range(df, "housing_median_age", 1, 52)
    assert len(age_bad) == 1
    assert int(age_bad.iloc[0]["housing_median_age"]) == 120

    income_bad = find_outliers_iqr(df, "median_income")
    assert len(income_bad) == 1
    assert float(income_bad.iloc[0]["median_income"]) == 80.0


def test_find_out_of_range_rejects_text_column():
    import pytest

    _, df = load_csv(DATA / "01_comma.csv")
    with pytest.raises(ValueError, match="must be numeric"):
        find_out_of_range(df, "ocean_proximity", 1, 52)
