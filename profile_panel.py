from tkinter import ttk

from gui_helpers import clear_tree, fmt_number


class ProfilePanel(ttk.Frame):
    """Shows data profile in Treeview tables."""

    def __init__(self, parent):
        super().__init__(parent)

        ttk.Label(self, text="Profile").pack(anchor="w")
        self.summary_label = ttk.Label(self, text="Rows: — | Columns: — | Duplicates: —")
        self.summary_label.pack(anchor="w", pady=(0, 4))

        ttk.Label(self, text="Columns").pack(anchor="w")
        col_frame = ttk.Frame(self)
        col_frame.pack(fill="both", expand=True)

        self.col_tree = ttk.Treeview(
            col_frame,
            columns=("column", "dtype", "missing", "missing_pct", "unique"),
            show="headings",
            height=6,
        )
        for key, title, width in [
            ("column", "Column", 140),
            ("dtype", "Type", 70),
            ("missing", "Missing", 70),
            ("missing_pct", "Missing %", 80),
            ("unique", "Unique", 70),
        ]:
            self.col_tree.heading(key, text=title)
            self.col_tree.column(key, width=width, anchor="center")
        self.col_tree.column("column", anchor="w")

        col_scroll = ttk.Scrollbar(col_frame, orient="vertical", command=self.col_tree.yview)
        self.col_tree.configure(yscrollcommand=col_scroll.set)
        self.col_tree.pack(side="left", fill="both", expand=True)
        col_scroll.pack(side="right", fill="y")

        ttk.Label(self, text="Numeric stats").pack(anchor="w", pady=(6, 0))
        stats_frame = ttk.Frame(self)
        stats_frame.pack(fill="both", expand=True)

        stat_cols = ("column", "count", "mean", "std", "min", "p25", "p50", "p75", "max")
        self.stats_tree = ttk.Treeview(stats_frame, columns=stat_cols, show="headings", height=5)
        headings = {
            "column": ("Column", 110),
            "count": ("Count", 50),
            "mean": ("Mean", 65),
            "std": ("Std", 65),
            "min": ("Min", 65),
            "p25": ("25%", 65),
            "p50": ("50%", 65),
            "p75": ("75%", 65),
            "max": ("Max", 65),
        }
        for key, (title, width) in headings.items():
            self.stats_tree.heading(key, text=title)
            self.stats_tree.column(key, width=width, anchor="center")
        self.stats_tree.column("column", anchor="w")

        stats_scroll = ttk.Scrollbar(stats_frame, orient="vertical", command=self.stats_tree.yview)
        self.stats_tree.configure(yscrollcommand=stats_scroll.set)
        self.stats_tree.pack(side="left", fill="both", expand=True)
        stats_scroll.pack(side="right", fill="y")

    def clear(self):
        clear_tree(self.col_tree)
        clear_tree(self.stats_tree)
        self.summary_label.config(text="Rows: — | Columns: — | Duplicates: —")

    def show(self, df):
        rows, cols = df.shape
        duplicates = int(df.duplicated().sum())
        self.summary_label.config(
            text=f"Rows: {rows}  |  Columns: {cols}  |  Exact duplicates: {duplicates}"
        )

        clear_tree(self.col_tree)
        missing = df.isna().sum()
        missing_pct = (missing / rows * 100) if rows else missing * 0
        uniques = df.nunique(dropna=True)

        for column in df.columns:
            self.col_tree.insert(
                "",
                "end",
                values=(
                    column,
                    str(df[column].dtype),
                    int(missing[column]),
                    f"{float(missing_pct[column]):.2f}",
                    int(uniques[column]),
                ),
            )

        clear_tree(self.stats_tree)
        numeric = df.select_dtypes(include="number")
        if numeric.shape[1] == 0:
            return

        stats = numeric.describe()
        for column in numeric.columns:
            s = stats[column]
            self.stats_tree.insert(
                "",
                "end",
                values=(
                    column,
                    fmt_number(s["count"]),
                    fmt_number(s["mean"]),
                    fmt_number(s["std"]),
                    fmt_number(s["min"]),
                    fmt_number(s["25%"]),
                    fmt_number(s["50%"]),
                    fmt_number(s["75%"]),
                    fmt_number(s["max"]),
                ),
            )
