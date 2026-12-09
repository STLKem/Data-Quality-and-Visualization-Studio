import mpl_setup  # noqa: F401  — before matplotlib

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.figure import Figure


def _require_numeric(df, column):
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found")
    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"Column '{column}' must be numeric")


def _require_text(df, column):
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found")
    if pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"Column '{column}' must be categorical/text")


def make_histogram(df, column):
    _require_numeric(df, column)
    data = pd.to_numeric(df[column], errors="coerce").dropna()
    if data.empty:
        raise ValueError(f"Column '{column}' has no numeric values")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(data, bins="auto", edgecolor="white")
    ax.set_title(f"Distribution: {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Count")
    fig.tight_layout()
    return fig


def make_scatter(df, x_column, y_column):
    _require_numeric(df, x_column)
    _require_numeric(df, y_column)

    data = df[[x_column, y_column]].apply(pd.to_numeric, errors="coerce").dropna()
    if data.empty:
        raise ValueError("No numeric pairs for scatter plot")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(data[x_column], data[y_column], alpha=0.7)
    ax.set_title(f"{y_column} vs {x_column}")
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    fig.tight_layout()
    return fig


def make_boxplot(df, column):
    _require_numeric(df, column)
    data = pd.to_numeric(df[column], errors="coerce").dropna()
    if data.empty:
        raise ValueError(f"Column '{column}' has no numeric values")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot(data, vert=True)
    ax.set_title(f"Box plot: {column}")
    ax.set_ylabel(column)
    ax.set_xticks([1])
    ax.set_xticklabels([column])
    fig.tight_layout()
    return fig


def make_bar(df, category_column, value_column):
    _require_text(df, category_column)
    _require_numeric(df, value_column)

    data = df[[category_column, value_column]].dropna()
    data[value_column] = pd.to_numeric(data[value_column], errors="coerce")
    data = data.dropna()
    if data.empty:
        raise ValueError("No data for bar plot")

    grouped = data.groupby(category_column, dropna=True)[value_column].mean()

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(grouped.index.astype(str), grouped.values)
    ax.set_title(f"Mean {value_column} by {category_column}")
    ax.set_xlabel(category_column)
    ax.set_ylabel(f"Mean {value_column}")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    return fig


def make_correlation(df):
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        raise ValueError("Need at least 2 numeric columns for correlation")

    corr = numeric.corr()

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Correlation (link is not causation)")
    fig.tight_layout()
    return fig


def make_plot(df, kind, column=None, column2=None):
    kind = kind.lower().strip()

    if kind in ("histogram", "hist"):
        if column is None:
            raise ValueError("histogram needs column")
        return make_histogram(df, column)

    if kind == "scatter":
        if column is None or column2 is None:
            raise ValueError("scatter needs column (x) and column2 (y)")
        return make_scatter(df, column, column2)

    if kind in ("box", "boxplot"):
        if column is None:
            raise ValueError("box plot needs column")
        return make_boxplot(df, column)

    if kind == "bar":
        if column is None or column2 is None:
            raise ValueError("bar needs column (category) and column2 (value)")
        return make_bar(df, column, column2)

    if kind in ("correlation", "corr"):
        return make_correlation(df)

    raise ValueError(
        f"Unknown kind '{kind}'. Use: histogram, scatter, box, bar, correlation"
    )


def save_figure(fig, path):
    fig.savefig(path, dpi=120, bbox_inches="tight")
    print(f"Figure saved to {path}")
    plt.close(fig)
