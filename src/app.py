"""
Test Data Manager — Python Desktop Application
A GUI tool for loading, filtering, validating, and exporting test data sets.
Designed for use by testers in lab environments and on developer laptops.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.data_processor import DataProcessor
from src.exporter import export_csv, export_json, export_report


class TestDataManagerApp:
    """Main application window for the Test Data Manager."""

    APP_TITLE = "Test Data Manager"
    APP_WIDTH = 1000
    APP_HEIGHT = 650
    BG = "#F4F6F9"
    HEADER_BG = "#1B4F8A"
    ACCENT = "#2980B9"
    WHITE = "#FFFFFF"
    GRAY = "#7F8C8D"
    SUCCESS = "#27AE60"
    WARNING = "#E67E22"
    DANGER = "#E74C3C"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.processor = DataProcessor()
        self.current_data = []
        self.filtered_data = []
        self._setup_window()
        self._build_ui()

    # ── Window Setup ──────────────────────────────────────────────────────────

    def _setup_window(self):
        self.root.title(self.APP_TITLE)
        self.root.geometry(f"{self.APP_WIDTH}x{self.APP_HEIGHT}")
        self.root.configure(bg=self.BG)
        self.root.resizable(True, True)
        self.root.minsize(800, 500)

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_toolbar()
        self._build_main_area()
        self._build_status_bar()

    def _build_header(self):
        header = tk.Frame(self.root, bg=self.HEADER_BG, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="  Test Data Manager",
            font=("Segoe UI", 15, "bold"),
            bg=self.HEADER_BG, fg=self.WHITE
        ).pack(side="left", padx=12, pady=12)

        tk.Label(
            header, text="Load · Filter · Validate · Export",
            font=("Segoe UI", 10),
            bg=self.HEADER_BG, fg="#AED6F1"
        ).pack(side="left", padx=4, pady=12)

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, bg=self.WHITE, pady=6)
        toolbar.pack(fill="x", padx=0)

        btn_style = {"font": ("Segoe UI", 9, "bold"), "relief": "flat",
                     "cursor": "hand2", "padx": 14, "pady": 6}

        tk.Button(toolbar, text="📂  Load CSV", bg=self.ACCENT, fg=self.WHITE,
                  command=self._load_csv, **btn_style).pack(side="left", padx=(12, 4))

        tk.Button(toolbar, text="📂  Load JSON", bg=self.ACCENT, fg=self.WHITE,
                  command=self._load_json, **btn_style).pack(side="left", padx=4)

        tk.Button(toolbar, text="🔍  Validate", bg=self.SUCCESS, fg=self.WHITE,
                  command=self._validate_data, **btn_style).pack(side="left", padx=(16, 4))

        tk.Button(toolbar, text="📊  Stats", bg="#8E44AD", fg=self.WHITE,
                  command=self._show_stats, **btn_style).pack(side="left", padx=4)

        tk.Button(toolbar, text="🗑  Clear", bg=self.GRAY, fg=self.WHITE,
                  command=self._clear_data, **btn_style).pack(side="left", padx=4)

        # Export buttons on right
        tk.Button(toolbar, text="⬇  Export CSV", bg=self.SUCCESS, fg=self.WHITE,
                  command=self._export_csv, **btn_style).pack(side="right", padx=(4, 12))

        tk.Button(toolbar, text="⬇  Export JSON", bg=self.SUCCESS, fg=self.WHITE,
                  command=self._export_json, **btn_style).pack(side="right", padx=4)

        tk.Button(toolbar, text="📝  Report", bg="#E67E22", fg=self.WHITE,
                  command=self._export_report, **btn_style).pack(side="right", padx=4)

        # Separator
        tk.Frame(toolbar, bg="#E0E0E0", height=1).pack(fill="x", side="bottom")

    def _build_main_area(self):
        main = tk.Frame(self.root, bg=self.BG)
        main.pack(fill="both", expand=True, padx=12, pady=(8, 0))

        # Left panel — filters
        left = tk.Frame(main, bg=self.WHITE, width=220,
                        relief="flat", bd=1, highlightbackground="#DDD",
                        highlightthickness=1)
        left.pack(side="left", fill="y", padx=(0, 8), pady=2)
        left.pack_propagate(False)
        self._build_filter_panel(left)

        # Right panel — data table
        right = tk.Frame(main, bg=self.WHITE)
        right.pack(side="left", fill="both", expand=True, pady=2)
        self._build_data_table(right)

    def _build_filter_panel(self, parent):
        tk.Label(parent, text="  Filters", font=("Segoe UI", 10, "bold"),
                 bg="#EAF2FB", fg=self.HEADER_BG, anchor="w"
                 ).pack(fill="x", ipady=8)

        pad = {"padx": 12, "anchor": "w"}

        # Column filter
        tk.Label(parent, text="Filter Column:", font=("Segoe UI", 9),
                 bg=self.WHITE).pack(**pad, pady=(12, 2))
        self.filter_col_var = tk.StringVar(value="All Columns")
        self.filter_col_cb = ttk.Combobox(parent, textvariable=self.filter_col_var,
                                           state="readonly", width=22)
        self.filter_col_cb.pack(padx=12, pady=(0, 8))

        # Filter value
        tk.Label(parent, text="Filter Value:", font=("Segoe UI", 9),
                 bg=self.WHITE).pack(**pad, pady=(0, 2))
        self.filter_val_var = tk.StringVar()
        tk.Entry(parent, textvariable=self.filter_val_var,
                 font=("Segoe UI", 9), width=24).pack(padx=12, pady=(0, 8))

        # Apply / Reset
        tk.Button(parent, text="Apply Filter", bg=self.ACCENT, fg=self.WHITE,
                  font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2",
                  command=self._apply_filter).pack(padx=12, fill="x", pady=(4, 4))

        tk.Button(parent, text="Reset", bg="#BDC3C7", fg="#333",
                  font=("Segoe UI", 9), relief="flat", cursor="hand2",
                  command=self._reset_filter).pack(padx=12, fill="x", pady=(0, 12))

        # Separator
        tk.Frame(parent, bg="#EEE", height=1).pack(fill="x", padx=8, pady=4)

        # Null handling
        tk.Label(parent, text="Null Handling:", font=("Segoe UI", 9, "bold"),
                 bg=self.WHITE).pack(**pad, pady=(8, 4))

        self.null_action = tk.StringVar(value="keep")
        for val, label in [("keep", "Keep nulls"), ("drop", "Drop nulls"),
                            ("fill", "Fill with N/A")]:
            tk.Radiobutton(parent, text=label, variable=self.null_action,
                           value=val, bg=self.WHITE, font=("Segoe UI", 9)
                           ).pack(**pad)

        tk.Button(parent, text="Apply Null Handling", bg="#8E44AD", fg=self.WHITE,
                  font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2",
                  command=self._handle_nulls).pack(padx=12, fill="x", pady=(8, 4))

        # Record count
        tk.Frame(parent, bg="#EEE", height=1).pack(fill="x", padx=8, pady=8)
        self.count_label = tk.Label(parent, text="Records: 0 / 0",
                                     font=("Segoe UI", 9), bg=self.WHITE, fg=self.GRAY)
        self.count_label.pack(**pad, pady=4)

    def _build_data_table(self, parent):
        # Table header
        header = tk.Frame(parent, bg="#EAF2FB")
        header.pack(fill="x")
        tk.Label(header, text="  Data Preview", font=("Segoe UI", 10, "bold"),
                 bg="#EAF2FB", fg=self.HEADER_BG).pack(side="left", pady=8, padx=8)

        self.row_count_label = tk.Label(header, text="",
                                         font=("Segoe UI", 9), bg="#EAF2FB", fg=self.GRAY)
        self.row_count_label.pack(side="right", padx=12)

        # Treeview + scrollbars
        frame = tk.Frame(parent, bg=self.WHITE)
        frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.tree = ttk.Treeview(frame, show="headings", selectmode="extended")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

        # Style
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                         background="#1B4F8A", foreground="white")
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24)
        style.map("Treeview", background=[("selected", "#AED6F1")])

    def _build_status_bar(self):
        status_bar = tk.Frame(self.root, bg="#2C3E50", height=28)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)

        self.status_var = tk.StringVar(value="Ready — Load a CSV or JSON file to begin.")
        tk.Label(status_bar, textvariable=self.status_var,
                 font=("Segoe UI", 9), bg="#2C3E50", fg="#ECF0F1",
                 anchor="w").pack(side="left", padx=12)

    # ── Data Actions ──────────────────────────────────────────────────────────

    def _load_csv(self):
        path = filedialog.askopenfilename(
            title="Load CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            self.current_data = self.processor.load_csv(path)
            self.filtered_data = self.current_data.copy()
            self._populate_table(self.filtered_data)
            self._update_filter_columns()
            self._set_status(f"✅ Loaded {len(self.current_data)} records from {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _load_json(self):
        path = filedialog.askopenfilename(
            title="Load JSON File",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            self.current_data = self.processor.load_json(path)
            self.filtered_data = self.current_data.copy()
            self._populate_table(self.filtered_data)
            self._update_filter_columns()
            self._set_status(f"✅ Loaded {len(self.current_data)} records from {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _apply_filter(self):
        if not self.current_data:
            return
        col = self.filter_col_var.get()
        val = self.filter_val_var.get().strip()
        if col == "All Columns" or not val:
            self.filtered_data = self.current_data.copy()
        else:
            self.filtered_data = self.processor.filter_by_value(
                self.current_data, col, val)
        self._populate_table(self.filtered_data)
        self._set_status(f"🔍 Filter applied — {len(self.filtered_data)} records matched")

    def _reset_filter(self):
        self.filter_val_var.set("")
        self.filter_col_var.set("All Columns")
        self.filtered_data = self.current_data.copy()
        self._populate_table(self.filtered_data)
        self._set_status("Filter reset")

    def _validate_data(self):
        if not self.current_data:
            messagebox.showwarning("No Data", "Load a dataset first.")
            return
        report = self.processor.validate(self.current_data)
        msg = (
            f"Validation Report\n\n"
            f"Total records:    {report['total']}\n"
            f"Valid records:    {report['valid']}\n"
            f"Null values:      {report['nulls']}\n"
            f"Empty strings:    {report['empty_strings']}\n"
            f"Duplicate rows:   {report['duplicates']}\n\n"
            f"Status: {'✅ PASSED' if report['valid'] == report['total'] else '⚠️ ISSUES FOUND'}"
        )
        messagebox.showinfo("Validation Results", msg)
        self._set_status(f"Validation: {report['valid']}/{report['total']} valid records")

    def _show_stats(self):
        if not self.filtered_data:
            messagebox.showwarning("No Data", "Load a dataset first.")
            return
        stats = self.processor.compute_stats(self.filtered_data)
        msg = f"Dataset Statistics\n\n"
        for col, s in stats.items():
            msg += f"{col}:\n"
            for k, v in s.items():
                msg += f"  {k}: {v}\n"
            msg += "\n"
        messagebox.showinfo("Statistics", msg)

    def _handle_nulls(self):
        if not self.current_data:
            return
        action = self.null_action.get()
        self.current_data = self.processor.handle_nulls(self.current_data, action)
        self.filtered_data = self.current_data.copy()
        self._populate_table(self.filtered_data)
        self._set_status(f"Null handling applied: {action}")

    def _clear_data(self):
        self.current_data = []
        self.filtered_data = []
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.tree["columns"] = []
        self.count_label.config(text="Records: 0 / 0")
        self.row_count_label.config(text="")
        self._set_status("Data cleared")

    def _export_csv(self):
        if not self.filtered_data:
            messagebox.showwarning("No Data", "No data to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if path:
            export_csv(self.filtered_data, path)
            self._set_status(f"✅ Exported {len(self.filtered_data)} records to {os.path.basename(path)}")

    def _export_json(self):
        if not self.filtered_data:
            messagebox.showwarning("No Data", "No data to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        if path:
            export_json(self.filtered_data, path)
            self._set_status(f"✅ Exported {len(self.filtered_data)} records to {os.path.basename(path)}")

    def _export_report(self):
        if not self.current_data:
            messagebox.showwarning("No Data", "No data to report on.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML files", "*.html")]
        )
        if path:
            report = self.processor.validate(self.current_data)
            stats = self.processor.compute_stats(self.current_data)
            export_report(self.current_data, report, stats, path)
            self._set_status(f"✅ Report exported to {os.path.basename(path)}")

    # ── Table Helpers ─────────────────────────────────────────────────────────

    def _populate_table(self, data: list):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not data:
            self.tree["columns"] = []
            return

        columns = list(data[0].keys())
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=max(100, len(col) * 12), minwidth=60)

        for i, row in enumerate(data):
            values = [str(row.get(c, "")) for c in columns]
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", values=values, tags=(tag,))

        self.tree.tag_configure("odd",  background="#F8FBFF")
        self.tree.tag_configure("even", background=self.WHITE)

        total = len(self.current_data)
        shown = len(data)
        self.count_label.config(text=f"Records: {shown} / {total}")
        self.row_count_label.config(text=f"{shown} rows shown")

    def _update_filter_columns(self):
        if self.current_data:
            cols = ["All Columns"] + list(self.current_data[0].keys())
            self.filter_col_cb["values"] = cols
            self.filter_col_var.set("All Columns")

    def _set_status(self, msg: str):
        self.status_var.set(msg)
        self.root.update_idletasks()


# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    app = TestDataManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
