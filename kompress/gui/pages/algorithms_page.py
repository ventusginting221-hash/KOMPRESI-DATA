"""Halaman Informasi Algoritma (RLE, Huffman Coding, dan LZ77)."""

from __future__ import annotations

import tkinter as tk

from kompress.gui import theme
from kompress.gui.widgets import Card, ScrollablePage


class AlgorithmsPage(ScrollablePage):
    """Menjelaskan cara kerja, karakteristik, dan perbandingan algoritma."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            container,
            text="Informasi Algoritma Kompresi",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            container,
            text="Seluruh algoritma di KOMPRESS diimplementasikan secara mandiri (lossless) tanpa library kompresi siap pakai.",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 16))

        algo_details = [
            (
                "1. RLE (Run Length Encoding)",
                "Kompresi Berbasis Pengulangan Berurutan",
                (
                    "RLE bekerja dengan mengganti deretan byte identik yang muncul berturut-turut (run) "
                    "menjadi satu nilai panjang pengulangan dan nilai byte tersebut. Pada KOMPRESS, digunakan "
                    "skema RLE gaya PackBits berbasis byte kontrol: byte kontrol 128..255 menandakan pengulangan "
                    "3..130 byte identik (disimpan hanya 2 byte), sedangkan 0..127 menandakan 1..128 byte literal "
                    "non-berulang agar data acak tidak membengkak dua kali lipat."
                ),
                "Contoh: AAAAAABBC  →  [Repeat 6× 'A'] [Literal 3: 'B','B','C']",
                "Kelebihan: Sangat cepat (kompleksitas waktu O(n)), hemat memori.\n"
                "Cocok untuk: Gambar bitmap sederhana, data sensor konstan, berkas berpola repetitif.",
            ),
            (
                "2. Huffman Coding",
                "Kompresi Entropi Berbasis Pohon Biner Frekuensi",
                (
                    "Huffman Coding menghitung frekuensi kemunculan setiap byte (0–255) di dalam berkas, lalu "
                    "membangun pohon biner Huffman menggunakan min-heap. Karakter/byte yang paling sering muncul "
                    "mendapat kode bit terpendek, sedangkan byte yang jarang muncul mendapat kode bit lebih panjang. "
                    "Karena kode bersifat prefix-free (tidak ada kode yang menjadi awalan kode lain), dekompresi "
                    "dapat memulihkan seluruh bit menjadi data asli 100% akurat."
                ),
                "Contoh: 'ABRACADABRA' → 'A' (frekuensi tertinggi) disandikan dengan 1 bit '0', huruf jarang 2–4 bit.",
                "Kelebihan: Kode prefiks optimal secara statistik per simbol.\n"
                "Cocok untuk: Berkas teks, log, JSON/XML, dokumen dengan distribusi karakter tidak merata.",
            ),
            (
                "3. LZ77 (Lempel-Ziv 77)",
                "Kompresi Berbasis Kamus & Sliding Window",
                (
                    "LZ77 memindai data menggunakan jendela geser (sliding window 4.096 byte ke belakang) dan "
                    "lookahead buffer. Ketika urutan byte (minimal 3 byte) ditemukan pernah muncul sebelumnya di "
                    "dalam jendela, urutan tersebut diganti menjadi token referensi 2-byte berisi (jarak, panjang). "
                    "Token dikelompokkan per 8 item dengan 1 byte flag untuk membedakan byte literal dan token referensi."
                ),
                "Contoh: 'kompress_kompress' → 'kompress_' + referensi (jarak=9, panjang=8).",
                "Kelebihan: Menangkap pengulangan frasa, kata, dan pola struktural multi-byte.\n"
                "Cocok untuk: Source code, dokumen teks panjang, CSV, HTML, dan banyak berkas biner terstruktur.",
            ),
        ]

        for title, subtitle, desc, example, summary in algo_details:
            card = Card(container)
            card.pack(fill="x", pady=(0, 14))

            top = tk.Frame(card.inner, bg=theme.SURFACE)
            top.pack(fill="x")
            tk.Label(
                top,
                text=title,
                bg=theme.SURFACE,
                fg=theme.SIDEBAR_BG,
                font=theme.FONT_SECTION,
                anchor="w",
            ).pack(side="left")
            tk.Label(
                top,
                text=subtitle,
                bg=theme.ACCENT_LIGHT,
                fg=theme.SIDEBAR_BG,
                font=theme.FONT_SMALL_BOLD,
                padx=8,
                pady=3,
            ).pack(side="right")

            tk.Label(
                card.inner,
                text=desc,
                bg=theme.SURFACE,
                fg=theme.TEXT_SECONDARY,
                font=theme.FONT_BODY,
                anchor="w",
                justify="left",
                wraplength=760,
            ).pack(fill="x", pady=(8, 8))

            ex_box = tk.Label(
                card.inner,
                text=example,
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_MONO,
                anchor="w",
                padx=10,
                pady=8,
                highlightthickness=1,
                highlightbackground=theme.BORDER,
            )
            ex_box.pack(fill="x", pady=(0, 8))

            tk.Label(
                card.inner,
                text=summary,
                bg=theme.SURFACE,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_SMALL,
                anchor="w",
                justify="left",
                wraplength=760,
            ).pack(fill="x")

        # Tabel Perbandingan Singkat
        cmp_card = Card(container)
        cmp_card.pack(fill="x")

        tk.Label(
            cmp_card.inner,
            text="Ringkasan Perbandingan",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        rows = [
            ("Algoritma", "Prinsip Kerja", "Kecepatan", "Data Paling Optimal"),
            ("RLE", "Pengulangan byte berurutan", "Sangat Cepat", "Data repetitif homogen"),
            ("Huffman", "Pohon frekuensi bit variabel", "Cepat", "Teks & distribusi simbol miring"),
            ("LZ77", "Sliding window & referensi pola", "Sedang–Cepat", "Kode sumber, dokumen, pola berulang"),
        ]

        grid = tk.Frame(cmp_card.inner, bg=theme.SURFACE)
        grid.pack(fill="x")
        for c in range(4):
            grid.columnconfigure(c, weight=1)

        for r_idx, row in enumerate(rows):
            is_header = r_idx == 0
            bg = "#EAF2FB" if is_header else (theme.SURFACE if r_idx % 2 == 1 else theme.SURFACE_ALT)
            font = theme.FONT_SMALL_BOLD if is_header else theme.FONT_SMALL
            for c_idx, val in enumerate(row):
                tk.Label(
                    grid,
                    text=val,
                    bg=bg,
                    fg=theme.TEXT_PRIMARY,
                    font=font,
                    anchor="w",
                    padx=10,
                    pady=8,
                    highlightthickness=1,
                    highlightbackground=theme.BORDER,
                ).grid(row=r_idx, column=c_idx, sticky="nsew")
