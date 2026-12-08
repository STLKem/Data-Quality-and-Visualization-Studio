from pathlib import Path

import pandas as pd

from session import drop_exact_duplicates, load_csv, save_audit_log, save_cleaned

DATA = Path(__file__).resolve().parents[1] / "data"


def test_save_cleaned_can_be_reloaded(tmp_path):
    _, df = load_csv(DATA / "04_duplicates.csv")
    log = []
    df = drop_exact_duplicates(df, log)

    out = tmp_path / "cleaned_test.csv"
    save_cleaned(df, str(out))

    reloaded = pd.read_csv(out)
    assert reloaded.shape == df.shape
    assert list(reloaded.columns) == list(df.columns)


def test_save_audit_log_writes_lines(tmp_path):
    log = ["Removed exact duplicates: 1. Before 5, after 4"]
    out = tmp_path / "audit_test.txt"
    save_audit_log(log, str(out))

    text = out.read_text(encoding="utf-8")
    assert "1. Removed exact duplicates: 1" in text


def test_save_empty_audit_log(tmp_path):
    out = tmp_path / "empty_audit.txt"
    save_audit_log([], str(out))
    assert "(empty)" in out.read_text(encoding="utf-8")


def test_roundtrip_mixed_clean(tmp_path):
    from session import drop_missing_rows, remove_out_of_range, remove_outliers_iqr

    _, df = load_csv(DATA / "12_mixed.csv")
    log = []
    df = drop_exact_duplicates(df, log)
    df = drop_missing_rows(df, log)
    df = remove_out_of_range(df, "housing_median_age", 1, 52, log)
    df = remove_outliers_iqr(df, "median_income", log)

    path = tmp_path / "mixed_cleaned.csv"
    save_cleaned(df, str(path))
    again = pd.read_csv(path)
    assert len(again) == 5
    assert again.isna().sum().sum() == 0
