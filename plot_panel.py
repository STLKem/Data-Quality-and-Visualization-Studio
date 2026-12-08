from tkinter import ttk, filedialog, messagebox

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui_helpers import force_suffix
from plots import make_plot


class PlotPanel(ttk.LabelFrame):
    """Plot type/columns, embed canvas, save PNG/PDF."""

    def __init__(self, parent):
        super().__init__(parent, text="Plot", padding=8)

        self.canvas = None
        self.current_fig = None

        controls = ttk.Frame(self)
        controls.pack(fill="x")

        ttk.Label(controls, text="Type:").pack(side="left")
        self.kind_box = ttk.Combobox(
            controls,
            state="readonly",
            width=14,
            values=["histogram", "scatter", "box", "bar", "correlation"],
        )
        self.kind_box.set("histogram")
        self.kind_box.pack(side="left", padx=4)
        self.kind_box.bind("<<ComboboxSelected>>", self._on_kind_change)

        ttk.Label(controls, text="Column 1:").pack(side="left")
        self.col1 = ttk.Combobox(controls, state="readonly", width=18)
        self.col1.pack(side="left", padx=4)

        ttk.Label(controls, text="Column 2:").pack(side="left")
        self.col2 = ttk.Combobox(controls, state="readonly", width=18)
        self.col2.pack(side="left", padx=4)

        ttk.Button(controls, text="Show plot", command=self.show_plot).pack(side="left", padx=6)
        ttk.Button(controls, text="Save plot PNG", command=self.save_png).pack(side="left", padx=3)
        ttk.Button(controls, text="Save plot PDF", command=self.save_pdf).pack(side="left", padx=3)

        self.hint = ttk.Label(self, text="")
        self.hint.pack(anchor="w")
        self._on_kind_change()

        self.plot_area = ttk.Frame(self)
        self.plot_area.pack(fill="both", expand=True, pady=4)

        self._get_df = lambda: None

    def bind_data(self, get_df):
        """get_df is a function that returns the current DataFrame."""
        self._get_df = get_df

    def set_columns(self, columns):
        self.col1["values"] = columns
        self.col2["values"] = columns
        if columns:
            self.col1.set(columns[0])
            self.col2.set(columns[1] if len(columns) > 1 else columns[0])
        else:
            self.col1.set("")
            self.col2.set("")

    def _on_kind_change(self, event=None):
        kind = self.kind_box.get()
        if kind == "histogram":
            self.hint.config(text="Column 1 = numeric. Column 2 not used.")
            self.col2.configure(state="disabled")
        elif kind == "box":
            self.hint.config(text="Column 1 = numeric. Column 2 not used.")
            self.col2.configure(state="disabled")
        elif kind == "scatter":
            self.hint.config(text="Column 1 = X (numeric), Column 2 = Y (numeric).")
            self.col2.configure(state="readonly")
        elif kind == "bar":
            self.hint.config(text="Column 1 = category (text), Column 2 = value (numeric).")
            self.col2.configure(state="readonly")
        else:
            self.hint.config(text="Correlation uses all numeric columns.")
            self.col2.configure(state="disabled")

    def clear(self):
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        if self.current_fig is not None:
            plt.close(self.current_fig)
            self.current_fig = None

    def show_plot(self):
        df = self._get_df()
        if df is None:
            messagebox.showwarning("No data", "Open a CSV file first.")
            return

        kind = self.kind_box.get()
        col1 = self.col1.get() or None
        col2 = self.col2.get() or None

        try:
            fig = make_plot(df, kind, column=col1, column2=col2)
        except Exception as e:
            messagebox.showerror("Plot error", str(e))
            return

        self.clear()
        self.current_fig = fig
        self.canvas = FigureCanvasTkAgg(fig, master=self.plot_area)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def save_png(self):
        if self.current_fig is None:
            messagebox.showwarning("Plot", "Show a plot first.")
            return
        path = filedialog.asksaveasfilename(
            title="Save plot PNG",
            defaultextension=".png",
            initialfile="plot.png",
            filetypes=[("PNG images", "*.png")],
        )
        if not path:
            return
        path = force_suffix(path, ".png")
        try:
            self.current_fig.savefig(path, dpi=120, bbox_inches="tight")
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save error", str(e))

    def save_pdf(self):
        if self.current_fig is None:
            messagebox.showwarning("Plot", "Show a plot first.")
            return
        path = filedialog.asksaveasfilename(
            title="Save plot PDF",
            defaultextension=".pdf",
            initialfile="plot.pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path:
            return
        path = force_suffix(path, ".pdf")
        try:
            self.current_fig.savefig(path, dpi=120, bbox_inches="tight")
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save error", str(e))
