"""Halaman Riwayat Kompresi & Dekompresi."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from kompress.core.history import HistoryManager
from kompress.gui import theme
from kompress.gui.widgets import Card, ModernButton
from kompress.utils.helpers import format_bytes


class HistoryPage(tk.Frame):
    """Menu Riwayat Kompresi dengan filter, tabel interaktif, dan tombol hapus."""

    def __init__(self, parent: tk.Misc, history: HistoryManager) -> None:
        super().__init__(parent, bg=theme.BG_MAIN)
        self.history = history
        self.filter_var = tk.StringVar(value="Semua")
        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        header = tk.Frame(container, bg=theme.BG_MAIN)
        header.pack(fill="x", pady=(0, 14))

        left = tk.Frame(header, bg=theme.BG_MAIN)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(
            left,
            text="Riwayat Kompresi",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            left,
            text="Catatan seluruh proses kompresi dan dekompresi berkas maupun folder yang telah dijalankan.",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

        # Toolbar
        toolbar = Card(container, padding=(14, 10))
        toolbar.pack(fill="x", pady=(0, 12))

        tk.Label(
            toolbar.inner,
            text="Filter Operasi:",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
        ).pack(side="left", padx=(0, 8))

        filter_combo = ttk.Combobox(
            toolbar.inner,
            textvariable=self.filter_var,
            values=["Semua", "Kompres File", "Kompres Folder", "Dekompres File", "Dekompres Folder"],
            state="readonly",
            width=20,
            style="Kompress.TCombobox",
        )
        filter_combo.pack(side="left", padx=(0, 12))
        filter_combo.bind("<<ComboboxSelected>>", lambda _e: self.on_show())

        ModernButton(
            toolbar.inner,
            text="Segarkan",
            command=self.on_show,
            variant="secondary",
            padx=12,
            pady=6,
            font=theme.FONT_SMALL_BOLD,
        ).pack(side="left")

        ModernButton(
            toolbar.inner,
            text="Hapus Semua Riwayat",
            command=self._clear_history,
            variant="danger",
            padx=12,
            pady=6,
            font=theme.FONT_SMALL_BOLD,
        ).pack(side="right")

        # Tabel
        table_card = Card(container, padding=(10, 10))
        table_card.pack(fill="both", expand=True)

        columns = ("time", "op", "name", "algo", "orig", "comp", "ratio", "savings", "elapsed")
        self.tree = ttk.Treeview(
            table_card.inner,
            columns=columns,
            show="headings",
            style="Kompress.Treeview",
        )

        headings = {
            "time": ("Waktu", 135),
            "op": ("Operasi", 120),
            "name": ("Berkas / Folder", 180),
            "algo": ("Algoritma", 85),
            "orig": ("Ukuran Asli", 95),
            "comp": ("Ukuran .kres", 95),
            "ratio": ("Rasio", 75),
            "savings": ("Penghematan", 95),
            "elapsed": ("Durasi", 85),
        }
        for col, (title, width) in headings.items():
            self.tree.heading(col, text=title)
            anchor = "w" if col in {"time", "op", "name", "algo"} else "e"
            self.tree.column(col, width=width, minwidth=65, anchor=anchor)

        yscroll = ttk.Scrollbar(table_card.inner, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_card.inner, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_card.inner.rowconfigure(0, weight=1)
        table_card.inner.columnconfigure(0, weight=1)

    def on_show(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        op_map = {
            "compress_file": "Kompres File",
            "compress_folder": "Kompres Folder",
            "decompress_file": "Dekompres File",
            "decompress_folder": "Dekompres Folder",
        }

        selected_filter = self.filter_var.get()
        for entry in self.history.load_entries():
            op_label = op_map.get(entry.get("operation", ""), "Operasi")
            if selected_filter != "Semua" and op_label != selected_filter:
                continue

            src_name = Path(entry.get("source_path", "-")).name
            self.tree.insert(
                "",
                "end",
                values=(
                    entry.get("timestamp", "-"),
                    op_label,
                    src_name,
                    entry.get("algorithm_name", "-"),
                    format_bytes(int(entry.get("original_size", 0))),
                    format_bytes(int(entry.get("compressed_size", 0))),
                    f"{float(entry.get('compression_ratio_pct', 0.0)):.2f}%",
                    f"{float(entry.get('space_savings_pct', 0.0)):.2f}%",
                    f"{float(entry.get('elapsed_seconds', 0.0)):.4f} dtk",
                ),
            )

    def _clear_history(self) -> None:
        if not self.history.load_entries():
            return
        if messagebox.askyesno("Hapus Riwayat", "Yakin ingin menghapus seluruh riwayat kompresi?"):
            self.history.clear()
            self.on_show()
