import pandas as pd

from plots import make_plot, save_figure


# --- 1. Load file ---

def load_csv(path):
    try:
        df_original = pd.read_csv(path, sep=None, engine="python")
    except Exception as e:
        print("File read error:", e)
        return None, None

    if df_original.empty:
        print("File has no records")
        return None, None

    df = df_original.copy()
    return df_original, df


# --- 2. Data profile ---

def get_columns_types(df):
    arr = []
    for column in df.columns:
        arr.append([column, str(df.dtypes[column])])
    return arr


def profile(df):
    print("Shape (rows, columns):", df.shape)
    print()

    print("Column types:")
    print(get_columns_types(df))
    print()

    print("Statistics:")
    print(df.describe(include="all"))
    print()

    print("Missing values:")
    print(df.isna().sum())
    print()

    print("Missing percent:")
    print((df.isna().sum() / df.shape[0]) * 100)
    print()

    print("Exact duplicates:", df.duplicated().sum())
    print()

    print("Unique values:")
    print(df.nunique())


# --- 3. Quality rules (detect only, do not change data) ---

def _numeric_column(df, column):
    """Return numeric Series or raise a clear error for text columns."""
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found")
    values = pd.to_numeric(df[column], errors="coerce")
    if values.notna().sum() == 0:
        raise ValueError(
            f"Column '{column}' must be numeric for range/IQR checks "
            f"(got type {df[column].dtype})"
        )
    return values


def find_out_of_range(df, column, min_value, max_value):
    values = _numeric_column(df, column)
    mask = (values < min_value) | (values > max_value)
    bad = df[mask]
    print(f"Out of range [{min_value}, {max_value}] in '{column}': {len(bad)}")
    print(bad)
    return bad


def find_outliers_iqr(df, column, factor=1.5):
    values = _numeric_column(df, column)
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    if pd.isna(iqr) or iqr == 0:
        print(f"IQR for '{column}' is 0 or empty, no outliers")
        return df.iloc[0:0]

    low = q1 - factor * iqr
    high = q3 + factor * iqr
    mask = (values < low) | (values > high)
    bad = df[mask]

    print(f"IQR for '{column}': Q1={q1}, Q3={q3}, IQR={iqr}")
    print(f"Bounds: [{low}, {high}]")
    print(f"Outliers: {len(bad)}")
    print(bad)
    return bad


# --- 4. Cleaning (each operation separate) ---

def drop_exact_duplicates(df, audit_log):
    before = len(df)
    df = df.drop_duplicates().copy()
    removed = before - len(df)
    message = f"Removed exact duplicates: {removed}. Before {before}, after {len(df)}"
    print(message)
    audit_log.append(message)
    return df


def drop_missing_rows(df, audit_log):
    before = len(df)
    df = df.dropna().copy()
    removed = before - len(df)
    message = f"Removed rows with missing values: {removed}. Before {before}, after {len(df)}"
    print(message)
    audit_log.append(message)
    return df


def fill_missing(df, audit_log):
    df = df.copy()
    changed = 0

    for column in df.columns:
        empty = df[column].isna().sum()
        if empty == 0:
            continue

        if pd.api.types.is_numeric_dtype(df[column]):
            value = df[column].median()
            df[column] = df[column].fillna(value)
        else:
            value = df[column].mode().iloc[0]
            df[column] = df[column].fillna(value)

        changed += empty
        message = f"Filled in '{column}': {empty} cells with {value}"
        print(message)
        audit_log.append(message)

    message = f"Total filled cells: {changed}"
    print(message)
    audit_log.append(message)
    return df


def remove_out_of_range(df, column, min_value, max_value, audit_log):
    before = len(df)
    values = _numeric_column(df, column)
    mask = (values < min_value) | (values > max_value)
    df = df[~mask].copy()
    removed = before - len(df)
    message = (
        f"Removed out of range [{min_value}, {max_value}] in '{column}': "
        f"{removed}. Before {before}, after {len(df)}"
    )
    print(message)
    audit_log.append(message)
    return df


def remove_outliers_iqr(df, column, audit_log, factor=1.5):
    before = len(df)
    values = _numeric_column(df, column)
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    if pd.isna(iqr) or iqr == 0:
        message = f"IQR for '{column}' is 0, nothing removed"
        print(message)
        audit_log.append(message)
        return df.copy()

    low = q1 - factor * iqr
    high = q3 + factor * iqr
    mask = (values < low) | (values > high)
    df = df[~mask].copy()
    removed = before - len(df)
    message = (
        f"Removed IQR outliers in '{column}': {removed}. "
        f"Before {before}, after {len(df)}"
    )
    print(message)
    audit_log.append(message)
    return df


def reset_to_original(df_original, audit_log):
    message = "Reset to raw data"
    print(message)
    audit_log.append(message)
    return df_original.copy()


# --- 5. Change log and export ---

def show_audit_log(audit_log):
    print("Audit log:")
    if len(audit_log) == 0:
        print("(empty)")
        return

    for i, message in enumerate(audit_log, start=1):
        print(f"{i}. {message}")


def save_audit_log(audit_log, path="audit_log.txt"):
    with open(path, "w", encoding="utf-8") as file:
        if len(audit_log) == 0:
            file.write("(empty)\n")
        else:
            for i, message in enumerate(audit_log, start=1):
                file.write(f"{i}. {message}\n")
    print(f"Audit log saved to {path}")


def save_cleaned(df, path="cleaned.csv"):
    df.to_csv(path, index=False)
    print(f"Cleaned data saved to {path}. Rows: {len(df)}, columns: {len(df.columns)}")


# --- Demo (change the path and uncomment the steps you need) ---

if __name__ == "__main__":
    audit_log = []

    df_original, df = load_csv("data/12_mixed.csv")
    if df is None:
        raise SystemExit(1)

    profile(df)

    # find_out_of_range(df, "housing_median_age", 1, 52)
    # find_outliers_iqr(df, "median_income")

    df = drop_exact_duplicates(df, audit_log)
    df = drop_missing_rows(df, audit_log)
    # df = fill_missing(df, audit_log)
    df = remove_out_of_range(df, "housing_median_age", 1, 52, audit_log)
    df = remove_outliers_iqr(df, "median_income", audit_log)
    # df = reset_to_original(df_original, audit_log)

    show_audit_log(audit_log)
    save_audit_log(audit_log)
    save_cleaned(df)

    # --- Lab 7: plots via make_plot wrapper ---
    save_figure(make_plot(df, "histogram", column="median_income"), "plot_hist.png")
    save_figure(
        make_plot(df, "scatter", column="median_income", column2="median_house_value"),
        "plot_scatter.png",
    )
    save_figure(make_plot(df, "box", column="housing_median_age"), "plot_box.png")
    save_figure(
        make_plot(df, "bar", column="ocean_proximity", column2="median_house_value"),
        "plot_bar.png",
    )
    save_figure(make_plot(df, "correlation"), "plot_corr.png")

    # Example before cleaning:
    # save_figure(make_plot(df_original, "histogram", column="median_income"), "plot_hist_before.png")
