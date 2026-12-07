"""Komponen GUI reusable untuk antarmuka KOMPRESS."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from kompress.algorithms import BaseAlgorithm, list_algorithms
from kompress.core.compressor import CompressionReport
from kompress.gui import theme
from kompress.utils.helpers import format_bytes_detailed


class Card(tk.Frame):
    """Kartu putih bersih dengan border halus."""

    def __init__(
        self,
        parent: tk.Misc,
        padding: tuple[int, int] = (18, 16),
        bg: str = theme.SURFACE,
        border_color: str = theme.BORDER,
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            bg=bg,
            highlightbackground=border_color,
            highlightthickness=1,
            bd=0,
            **kwargs,
        )
        self.inner = tk.Frame(self, bg=bg)
        self.inner.pack(fill="both", expand=True, padx=padding[0], pady=padding[1])


class ModernButton(tk.Button):
    """Tombol interaktif bergaya flat dengan efek hover."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], None] | None = None,
        variant: str = "primary",
        padx: int = 16,
        pady: int = 9,
        font: tuple = theme.FONT_BODY_BOLD,
        **kwargs,
    ) -> None:
        palettes = {
            "primary": (theme.ACCENT, "#FFFFFF", theme.ACCENT_HOVER),
            "navy": (theme.SIDEBAR_BG, "#FFFFFF", theme.SIDEBAR_ACTIVE),
            "secondary": (theme.ACCENT_LIGHT, theme.SIDEBAR_BG, "#D6EAFF"),
            "outline": (theme.SURFACE, theme.TEXT_PRIMARY, "#F1F5F9"),
            "danger": (theme.ERROR_BG, theme.ERROR_TEXT, "#FEE2E2"),
        }
        bg, fg, hover_bg = palettes.get(variant, palettes["primary"])
        self._normal_bg = bg
        self._hover_bg = hover_bg

        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            disabledforeground="#94A3B8",
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            font=font,
            cursor="hand2",
            highlightthickness=1 if variant == "outline" else 0,
            highlightbackground=theme.BORDER,
            **kwargs,
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _event: tk.Event) -> None:
        if str(self["state"]) != "disabled":
            self.configure(bg=self._hover_bg)

    def _on_leave(self, _event: tk.Event) -> None:
        self.configure(bg=self._normal_bg)


