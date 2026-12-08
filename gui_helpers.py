from pathlib import Path
import tkinter as tk
from tkinter import messagebox

import pandas as pd


def force_suffix(path, suffix):
    path = Path(path)
    if path.suffix.lower() != suffix.lower():
        path = path.with_suffix(suffix)
    return str(path)


def fmt_number(value):
    if pd.isna(value):
        return ""
    if isinstance(value, float):
        if value == int(value):
            return str(int(value))
        return f"{value:.2f}"
    return str(value)


def clear_tree(tree):
    for item in tree.get_children():
        tree.delete(item)


def show_table_window(parent, title, df):
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry("700x300")
    text = tk.Text(win, wrap="none")
    text.pack(fill="both", expand=True)
    if df is None or len(df) == 0:
        text.insert("1.0", "No rows found.")
    else:
        text.insert("1.0", f"Found rows: {len(df)}\n\n{df.to_string()}")


def warn_no_data():
    messagebox.showwarning("No data", "Open a CSV file first.")
