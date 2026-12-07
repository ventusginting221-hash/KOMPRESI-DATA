"""Jendela utama aplikasi desktop KOMPRESS dengan navigasi sidebar."""

from __future__ import annotations

import tkinter as tk

from kompress import __version__
from kompress.core.compressor import CompressionService
from kompress.core.history import HistoryManager
from kompress.gui import theme
from kompress.gui.pages import (
    AboutPage,
    AlgorithmsPage,
    CompressFilePage,
    CompressFolderPage,
    DashboardPage,
    DecompressPage,
    HistoryPage,
)
from kompress.gui.widgets import NavButton


class KompressApp(tk.Tk):
    """Aplikasi utama KOMPRESS – Aplikasi Kompresi Berkas."""

    def __init__(self) -> None:
        theme.enable_windows_dpi_awareness()
        super().__init__()

        self.title("KOMPRESS – Aplikasi Kompresi Berkas")
        self.geometry("1160x740")
        self.minsize(960, 620)
        self.configure(bg=theme.BG_MAIN)

        theme.configure_ttk_styles(self)

        self.service = CompressionService()
        self.history = HistoryManager()

        self._nav_buttons: dict[str, NavButton] = {}
        self._pages: dict[str, tk.Frame] = {}
        self._current_page_key: str | None = None

        self._build_layout()
        self.navigate("dashboard")

    def _build_layout(self) -> None:
        # Sidebar Navigasi Kiri (Biru Tua)
        sidebar = tk.Frame(self, bg=theme.SIDEBAR_BG, width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Header Brand di Sidebar
        brand_frame = tk.Frame(sidebar, bg=theme.SIDEBAR_BG)
        brand_frame.pack(fill="x", padx=18, pady=(20, 16))

        logo_row = tk.Frame(brand_frame, bg=theme.SIDEBAR_BG)
        logo_row.pack(fill="x")

        badge = tk.Canvas(
            logo_row, width=36, height=36, bg=theme.ACCENT, highlightthickness=0
        )
        badge.pack(side="left", padx=(0, 10))
        badge.create_text(
            18, 18, text="K", fill="#FFFFFF", font=(theme.FONT_FAMILY, 16, "bold")
        )

        title_col = tk.Frame(logo_row, bg=theme.SIDEBAR_BG)
        title_col.pack(side="left", fill="x")
        tk.Label(
            title_col,
            text="KOMPRESS",
            bg=theme.SIDEBAR_BG,
            fg="#FFFFFF",
            font=theme.FONT_BRAND,
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            title_col,
            text="Kompresi Berkas .kres",
            bg=theme.SIDEBAR_BG,
            fg=theme.ACCENT_SKY,
            font=theme.FONT_SMALL,
            anchor="w",
        ).pack(fill="x")

        tk.Frame(sidebar, bg=theme.SIDEBAR_BORDER, height=1).pack(
            fill="x", padx=16, pady=(0, 12)
        )

        tk.Label(
            sidebar,
            text="MENU UTAMA",
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_MUTED,
            font=(theme.FONT_FAMILY, 8, "bold"),
            anchor="w",
            padx=20,
        ).pack(fill="x", pady=(0, 6))

        nav_items = [
            ("dashboard", "⊞", "Dashboard"),
            ("compress_file", "⇪", "Kompres File"),
            ("decompress", "⇩", "Dekompres File"),
            ("compress_folder", "▤", "Kompres Folder"),
            ("history", "◷", "Riwayat Kompresi"),
        ]

        for key, icon, label in nav_items:
            btn = NavButton(
                sidebar,
                icon=icon,
                label=label,
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", pady=1)
            self._nav_buttons[key] = btn

        tk.Frame(sidebar, bg=theme.SIDEBAR_BORDER, height=1).pack(
            fill="x", padx=16, pady=12
        )

        tk.Label(
            sidebar,
            text="INFORMASI",
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_MUTED,
            font=(theme.FONT_FAMILY, 8, "bold"),
            anchor="w",
            padx=20,
        ).pack(fill="x", pady=(0, 6))

        info_items = [
            ("algorithms", "❖", "Informasi Algoritma"),
            ("about", "ⓘ", "Tentang Aplikasi"),
        ]

        for key, icon, label in info_items:
            btn = NavButton(
                sidebar,
                icon=icon,
                label=label,
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", pady=1)
            self._nav_buttons[key] = btn

        # Footer Sidebar
        footer = tk.Frame(sidebar, bg=theme.SIDEBAR_BG)
        footer.pack(side="bottom", fill="x", padx=18, pady=16)
        tk.Frame(footer, bg=theme.SIDEBAR_BORDER, height=1).pack(fill="x", pady=(0, 10))
        tk.Label(
            footer,
            text=f"Versi {__version__}  •  RLE | Huffman | LZ77",
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_MUTED,
            font=(theme.FONT_FAMILY, 8),
            anchor="w",
        ).pack(fill="x")

        # Konten Utama
        self.content_area = tk.Frame(self, bg=theme.BG_MAIN)
        self.content_area.pack(side="right", fill="both", expand=True)

        self._pages = {
            "dashboard": DashboardPage(
                self.content_area, history=self.history, navigate=self.navigate
            ),
            "compress_file": CompressFilePage(
                self.content_area,
                service=self.service,
                history=self.history,
                on_activity=self._refresh_dashboard_if_needed,
            ),
            "decompress": DecompressPage(
                self.content_area,
                service=self.service,
                history=self.history,
                on_activity=self._refresh_dashboard_if_needed,
            ),
            "compress_folder": CompressFolderPage(
                self.content_area,
                service=self.service,
                history=self.history,
                on_activity=self._refresh_dashboard_if_needed,
            ),
            "history": HistoryPage(self.content_area, history=self.history),
            "algorithms": AlgorithmsPage(self.content_area),
            "about": AboutPage(self.content_area),
        }

        for page in self._pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def navigate(self, key: str) -> None:
        if key not in self._pages:
            return
        self._current_page_key = key

        for nav_key, btn in self._nav_buttons.items():
            btn.set_active(nav_key == key)

        page = self._pages[key]
        page.tkraise()
        on_show = getattr(page, "on_show", None)
        if callable(on_show):
            on_show()

    def _refresh_dashboard_if_needed(self) -> None:
        if self._current_page_key == "dashboard":
            self._pages["dashboard"].on_show()  # type: ignore[attr-defined]


def run_app() -> None:
    """Menjalankan aplikasi GUI KOMPRESS."""
    app = KompressApp()
    app.mainloop()
