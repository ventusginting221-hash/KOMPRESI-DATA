"""Halaman Kompres File Tunggal (.kres)."""

from __future__ import annotations

import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from kompress.core.compressor import CompressionReport, CompressionService
from kompress.core.history import HistoryManager
from kompress.gui import theme
from kompress.gui.widgets import (
    AlgorithmSelector,
    Card,
    ComparisonMetricsCard,
    ModernButton,
    NotificationBanner,
    ScrollablePage,
)
from kompress.utils.helpers import format_bytes_detailed


class CompressFilePage(ScrollablePage):
    """Menu untuk mengompresi satu berkas menjadi berkas .kres."""

    def __init__(
        self,
        parent: tk.Misc,
        service: CompressionService,
        history: HistoryManager,
        on_activity: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.service = service
        self.history = history
        self.on_activity = on_activity

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Siap mengompresi berkas.")
        self._is_running = False
        self._last_output_dir: Path | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            container,
            text="Kompres File",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            container,
            text="Pilih satu berkas dari komputer Anda untuk dikompresi menjadi berkas .kres tanpa mengubah berkas asli.",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 14))

        self.banner = NotificationBanner(container)
        self.banner.pack(fill="x")

        # Kartu pemilihan berkas
        file_card = Card(container)
        file_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            file_card.inner,
            text="1. Pilih Berkas Sumber & Lokasi Output (.kres)",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        # Input path
        tk.Label(
            file_card.inner,
            text="Berkas Asli:",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        in_row = tk.Frame(file_card.inner, bg=theme.SURFACE)
        in_row.pack(fill="x", pady=(4, 6))
        self.input_entry = tk.Entry(
            in_row,
            textvariable=self.input_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        )
        self.input_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            in_row,
            text="Pilih Berkas...",
            command=self._browse_input,
            variant="secondary",
            padx=14,
            pady=7,
        ).pack(side="right")

        self.file_info_lbl = tk.Label(
            file_card.inner,
            text="Belum ada berkas dipilih.",
            bg=theme.SURFACE,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SMALL,
            anchor="w",
        )
        self.file_info_lbl.pack(fill="x", pady=(0, 10))

        # Output path
        tk.Label(
            file_card.inner,
            text="Simpan Hasil Kompresi (.kres):",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        out_row = tk.Frame(file_card.inner, bg=theme.SURFACE)
        out_row.pack(fill="x", pady=(4, 0))
        self.output_entry = tk.Entry(
            out_row,
            textvariable=self.output_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        )
        self.output_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            out_row,
            text="Ubah Lokasi...",
            command=self._browse_output,
            variant="outline",
            padx=14,
            pady=7,
        ).pack(side="right")

        # Kartu pemilihan algoritma
        algo_card = Card(container)
        algo_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            algo_card.inner,
            text="2. Pilih Algoritma Kompresi",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        self.algo_selector = AlgorithmSelector(algo_card.inner, default="Huffman")
        self.algo_selector.pack(fill="x")

        # Kartu proses & progress bar
        proc_card = Card(container)
        proc_card.pack(fill="x", pady=(0, 14))

        top_proc = tk.Frame(proc_card.inner, bg=theme.SURFACE)
        top_proc.pack(fill="x", pady=(0, 10))

        self.run_btn = ModernButton(
            top_proc,
            text="⇪  Mulai Kompresi",
            command=self._start_compress,
            variant="primary",
            padx=20,
            pady=10,
        )
        self.run_btn.pack(side="left")

        self.open_folder_btn = ModernButton(
            top_proc,
            text="Buka Folder Output",
            command=self._open_output_folder,
            variant="outline",
            padx=14,
            pady=10,
        )
        self.open_folder_btn.pack(side="left", padx=(10, 0))
        self.open_folder_btn.configure(state="disabled")

        self.progress = ttk.Progressbar(
            proc_card.inner,
            style="Kompress.Horizontal.TProgressbar",
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill="x", pady=(0, 6))

        tk.Label(
            proc_card.inner,
            textvariable=self.status_var,
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL,
            anchor="w",
        ).pack(fill="x")

        # Kartu metrik perbandingan
        self.metrics_card = ComparisonMetricsCard(container)
        self.metrics_card.pack(fill="x")

    def _browse_input(self) -> None:
        path_str = filedialog.askopenfilename(title="Pilih Berkas untuk Dikompresi")
        if not path_str:
            return
        src = Path(path_str)
        self.input_var.set(str(src))
        default_out = src.with_name(src.name + ".kres")
        self.output_var.set(str(default_out))

        size = src.stat().st_size
        self.file_info_lbl.configure(
            text=f"Nama: {src.name}  •  Ukuran: {format_bytes_detailed(size)}",
            fg=theme.TEXT_SECONDARY,
        )
        self.banner.hide()

    def _browse_output(self) -> None:
        initial = self.output_var.get().strip()
        initial_dir = str(Path(initial).parent) if initial else None
        initial_file = Path(initial).name if initial else "hasil.kres"
        path_str = filedialog.asksaveasfilename(
            title="Simpan Berkas Kompresi (.kres)",
            defaultextension=".kres",
            initialdir=initial_dir,
            initialfile=initial_file,
            filetypes=[("KOMPRESS Archive", "*.kres")],
        )
        if path_str:
            out = Path(path_str)
            if out.suffix.lower() != ".kres":
                out = out.with_name(out.name + ".kres")
            self.output_var.set(str(out))

    def _start_compress(self) -> None:
        if self._is_running:
            return

        src_text = self.input_var.get().strip()
        out_text = self.output_var.get().strip()
        if not src_text:
            self.banner.show("warning", "Berkas Belum Dipilih", "Silakan pilih berkas sumber terlebih dahulu.")
            return

        src = Path(src_text)
        if not src.exists() or not src.is_file():
            self.banner.show("error", "Berkas Tidak Ditemukan", f"Berkas tidak valid: {src}")
            return

        if not out_text:
            out = src.with_name(src.name + ".kres")
            self.output_var.set(str(out))
        else:
            out = Path(out_text)
            if out.suffix.lower() != ".kres":
                out = out.with_name(out.name + ".kres")
                self.output_var.set(str(out))

        overwrite = False
        if out.exists():
            agree = messagebox.askyesno(
                "Konfirmasi Timpa Berkas",
                f"Berkas '{out.name}' sudah ada di lokasi tujuan.\nApakah Anda ingin menimpanya?",
            )
            if not agree:
                self.status_var.set("Kompresi dibatalkan oleh pengguna (berkas tidak ditimpa).")
                return
            overwrite = True

        algo_name = self.algo_selector.get()
        self._set_running(True)
        self.banner.hide()
        self.metrics_card.reset()
        self.progress["value"] = 0
        self.status_var.set("Memulai kompresi...")

        def worker() -> None:
            try:
                report = self.service.compress_file(
                    input_path=src,
                    output_path=out,
                    algorithm_name=algo_name,
                    overwrite=overwrite,
                    progress_cb=lambda pct, msg: self.after(
                        0, self._update_progress, pct, msg
                    ),
                )
                self.history.add_report(report)
                self.after(0, self._on_success, report)
            except Exception as exc:
                self.after(0, self._on_error, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _set_running(self, running: bool) -> None:
        self._is_running = running
        self.run_btn.configure(state="disabled" if running else "normal")

    def _update_progress(self, pct: float, msg: str) -> None:
        self.progress["value"] = pct
        self.status_var.set(msg)

    def _on_success(self, report: CompressionReport) -> None:
        self._set_running(False)
        self._last_output_dir = Path(report.output_path).parent
        self.open_folder_btn.configure(state="normal")
        self.metrics_card.update_report(report)
        self.banner.show(
            "success",
            "Kompresi Berkas Berhasil!",
            f"Berkas '{Path(report.source_path).name}' berhasil dikompresi dengan {report.algorithm_name} "
            f"ke '{Path(report.output_path).name}' dalam {report.elapsed_seconds:.4f} detik. Berkas asli tetap aman.",
        )
        if self.on_activity:
            self.on_activity()

    def _on_error(self, error_msg: str) -> None:
        self._set_running(False)
        self.progress["value"] = 0
        self.status_var.set("Kompresi gagal.")
        self.banner.show("error", "Kompresi Gagal", error_msg)
        messagebox.showerror("Kompresi Gagal", error_msg)

    def _open_output_folder(self) -> None:
        if self._last_output_dir and self._last_output_dir.exists():
            os.startfile(str(self._last_output_dir))
