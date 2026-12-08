from pathlib import Path

import pandas as pd

from session import (
    drop_exact_duplicates,
    drop_missing_rows,
    fill_missing,
    load_csv,
    remove_out_of_range,
    remove_outliers_iqr,
    reset_to_original,
)

DATA = Path(__file__).resolve().parents[1] / "data"


def test_drop_exact_duplicates_only_full_copies():
    _, df = load_csv(DATA / "04_duplicates.csv")
    log = []
    cleaned = drop_exact_duplicates(df, log)
    assert len(cleaned) == 4
    assert any(r["median_income"] == 5.1 for _, r in cleaned.iterrows())
    assert len(log) == 1
    assert "Removed exact duplicates: 1" in log[0]


def test_drop_missing_rows():
    _, df = load_csv(DATA / "03_missing.csv")
    log = []
    cleaned = drop_missing_rows(df, log)
    assert len(cleaned) == 2
    assert cleaned.isna().sum().sum() == 0


def test_fill_missing_median_and_mode():
    _, df = load_csv(DATA / "03_missing.csv")
    log = []
    cleaned = fill_missing(df, log)
    assert len(cleaned) == 5
    assert cleaned.isna().sum().sum() == 0
    assert cleaned.loc[1, "ocean_proximity"] == "INLAND"
    assert float(cleaned["housing_median_age"].isna().sum()) == 0


def test_remove_out_of_range():
    _, df = load_csv(DATA / "05_out_of_range.csv")
    log = []
    cleaned = remove_out_of_range(df, "housing_median_age", 1, 52, log)
    assert len(cleaned) == 3
    assert cleaned["housing_median_age"].between(1, 52).all()


def test_remove_outliers_iqr():
    _, df = load_csv(DATA / "06_outliers.csv")
    log = []
    cleaned = remove_outliers_iqr(df, "median_income", log)
    assert len(cleaned) == 8
    assert 100 not in cleaned["median_income"].tolist()


def test_reset_to_original():
    original, df = load_csv(DATA / "04_duplicates.csv")
    log = []
    df = drop_exact_duplicates(df, log)
    assert len(df) == 4
    df = reset_to_original(original, log)
    assert len(df) == 5
    assert "Reset to raw data" in log[-1]


def test_fill_does_not_change_unrelated_when_no_missing():
    _, df = load_csv(DATA / "01_comma.csv")
    log = []
    before = df.copy()
    after = fill_missing(df, log)
    pd.testing.assert_frame_equal(before, after)


def test_cleaning_pipeline_on_mixed():
    _, df = load_csv(DATA / "12_mixed.csv")
    log = []
    df = drop_exact_duplicates(df, log)
    df = drop_missing_rows(df, log)
    df = remove_out_of_range(df, "housing_median_age", 1, 52, log)
    df = remove_outliers_iqr(df, "median_income", log)
    assert len(df) == 5
    assert df.isna().sum().sum() == 0
    assert len(log) == 4
