from pathlib import Path

import pytest
from matplotlib.figure import Figure

from plots import make_bar, make_boxplot, make_correlation, make_histogram, make_plot, make_scatter
from session import load_csv

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def sample_df():
    _, df = load_csv(DATA / "01_comma.csv")
    return df


def test_histogram_returns_figure(sample_df):
    fig = make_histogram(sample_df, "median_income")
    assert isinstance(fig, Figure)


def test_scatter_returns_figure(sample_df):
    fig = make_scatter(sample_df, "median_income", "median_house_value")
    assert isinstance(fig, Figure)


def test_boxplot_returns_figure(sample_df):
    fig = make_boxplot(sample_df, "housing_median_age")
    assert isinstance(fig, Figure)


def test_bar_returns_figure(sample_df):
    fig = make_bar(sample_df, "ocean_proximity", "median_house_value")
    assert isinstance(fig, Figure)


def test_correlation_returns_figure(sample_df):
    fig = make_correlation(sample_df)
    assert isinstance(fig, Figure)


def test_histogram_rejects_text_column():
    _, df = load_csv(DATA / "07_constant_and_text.csv")
    with pytest.raises(ValueError, match="numeric"):
        make_histogram(df, "notes")


def test_scatter_rejects_missing_second_numeric():
    _, df = load_csv(DATA / "07_constant_and_text.csv")
    with pytest.raises(ValueError):
        make_scatter(df, "median_income", "notes")


def test_bar_rejects_numeric_as_category(sample_df):
    with pytest.raises(ValueError, match="categorical|text"):
        make_bar(sample_df, "median_income", "median_house_value")


def test_make_plot_dispatcher_histogram(sample_df):
    fig = make_plot(sample_df, "histogram", column="total_rooms")
    assert isinstance(fig, Figure)


def test_make_plot_dispatcher_scatter(sample_df):
    fig = make_plot(
        sample_df,
        "scatter",
        column="median_income",
        column2="median_house_value",
    )
    assert isinstance(fig, Figure)


def test_make_plot_dispatcher_bar(sample_df):
    fig = make_plot(
        sample_df,
        "bar",
        column="ocean_proximity",
        column2="median_house_value",
    )
    assert isinstance(fig, Figure)


def test_make_plot_unknown_kind(sample_df):
    with pytest.raises(ValueError, match="Unknown kind"):
        make_plot(sample_df, "pie")


def test_make_plot_histogram_needs_column(sample_df):
    with pytest.raises(ValueError, match="histogram needs column"):
        make_plot(sample_df, "histogram")


def test_correlation_needs_two_numeric_columns():
    import pandas as pd

    df = pd.DataFrame({"a": [1, 2, 3]})
    with pytest.raises(ValueError, match="at least 2"):
        make_correlation(df)


def test_save_figure_writes_png(tmp_path, sample_df):
    from plots import save_figure

    fig = make_histogram(sample_df, "median_income")
    path = tmp_path / "hist.png"
    save_figure(fig, str(path))
    assert path.exists()
    assert path.stat().st_size > 0
