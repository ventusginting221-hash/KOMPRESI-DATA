"""Halaman Dashboard utama KOMPRESS."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from typing import Callable

from kompress.core.history import HistoryManager
from kompress.gui import theme
from kompress.gui.widgets import Card, ModernButton, ScrollablePage
from kompress.utils.helpers import format_bytes


class DashboardPage(ScrollablePage):
    """Dashboard utama: ringkasan statistik, aksi cepat, dan aktivitas terbaru."""

    def __init__(
        self,
        parent: tk.Misc,
        history: HistoryManager,
        navigate: Callable[[str], None],
    ) -> None:
        super().__init__(parent)
        self.history = history
        self.navigate = navigate
        self._stat_labels: dict[str, tk.Label] = {}
        self._recent_container: tk.Frame | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        # Header Hero
        hero = Card(container, bg=theme.SIDEBAR_BG, border_color=theme.SIDEBAR_BG, padding=(22, 20))
        hero.pack(fill="x", pady=(0, 18))

        tk.Label(
            hero.inner,
            text="KOMPRESS – Aplikasi Kompresi Berkas",
            bg=theme.SIDEBAR_BG,
            fg="#FFFFFF",
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            hero.inner,
            text=(
                "Kompresi dan dekompresi berkas maupun folder secara lossless menggunakan "
                "implementasi mandiri algoritma RLE, Huffman Coding, dan LZ77 dengan format .kres."
            ),
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_MUTED,
            font=theme.FONT_BODY,
            anchor="w",
            wraplength=760,
            justify="left",
        ).pack(fill="x", pady=(6, 14))

        hero_btns = tk.Frame(hero.inner, bg=theme.SIDEBAR_BG)
        hero_btns.pack(fill="x")

        ModernButton(
            hero_btns,
            text="⇪  Kompres File Sekarang",
            command=lambda: self.navigate("compress_file"),
            variant="primary",
        ).pack(side="left", padx=(0, 10))

        ModernButton(
            hero_btns,
            text="⇩  Dekompres .kres",
            command=lambda: self.navigate("decompress"),
            variant="secondary",
        ).pack(side="left", padx=(0, 10))

        ModernButton(
            hero_btns,
            text="▤  Kompres Folder",
            command=lambda: self.navigate("compress_folder"),
            variant="secondary",
        ).pack(side="left")

        # Statistik Ringkas
        tk.Label(
            container,
            text="Ringkasan Aktivitas",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        stats_grid = tk.Frame(container, bg=theme.BG_MAIN)
        stats_grid.pack(fill="x", pady=(0, 18))
        for i in range(4):
            stats_grid.columnconfigure(i, weight=1, uniform="dash_stat")

        stat_defs = [
            ("total_operations", "Total Operasi", "Kompresi & Dekompresi", theme.ACCENT),
            ("total_compressed_ops", "Arsip Dibuat", "Berkas & Folder .kres", "#0EA5E9"),
            ("total_bytes_saved", "Total Ruang Dihemat", "Akumulasi kompresi", theme.SUCCESS_ACCENT),
            ("avg_savings_pct", "Rata-rata Penghematan", "Efisiensi ukuran berkas", "#6366F1"),
        ]

        for idx, (key, title, sub, bar_color) in enumerate(stat_defs):
            card = Card(stats_grid, padding=(14, 14))
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))

            tk.Frame(card.inner, bg=bar_color, height=3).pack(fill="x", pady=(0, 10))
            tk.Label(
                card.inner,
                text=title,
                bg=theme.SURFACE,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_SMALL_BOLD,
                anchor="w",
            ).pack(fill="x")

            val_lbl = tk.Label(
                card.inner,
                text="0",
                bg=theme.SURFACE,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_STAT,
                anchor="w",
            )
            val_lbl.pack(fill="x", pady=(4, 2))
            self._stat_labels[key] = val_lbl

            tk.Label(
                card.inner,
                text=sub,
                bg=theme.SURFACE,
                fg=theme.TEXT_SECONDARY,
                font=theme.FONT_SMALL,
                anchor="w",
            ).pack(fill="x")

        # Kartu Fitur Utama
        tk.Label(
            container,
            text="Akses Cepat Fitur Utama",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        actions_grid = tk.Frame(container, bg=theme.BG_MAIN)
        actions_grid.pack(fill="x", pady=(0, 18))
        for i in range(3):
            actions_grid.columnconfigure(i, weight=1, uniform="quick")

        quick_items = [
            (
                "⇪  Kompres File Tunggal",
                "Pilih satu berkas dari komputer, pilih algoritma RLE, Huffman, atau LZ77, lalu simpan sebagai .kres tanpa mengubah berkas asli.",
                "Buka Kompres File",
                "compress_file",
            ),
            (
                "⇩  Dekompres Berkas .kres",
                "Kembalikan berkas atau arsip folder .kres ke bentuk semula dengan nama dan ekstensi asli serta verifikasi integritas SHA-256.",
                "Buka Dekompres File",
                "decompress",
            ),
            (
                "▤  Kompres Seluruh Folder",
                "Arsipkan banyak berkas sekaligus dalam satu berkas .kres dengan tetap mempertahankan hierarki subfolder secara utuh.",
                "Buka Kompres Folder",
                "compress_folder",
            ),
        ]

        for idx, (title, desc, btn_text, target) in enumerate(quick_items):
            card = Card(actions_grid, padding=(16, 14))
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            tk.Label(
                card.inner,
                text=title,
                bg=theme.SURFACE,
                fg=theme.SIDEBAR_BG,
                font=theme.FONT_CARD_TITLE,
                anchor="w",
            ).pack(fill="x")
            tk.Label(
                card.inner,
                text=desc,
                bg=theme.SURFACE,
                fg=theme.TEXT_SECONDARY,
                font=theme.FONT_SMALL,
                anchor="w",
                justify="left",
                wraplength=240,
            ).pack(fill="x", pady=(6, 12))
            ModernButton(
                card.inner,
                text=btn_text,
                command=lambda t=target: self.navigate(t),
                variant="secondary",
                padx=12,
                pady=7,
                font=theme.FONT_SMALL_BOLD,
            ).pack(anchor="w")

        # Aktivitas Terakhir
        recent_card = Card(container, padding=(18, 16))
        recent_card.pack(fill="x")

        rec_header = tk.Frame(recent_card.inner, bg=theme.SURFACE)
        rec_header.pack(fill="x", pady=(0, 10))
        tk.Label(
            rec_header,
            text="Aktivitas Terbaru",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(side="left")

        ModernButton(
            rec_header,
            text="Lihat Semua Riwayat →",
            command=lambda: self.navigate("history"),
            variant="outline",
            padx=10,
            pady=5,
            font=theme.FONT_SMALL_BOLD,
        ).pack(side="right")

        self._recent_container = tk.Frame(recent_card.inner, bg=theme.SURFACE)
        self._recent_container.pack(fill="x")

    def on_show(self) -> None:
        summary = self.history.get_summary()
        self._stat_labels["total_operations"].configure(text=str(summary["total_operations"]))
        self._stat_labels["total_compressed_ops"].configure(
            text=str(summary["total_compressed_ops"])
        )
        self._stat_labels["total_bytes_saved"].configure(
            text=format_bytes(int(summary["total_bytes_saved"]))
        )
        self._stat_labels["avg_savings_pct"].configure(
            text=f"{float(summary['avg_savings_pct']):.1f}%"
        )

        if self._recent_container is None:
            return
        for child in self._recent_container.winfo_children():
            child.destroy()

        entries = self.history.load_entries()[:5]
        if not entries:
            tk.Label(
                self._recent_container,
                text="Belum ada aktivitas kompresi atau dekompresi. Mulai dengan menekan tombol di atas.",
                bg=theme.SURFACE,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_BODY,
                anchor="w",
                pady=10,
            ).pack(fill="x")
            return

        op_labels = {
            "compress_file": "Kompres File",
            "compress_folder": "Kompres Folder",
            "decompress_file": "Dekompres File",
            "decompress_folder": "Dekompres Folder",
        }

        for entry in entries:
            row = tk.Frame(
                self._recent_container,
                bg=theme.SURFACE_ALT,
                highlightbackground=theme.BORDER,
                highlightthickness=1,
            )
            row.pack(fill="x", pady=(0, 6))
            inner = tk.Frame(row, bg=theme.SURFACE_ALT)
            inner.pack(fill="x", padx=12, pady=8)

            op_name = op_labels.get(entry.get("operation", ""), "Operasi")
            src_name = Path(entry.get("source_path", "-")).name
            algo = entry.get("algorithm_name", "-")
            savings = float(entry.get("space_savings_pct", 0.0))
            ts = entry.get("timestamp", "-")

            tk.Label(
                inner,
                text=f"{op_name}  •  {src_name}",
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_BODY_BOLD,
                anchor="w",
            ).pack(side="left")

            tk.Label(
                inner,
                text=f"{algo}  |  Hemat {savings:.1f}%  |  {ts}",
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_SECONDARY,
                font=theme.FONT_SMALL,
                anchor="e",
            ).pack(side="right")