class NavButton(tk.Frame):
    """Tombol navigasi sidebar dengan indikator aktif di sisi kiri."""

    def __init__(
        self,
        parent: tk.Misc,
        icon: str,
        label: str,
        command: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=theme.SIDEBAR_BG, cursor="hand2")
        self._command = command
        self._active = False

        self.indicator = tk.Frame(self, bg=theme.SIDEBAR_BG, width=4)
        self.indicator.pack(side="left", fill="y")

        self.content = tk.Frame(self, bg=theme.SIDEBAR_BG)
        self.content.pack(side="left", fill="both", expand=True, padx=(12, 14), pady=10)

        self.icon_lbl = tk.Label(
            self.content,
            text=icon,
            bg=theme.SIDEBAR_BG,
            fg=theme.ACCENT_SKY,
            font=(theme.FONT_FAMILY, 11),
            width=2,
            anchor="center",
        )
        self.icon_lbl.pack(side="left", padx=(0, 8))

        self.text_lbl = tk.Label(
            self.content,
            text=label,
            bg=theme.SIDEBAR_BG,
            fg=theme.SIDEBAR_TEXT,
            font=theme.FONT_BODY,
            anchor="w",
        )
        self.text_lbl.pack(side="left", fill="x", expand=True)

        for widget in (self, self.indicator, self.content, self.icon_lbl, self.text_lbl):
            widget.bind("<Button-1>", self._handle_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _handle_click(self, _event: tk.Event) -> None:
        self._command()

    def _apply_bg(self, bg: str) -> None:
        self.configure(bg=bg)
        self.content.configure(bg=bg)
        self.icon_lbl.configure(bg=bg)
        self.text_lbl.configure(bg=bg)

    def _on_enter(self, _event: tk.Event) -> None:
        if not self._active:
            self._apply_bg(theme.SIDEBAR_HOVER)

    def _on_leave(self, _event: tk.Event) -> None:
        self._apply_bg(theme.SIDEBAR_ACTIVE if self._active else theme.SIDEBAR_BG)

    def set_active(self, active: bool) -> None:
        self._active = active
        if active:
            self.indicator.configure(bg=theme.ACCENT_SKY)
            self.text_lbl.configure(font=theme.FONT_BODY_BOLD, fg="#FFFFFF")
            self._apply_bg(theme.SIDEBAR_ACTIVE)
        else:
            self.indicator.configure(bg=theme.SIDEBAR_BG)
            self.text_lbl.configure(font=theme.FONT_BODY, fg=theme.SIDEBAR_TEXT)
            self._apply_bg(theme.SIDEBAR_BG)


class NotificationBanner(tk.Frame):
    """Banner notifikasi status (berhasil, gagal, peringatan, info)."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, bg=theme.BG_MAIN)
        self._box = tk.Frame(self, bg=theme.ACCENT_LIGHT, highlightthickness=1)
        self._accent = tk.Frame(self._box, width=5, bg=theme.ACCENT)
        self._accent.pack(side="left", fill="y")

        body = tk.Frame(self._box, bg=theme.ACCENT_LIGHT)
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)
        self._body = body

        self._title_lbl = tk.Label(
            body, text="", bg=theme.ACCENT_LIGHT, fg=theme.TEXT_PRIMARY, font=theme.FONT_BODY_BOLD, anchor="w"
        )
        self._title_lbl.pack(fill="x")

        self._msg_lbl = tk.Label(
            body,
            text="",
            bg=theme.ACCENT_LIGHT,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL,
            anchor="w",
            justify="left",
            wraplength=760,
        )
        self._msg_lbl.pack(fill="x", pady=(2, 0))

        self._close_btn = tk.Label(
            self._box,
            text="✕",
            bg=theme.ACCENT_LIGHT,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SMALL_BOLD,
            cursor="hand2",
            padx=10,
        )
        self._close_btn.pack(side="right", fill="y")
        self._close_btn.bind("<Button-1>", lambda _e: self.hide())

    def show(self, kind: str, title: str, message: str) -> None:
        styles = {
            "success": (theme.SUCCESS_BG, theme.SUCCESS_BORDER, theme.SUCCESS_ACCENT, theme.SUCCESS_TEXT),
            "error": (theme.ERROR_BG, theme.ERROR_BORDER, theme.ERROR_ACCENT, theme.ERROR_TEXT),
            "warning": (theme.WARNING_BG, theme.WARNING_BORDER, "#F59E0B", theme.WARNING_TEXT),
            "info": (theme.ACCENT_LIGHT, theme.ACCENT_BORDER, theme.ACCENT, theme.TEXT_PRIMARY),
        }
        bg, border, accent, fg = styles.get(kind, styles["info"])

        self._box.configure(bg=bg, highlightbackground=border)
        self._accent.configure(bg=accent)
        self._body.configure(bg=bg)
        self._title_lbl.configure(bg=bg, fg=fg, text=title)
        self._msg_lbl.configure(bg=bg, fg=fg, text=message)
        self._close_btn.configure(bg=bg, fg=fg)
        self._box.pack(fill="x", pady=(0, 12))

    def hide(self) -> None:
        self._box.pack_forget()


class AlgorithmSelector(tk.Frame):
    """Pemilih algoritma interaktif berupa 3 kartu (RLE, Huffman, LZ77)."""

    def __init__(self, parent: tk.Misc, default: str = "Huffman") -> None:
        super().__init__(parent, bg=theme.SURFACE)
        self.selected_var = tk.StringVar(value=default)
        self._cards: dict[str, tuple[tk.Frame, tk.Label, tk.Label, tk.Label]] = {}

        algorithms: list[BaseAlgorithm] = list_algorithms()
        badges = {
            "RLE": "Cepat • Data Repetitif",
            "Huffman": "Optimal • Statistik Frekuensi",
            "LZ77": "Kamus Geser • Teks & Dokumen",
        }

        for idx, algo in enumerate(algorithms):
            self.columnconfigure(idx, weight=1, uniform="algo")
            card = tk.Frame(
                self,
                bg=theme.SURFACE_ALT,
                highlightbackground=theme.BORDER,
                highlightthickness=2,
                cursor="hand2",
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))

            inner = tk.Frame(card, bg=theme.SURFACE_ALT)
            inner.pack(fill="both", expand=True, padx=12, pady=10)

            top_row = tk.Frame(inner, bg=theme.SURFACE_ALT)
            top_row.pack(fill="x")

            title_lbl = tk.Label(
                top_row,
                text=algo.name,
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_CARD_TITLE,
                anchor="w",
            )
            title_lbl.pack(side="left")

            badge_lbl = tk.Label(
                top_row,
                text=badges.get(algo.name, ""),
                bg=theme.ACCENT_LIGHT,
                fg=theme.SIDEBAR_BG,
                font=(theme.FONT_FAMILY, 8, "bold"),
                padx=6,
                pady=2,
            )
            badge_lbl.pack(side="right")

            desc_lbl = tk.Label(
                inner,
                text=algo.short_description,
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_SECONDARY,
                font=theme.FONT_SMALL,
                anchor="w",
                justify="left",
                wraplength=220,
            )
            desc_lbl.pack(fill="x", pady=(6, 0))

            for w in (card, inner, top_row, title_lbl, badge_lbl, desc_lbl):
                w.bind("<Button-1>", lambda _e, name=algo.name: self.select(name))

            self._cards[algo.name] = (card, inner, top_row, title_lbl)
            # Simpan referensi tambahan agar warna latar belakang ikut diperbarui
            card._desc_lbl = desc_lbl  # type: ignore[attr-defined]

        self.select(default)

    def select(self, name: str) -> None:
        self.selected_var.set(name)
        for algo_name, (card, inner, top_row, title_lbl) in self._cards.items():
            desc_lbl = card._desc_lbl  # type: ignore[attr-defined]
            if algo_name == name:
                bg = theme.ACCENT_LIGHT
                border = theme.ACCENT
                fg = theme.SIDEBAR_BG
            else:
                bg = theme.SURFACE_ALT
                border = theme.BORDER
                fg = theme.TEXT_PRIMARY

            card.configure(bg=bg, highlightbackground=border)
            inner.configure(bg=bg)
            top_row.configure(bg=bg)
            title_lbl.configure(bg=bg, fg=fg)
            desc_lbl.configure(bg=bg)

    def get(self) -> str:
        return self.selected_var.get()


class ComparisonMetricsCard(Card):
    """Kartu metrik perbandingan kompresi sesuai seluruh poin wajib."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        header = tk.Frame(self.inner, bg=theme.SURFACE)
        header.pack(fill="x", pady=(0, 10))

        tk.Label(
            header,
            text="Informasi Perbandingan Kompresi",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(side="left")

        self._status_badge = tk.Label(
            header,
            text="Menunggu Proses",
            bg="#EEF2F6",
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SMALL_BOLD,
            padx=8,
            pady=3,
        )
        self._status_badge.pack(side="right")

        grid = tk.Frame(self.inner, bg=theme.SURFACE)
        grid.pack(fill="x")
        for col in range(3):
            grid.columnconfigure(col, weight=1, uniform="metric")

        self._value_labels: dict[str, tk.Label] = {}
        fields = [
            ("original_size", "Ukuran File Asli"),
            ("compressed_size", "Ukuran Hasil Kompresi"),
            ("ratio", "Rasio Kompresi"),
            ("savings", "Penghematan Ukuran"),
            ("elapsed", "Waktu Kompresi"),
            ("algorithm", "Algoritma Digunakan"),
        ]

        for idx, (key, title) in enumerate(fields):
            r, c = divmod(idx, 3)
            box = tk.Frame(
                grid,
                bg=theme.SURFACE_ALT,
                highlightbackground=theme.BORDER,
                highlightthickness=1,
            )
            box.grid(row=r, column=c, sticky="nsew", padx=(0 if c == 0 else 8, 0), pady=(0, 8))
            inner_box = tk.Frame(box, bg=theme.SURFACE_ALT)
            inner_box.pack(fill="both", expand=True, padx=12, pady=10)

            tk.Label(
                inner_box,
                text=title,
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_MUTED,
                font=theme.FONT_SMALL,
                anchor="w",
            ).pack(fill="x")

            val_lbl = tk.Label(
                inner_box,
                text="-",
                bg=theme.SURFACE_ALT,
                fg=theme.TEXT_PRIMARY,
                font=theme.FONT_BODY_BOLD,
                anchor="w",
            )
            val_lbl.pack(fill="x", pady=(4, 0))
            self._value_labels[key] = val_lbl

        self._extra_lbl = tk.Label(
            self.inner,
            text="",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL,
            anchor="w",
        )
        self._extra_lbl.pack(fill="x", pady=(4, 0))

    def update_report(self, report: CompressionReport) -> None:
        self._status_badge.configure(
            text="Terverifikasi ✓",
            bg=theme.SUCCESS_BG,
            fg=theme.SUCCESS_TEXT,
        )
        self._value_labels["original_size"].configure(
            text=format_bytes_detailed(report.original_size)
        )
        self._value_labels["compressed_size"].configure(
            text=format_bytes_detailed(report.compressed_size)
        )
        self._value_labels["ratio"].configure(text=f"{report.compression_ratio_pct:.2f}%")

        savings = report.space_savings_pct
        if savings > 0:
            savings_text = f"{savings:.2f}% lebih hemat"
            savings_fg = theme.SUCCESS_TEXT
        elif savings < 0:
            savings_text = f"{savings:.2f}% (ekspansi +{abs(savings):.2f}%)"
            savings_fg = theme.WARNING_TEXT
        else:
            savings_text = "0.00%"
            savings_fg = theme.TEXT_PRIMARY

        self._value_labels["savings"].configure(text=savings_text, fg=savings_fg)
        self._value_labels["elapsed"].configure(text=f"{report.elapsed_seconds:.4f} detik")
        self._value_labels["algorithm"].configure(text=report.algorithm_name)

        if report.folder_count > 0:
            self._extra_lbl.configure(
                text=(
                    f"Cakupan: {report.file_count} berkas dalam {report.folder_count} folder  •  "
                    f"Output: {report.output_path}"
                )
            )
        else:
            self._extra_lbl.configure(text=f"Output: {report.output_path}")

    def reset(self) -> None:
        self._status_badge.configure(
            text="Menunggu Proses",
            bg="#EEF2F6",
            fg=theme.TEXT_MUTED,
        )
        for lbl in self._value_labels.values():
            lbl.configure(text="-", fg=theme.TEXT_PRIMARY)
        self._extra_lbl.configure(text="")


class ScrollablePage(tk.Frame):
    """Wadah halaman dengan scrollbar vertikal otomatis dan dukungan roda tetikus."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, bg=theme.BG_MAIN)
        self.canvas = tk.Canvas(self, bg=theme.BG_MAIN, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.body = tk.Frame(self.canvas, bg=theme.BG_MAIN)

        self._window_id = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.body.bind("<Configure>", self._on_body_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_body_configure(self, _event: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self._window_id, width=event.width)

    def _bind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event: tk.Event) -> None:
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
