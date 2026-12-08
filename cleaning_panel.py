from tkinter import ttk


class CleaningPanel(ttk.LabelFrame):
    """Cleaning controls: column, min/max, find/remove buttons."""

    def __init__(self, parent, actions):
        """
        actions = dict of callbacks:
          drop_duplicates, drop_missing, fill_missing,
          find_range, remove_range, find_outliers, remove_outliers
        """
        super().__init__(parent, text="Cleaning", padding=8)

        ttk.Label(self, text="Column:").grid(row=0, column=0, sticky="w")
        self.column_box = ttk.Combobox(self, state="readonly", width=24)
        self.column_box.grid(row=0, column=1, padx=4)

        ttk.Label(self, text="Min:").grid(row=0, column=2)
        self.min_entry = ttk.Entry(self, width=8)
        self.min_entry.insert(0, "1")
        self.min_entry.grid(row=0, column=3, padx=4)

        ttk.Label(self, text="Max:").grid(row=0, column=4)
        self.max_entry = ttk.Entry(self, width=8)
        self.max_entry.insert(0, "52")
        self.max_entry.grid(row=0, column=5, padx=4)

        row1 = ttk.Frame(self)
        row1.grid(row=1, column=0, columnspan=6, sticky="w", pady=4)
        ttk.Button(row1, text="Drop duplicates", command=actions["drop_duplicates"]).pack(
            side="left", padx=3
        )
        ttk.Button(row1, text="Drop missing rows", command=actions["drop_missing"]).pack(
            side="left", padx=3
        )
        ttk.Button(row1, text="Fill missing", command=actions["fill_missing"]).pack(
            side="left", padx=3
        )

        row2 = ttk.Frame(self)
        row2.grid(row=2, column=0, columnspan=6, sticky="w", pady=2)
        ttk.Button(row2, text="Find out of range", command=actions["find_range"]).pack(
            side="left", padx=3
        )
        ttk.Button(row2, text="Remove out of range", command=actions["remove_range"]).pack(
            side="left", padx=3
        )
        ttk.Button(row2, text="Find IQR outliers", command=actions["find_outliers"]).pack(
            side="left", padx=3
        )
        ttk.Button(row2, text="Remove IQR outliers", command=actions["remove_outliers"]).pack(
            side="left", padx=3
        )

    def set_columns(self, columns):
        self.column_box["values"] = columns
        if columns:
            self.column_box.set(columns[0])
        else:
            self.column_box.set("")

    def selected_column(self):
        return self.column_box.get()

    def range_values(self):
        return float(self.min_entry.get()), float(self.max_entry.get())
