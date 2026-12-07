"""Tema warna, tipografi, dan konfigurasi style Tkinter untuk KOMPRESS."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# Palet Warna: Biru Tua, Putih, dan Aksen Biru Muda
SIDEBAR_BG = "#0F2942"
SIDEBAR_HOVER = "#193A5A"
SIDEBAR_ACTIVE = "#1E4B75"
SIDEBAR_BORDER = "#1F3F5E"
SIDEBAR_TEXT = "#F1F5F9"
SIDEBAR_MUTED = "#93B4D4"

ACCENT = "#2589F5"
ACCENT_HOVER = "#1B74D8"
ACCENT_SKY = "#38BDF8"
ACCENT_LIGHT = "#EBF5FF"
ACCENT_BORDER = "#B6DAFE"

BG_MAIN = "#F4F8FC"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F8FBFF"
BORDER = "#D9E4F0"

TEXT_PRIMARY = "#0F2537"
TEXT_SECONDARY = "#425B76"
TEXT_MUTED = "#6B8299"

SUCCESS_BG = "#ECFDF5"
SUCCESS_BORDER = "#A7F3D0"
SUCCESS_TEXT = "#065F46"
SUCCESS_ACCENT = "#10B981"

WARNING_BG = "#FFFBEB"
WARNING_BORDER = "#FDE68A"
WARNING_TEXT = "#92400E"

ERROR_BG = "#FEF2F2"
ERROR_BORDER = "#FECACA"
ERROR_TEXT = "#991B1B"
ERROR_ACCENT = "#DC2626"

FONT_FAMILY = "Segoe UI"
FONT_BRAND = (FONT_FAMILY, 16, "bold")
FONT_TITLE = (FONT_FAMILY, 19, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 10)
FONT_SECTION = (FONT_FAMILY, 12, "bold")
FONT_CARD_TITLE = (FONT_FAMILY, 11, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)
FONT_SMALL_BOLD = (FONT_FAMILY, 9, "bold")
FONT_STAT = (FONT_FAMILY, 18, "bold")
FONT_MONO = ("Consolas", 9)


def enable_windows_dpi_awareness() -> None:
    """Mengaktifkan rendering tajam pada layar High-DPI Windows."""
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def configure_ttk_styles(root: tk.Misc) -> None:
    """Mengatur tampilan widget ttk agar selaras dengan palet biru-putih modern."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "Kompress.Horizontal.TProgressbar",
        troughcolor="#E2ECF7",
        background=ACCENT,
        bordercolor="#E2ECF7",
        lightcolor=ACCENT_SKY,
        darkcolor=ACCENT,
        thickness=12,
    )

    style.configure(
        "Kompress.Treeview",
        background=SURFACE,
        foreground=TEXT_PRIMARY,
        fieldbackground=SURFACE,
        borderwidth=0,
        rowheight=34,
        font=FONT_SMALL,
    )
    style.configure(
        "Kompress.Treeview.Heading",
        background="#EAF2FB",
        foreground=TEXT_PRIMARY,
        borderwidth=0,
        relief="flat",
        font=FONT_SMALL_BOLD,
        padding=(8, 8),
    )
    style.map(
        "Kompress.Treeview",
        background=[("selected", ACCENT_LIGHT)],
        foreground=[("selected", TEXT_PRIMARY)],
    )
    style.map(
        "Kompress.Treeview.Heading",
        background=[("active", "#DCE9F8")],
    )

    style.configure(
        "Kompress.TCombobox",
        fieldbackground=SURFACE,
        background=SURFACE,
        foreground=TEXT_PRIMARY,
        bordercolor=BORDER,
        padding=6,
    )
