"""Halaman Tentang Aplikasi KOMPRESS."""

from __future__ import annotations

import platform
import tkinter as tk

from kompress import __version__
from kompress.gui import theme
from kompress.gui.widgets import Card, ScrollablePage


class AboutPage(ScrollablePage):
    """Menampilkan informasi aplikasi, spesifikasi format .kres, dan keamanan."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            container,
            text="Tentang Aplikasi",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x", pady=(0, 14))

        hero = Card(container, bg=theme.SIDEBAR_BG, border_color=theme.SIDEBAR_BG, padding=(22, 20))
        hero.pack(fill="x", pady=(0, 14))

        tk.Label(
            hero.inner,
            text=f"KOMPRESS v{__version__}",
            bg=theme.SIDEBAR_BG,
            fg="#FFFFFF",
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            hero.inner,
            text="Aplikasi Desktop Kompresi dan Dekompresi Berkas Berbasis Python & Algoritma Mandiri",
            bg=theme.SIDEBAR_BG,
            fg=theme.ACCENT_SKY,
            font=theme.FONT_BODY_BOLD,
            anchor="w",
        ).pack(fill="x", pady=(4, 6))
        tk.Label(
            hero.inner,
            text=f"Berjalan di Python {platform.python_version()} ({platform.system()} {platform.release()}) • GUI Tkinter",
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_MUTED,
            font=theme.FONT_SMALL,
            anchor="w",
        ).pack(fill="x")

        spec_card = Card(container)
        spec_card.pack(fill="x", pady=(0, 14))
        tk.Label(
            spec_card.inner,
            text="Spesifikasi Format Kontainer .kres",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        spec_text = (
            "1. Magic Header (4 byte): 'KRES' untuk identifikasi format resmi KOMPRESS.\n"
            "2. Versi Format (1 byte) & Mode (1 byte): Mendukung Berkas Tunggal maupun Arsip Folder.\n"
            "3. ID Algoritma (1 byte): 1 = RLE, 2 = Huffman Coding, 3 = LZ77.\n"
            "4. Metadata JSON (UTF-8): Menyimpan nama asli, ekstensi, struktur subfolder, ukuran asli, dan SHA-256 per berkas.\n"
            "5. Payload Terkompresi: Aliran byte hasil kompresi mandiri.\n"
            "6. Footer Checksum SHA-256 (32 byte): Memastikan berkas .kres tidak rusak atau terpotong sebelum didekompresi."
        )
        tk.Label(
            spec_card.inner,
            text=spec_text,
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
            justify="left",
            wraplength=760,
        ).pack(fill="x")

        sec_card = Card(container)
        sec_card.pack(fill="x")
        tk.Label(
            sec_card.inner,
            text="Jaminan Keamanan & Validasi",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        sec_text = (
            "• Berkas dan folder asli tidak pernah diubah atau dihapus saat proses kompresi.\n"
            "• Validasi integritas ketat (magic header + JSON schema + SHA-256) sebelum dan sesudah dekompresi.\n"
            "• Proteksi anti path-traversal saat mengekstrak arsip folder.\n"
            "• Konfirmasi pengguna selalu diminta sebelum menimpa berkas atau folder yang sudah ada."
        )
        tk.Label(
            sec_card.inner,
            text=sec_text,
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
            justify="left",
            wraplength=760,
        ).pack(fill="x")
