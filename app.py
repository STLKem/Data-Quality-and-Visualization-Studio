import sys
from pathlib import Path

# Allow: python app.py from any working directory
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mpl_setup  # noqa: F401  — before any matplotlib import

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from cleaning_panel import CleaningPanel
from gui_helpers import force_suffix, show_table_window, warn_no_data
from plot_panel import PlotPanel
from profile_panel import ProfilePanel
from session import (
    load_csv,
    drop_exact_duplicates,
    drop_missing_rows,
    fill_missing,
    find_out_of_range,
    find_outliers_iqr,
    remove_out_of_range,
    remove_outliers_iqr,
    reset_to_original,
    save_cleaned,
    save_audit_log,
)


class App(tk.Tk):
    """Main window: wires panels and session state."""

    def __init__(self):
        super().__init__()
        self.title("Data Quality Studio")
        self.geometry("1100x780")

        self.df_original = None
        self.df = None
        self.audit_log = []

        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self, padding=8)
        top.pack(fill="x")
        ttk.Button(top, text="Open CSV", command=self.open_csv).pack(side="left", padx=4)
        ttk.Button(top, text="Save cleaned CSV", command=self.save_csv).pack(side="left", padx=4)
        ttk.Button(top, text="Save audit log", command=self.save_log).pack(side="left", padx=4)
        ttk.Button(top, text="Reset to raw", command=self.reset_data).pack(side="left", padx=4)

        self.cleaning = CleaningPanel(
            self,
            actions={
                "drop_duplicates": self.do_drop_duplicates,
                "drop_missing": self.do_drop_missing,
                "fill_missing": self.do_fill_missing,
                "find_range": self.do_find_range,
                "remove_range": self.do_remove_range,
                "find_outliers": self.do_find_outliers,
                "remove_outliers": self.do_remove_outliers,
            },
        )
        self.cleaning.pack(fill="x", padx=8, pady=4)

        mid = ttk.Panedwindow(self, orient="horizontal")
        mid.pack(fill="both", expand=True, padx=8, pady=4)

        left = ttk.Frame(mid)
        right = ttk.Frame(mid)
        mid.add(left, weight=1)
        mid.add(right, weight=1)

        ttk.Label(left, text="Preview (first 100 rows)").pack(anchor="w")

        preview_frame = ttk.Frame(left)
        preview_frame.pack(fill="both", expand=True)

        self.preview = tk.Text(preview_frame, height=12, wrap="none")
        preview_y = ttk.Scrollbar(preview_frame, orient="vertical", command=self.preview.yview)
        preview_x = ttk.Scrollbar(preview_frame, orient="horizontal", command=self.preview.xview)
        self.preview.configure(yscrollcommand=preview_y.set, xscrollcommand=preview_x.set)

        self.preview.grid(row=0, column=0, sticky="nsew")
        preview_y.grid(row=0, column=1, sticky="ns")
        preview_x.grid(row=1, column=0, sticky="ew")
        preview_frame.rowconfigure(0, weight=1)
        preview_frame.columnconfigure(0, weight=1)

        self.profile = ProfilePanel(right)
        self.profile.pack(fill="both", expand=True)

        self.plot_panel = PlotPanel(self)
        self.plot_panel.pack(fill="x", padx=8, pady=4)
        self.plot_panel.bind_data(lambda: self.df)

        ttk.Label(self, text="Audit log").pack(anchor="w", padx=8)
        self.log_box = tk.Text(self, height=5, wrap="word")
        self.log_box.pack(fill="x", padx=8, pady=(0, 8))

    def _need_data(self):
        if self.df is None:
            warn_no_data()
            return False
        return True

    def _refresh(self):
        self.preview.delete("1.0", "end")
        self.log_box.delete("1.0", "end")

        if self.df is None:
            self.profile.clear()
            self.cleaning.set_columns([])
            self.plot_panel.set_columns([])
            self.plot_panel.clear()
            return

        self.preview.insert("1.0", self.df.head(100).to_string())
        self.profile.show(self.df)

        cols = list(self.df.columns)
        self.cleaning.set_columns(cols)
        self.plot_panel.set_columns(cols)

        if len(self.audit_log) == 0:
            self.log_box.insert("1.0", "(empty)")
        else:
            text = "\n".join(f"{i}. {msg}" for i, msg in enumerate(self.audit_log, start=1))
            self.log_box.insert("1.0", text)

    # ----- file -----

    def open_csv(self):
        path = filedialog.askopenfilename(
            title="Open CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return
        df_original, df = load_csv(path)
        if df is None:
            messagebox.showerror("Read error", "Could not read this file. Check format/encoding.")
            return
        self.df_original = df_original
        self.df = df
        self.audit_log = []
        self.plot_panel.clear()
        self._refresh()

    def save_csv(self):
        if not self._need_data():
            return
        path = filedialog.asksaveasfilename(
            title="Save cleaned CSV",
            defaultextension=".csv",
            initialfile="cleaned.csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if not path:
            return
        path = force_suffix(path, ".csv")
        try:
            save_cleaned(self.df, path)
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save error", str(e))

    def save_log(self):
        path = filedialog.asksaveasfilename(
            title="Save audit log",
            defaultextension=".txt",
            initialfile="audit_log.txt",
            filetypes=[("Text files", "*.txt")],
        )
        if not path:
            return
        path = force_suffix(path, ".txt")
        try:
            save_audit_log(self.audit_log, path)
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save error", str(e))

    def reset_data(self):
        if self.df_original is None:
            warn_no_data()
            return
        self.df = reset_to_original(self.df_original, self.audit_log)
        self.plot_panel.clear()
        self._refresh()

    # ----- cleaning actions -----

    def do_drop_duplicates(self):
        if not self._need_data():
            return
        self.df = drop_exact_duplicates(self.df, self.audit_log)
        self._refresh()

    def do_drop_missing(self):
        if not self._need_data():
            return
        self.df = drop_missing_rows(self.df, self.audit_log)
        self._refresh()

    def do_fill_missing(self):
        if not self._need_data():
            return
        self.df = fill_missing(self.df, self.audit_log)
        self._refresh()

    def do_find_range(self):
        if not self._need_data():
            return
        column = self.cleaning.selected_column()
        if not column:
            messagebox.showwarning("Column", "Choose a column.")
            return
        try:
            min_value, max_value = self.cleaning.range_values()
        except ValueError:
            messagebox.showerror("Range", "Min and Max must be numbers.")
            return
        try:
            bad = find_out_of_range(self.df, column, min_value, max_value)
        except ValueError as e:
            messagebox.showerror("Range", str(e))
            return
        show_table_window(
            self,
            f"Out of range [{min_value}, {max_value}] in '{column}'",
            bad,
        )

    def do_remove_range(self):
        if not self._need_data():
            return
        column = self.cleaning.selected_column()
        if not column:
            messagebox.showwarning("Column", "Choose a column.")
            return
        try:
            min_value, max_value = self.cleaning.range_values()
        except ValueError:
            messagebox.showerror("Range", "Min and Max must be numbers.")
            return
        try:
            self.df = remove_out_of_range(
                self.df, column, min_value, max_value, self.audit_log
            )
        except ValueError as e:
            messagebox.showerror("Range", str(e))
            return
        self._refresh()

    def do_find_outliers(self):
        if not self._need_data():
            return
        column = self.cleaning.selected_column()
        if not column:
            messagebox.showwarning("Column", "Choose a column.")
            return
        try:
            bad = find_outliers_iqr(self.df, column)
        except ValueError as e:
            messagebox.showerror("IQR", str(e))
            return
        show_table_window(self, f"IQR outliers in '{column}'", bad)

    def do_remove_outliers(self):
        if not self._need_data():
            return
        column = self.cleaning.selected_column()
        if not column:
            messagebox.showwarning("Column", "Choose a column.")
            return
        try:
            self.df = remove_outliers_iqr(self.df, column, self.audit_log)
        except ValueError as e:
            messagebox.showerror("IQR", str(e))
            return
        self._refresh()


if __name__ == "__main__":
    try:
        app = App()
        app.mainloop()
    except Exception:
        import traceback

        traceback.print_exc()
        input("Press Enter to close...")
