"""
parquet-data-explorer
Browse and preview Parquet files via a simple tkinter GUI.
Usage: python parquet_explorer.py
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# ---------------------------------------------------------------------------
# Optional dependency check
# ---------------------------------------------------------------------------

try:
    import pandas as pd
    import pyarrow.parquet as pq

    _IMPORT_ERROR: Exception | None = None
except Exception as exc:
    pd = None  # type: ignore[assignment]
    pq = None  # type: ignore[assignment]
    _IMPORT_ERROR = exc

_MAX_ROWS = 200
_MAX_CELL = 120


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------

class ParquetExplorer(tk.Tk):
    """Main window for browsing and previewing Parquet files."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Parquet Explorer")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self._base_dir = tk.StringVar()
        self._status = tk.StringVar(value="Select a directory with Parquet files")

        self._build_ui()

        if _IMPORT_ERROR:
            messagebox.showerror(
                "Missing Dependencies",
                f"pandas and pyarrow are required.\n\n{_IMPORT_ERROR}\n\n"
                "Run: pip install pandas pyarrow",
            )

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self._build_toolbar()
        self._build_body()
        self._build_statusbar()

    def _build_toolbar(self) -> None:
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=12, pady=10)

        ttk.Label(bar, text="Directory:").pack(side="left")
        ttk.Entry(bar, textvariable=self._base_dir, width=80).pack(side="left", padx=8)
        ttk.Button(bar, text="Browse", command=self._browse).pack(side="left")
        ttk.Button(bar, text="Refresh", command=self._refresh).pack(side="left", padx=4)

    def _build_body(self) -> None:
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=12, pady=4)

        # --- File list (left) ---
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")

        ttk.Label(left, text="Parquet Files").pack(anchor="w")
        self._file_list = tk.Listbox(left, width=45, height=30, activestyle="dotbox")
        self._file_list.pack(side="left", fill="y")
        self._file_list.bind("<<ListboxSelect>>", self._on_select)

        sb = ttk.Scrollbar(left, orient="vertical", command=self._file_list.yview)
        sb.pack(side="left", fill="y")
        self._file_list.config(yscrollcommand=sb.set)

        # --- Preview table (right) ---
        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        ttk.Label(right, text="Preview").pack(anchor="w")
        self._table = ttk.Treeview(right, columns=(), show="headings")
        self._table.pack(fill="both", expand=True, side="left")

        vsb = ttk.Scrollbar(right, orient="vertical", command=self._table.yview)
        vsb.pack(side="right", fill="y")
        self._table.config(yscrollcommand=vsb.set)

    def _build_statusbar(self) -> None:
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=12, pady=6)
        ttk.Label(bar, textvariable=self._status).pack(side="left")

    # ------------------------------------------------------------------
    # Event Handlers
    # ------------------------------------------------------------------

    def _browse(self) -> None:
        path = filedialog.askdirectory(title="Select Parquet directory")
        if path:
            self._base_dir.set(path)
            self._refresh()

    def _refresh(self) -> None:
        self._file_list.delete(0, tk.END)
        root_dir = self._base_dir.get().strip()
        if not root_dir:
            return

        files = sorted(
            os.path.join(dp, f)
            for dp, _, fns in os.walk(root_dir)
            for f in fns
            if f.lower().endswith(".parquet")
        )

        for path in files:
            self._file_list.insert(tk.END, path)
        self._status.set(f"Found {len(files)} Parquet file(s)")

    def _on_select(self, _event: tk.Event | None = None) -> None:  # type: ignore[type-arg]
        if not self._file_list.curselection():
            return
        path = self._file_list.get(self._file_list.curselection()[0])
        self._load(path)

    # ------------------------------------------------------------------
    # Data Loading
    # ------------------------------------------------------------------

    def _load(self, path: str) -> None:
        if pd is None or pq is None:
            return
        try:
            df = pq.read_table(path).to_pandas()
        except Exception as exc:
            messagebox.showerror("Read Error", f"Cannot read Parquet file:\n{exc}")
            return

        self._render(df)
        self._status.set(f"{os.path.basename(path)} — {len(df)} row(s)")

    def _render(self, df: "pd.DataFrame") -> None:  # type: ignore[name-defined]
        self._table.delete(*self._table.get_children())
        cols = list(df.columns)
        self._table.config(columns=cols)

        for col in cols:
            self._table.heading(col, text=col)
            self._table.column(col, width=120, stretch=True)

        for _, row in df.head(_MAX_ROWS).iterrows():
            self._table.insert("", tk.END, values=[self._fmt(row[c]) for c in cols])

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _fmt(value: object) -> str:
        if value is None:
            return ""
        text = str(value)
        return text[:_MAX_CELL - 3] + "..." if len(text) > _MAX_CELL else text


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    ParquetExplorer().mainloop()
