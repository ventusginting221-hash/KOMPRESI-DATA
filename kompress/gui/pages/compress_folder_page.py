"""Halaman Kompres Folder (.kres dengan struktur folder utuh)."""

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


class CompressFolderPage(ScrollablePage):
    """Menu untuk mengompresi satu folder beserta seluruh subfoldernya."""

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

        self.folder_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Siap mengompresi folder.")
        self._is_running = False
        self._last_output_dir: Path | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            container,
            text="Kompres Folder",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            container,
            text="Kompres banyak berkas sekaligus dalam satu folder sambil mempertahankan struktur subfolder secara utuh.",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 14))

        self.banner = NotificationBanner(container)
        self.banner.pack(fill="x")

        folder_card = Card(container)
        folder_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            folder_card.inner,
            text="1. Pilih Folder Sumber & File Arsip .kres",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        tk.Label(
            folder_card.inner,
            text="Folder Sumber:",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        in_row = tk.Frame(folder_card.inner, bg=theme.SURFACE)
        in_row.pack(fill="x", pady=(4, 6))
        tk.Entry(
            in_row,
            textvariable=self.folder_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        ).pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            in_row,
            text="Pilih Folder...",
            command=self._browse_folder,
            variant="secondary",
            padx=14,
            pady=7,
        ).pack(side="right")

        self.folder_info_lbl = tk.Label(
            folder_card.inner,
            text="Belum ada folder dipilih.",
            bg=theme.SURFACE,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SMALL,
            anchor="w",
        )
        self.folder_info_lbl.pack(fill="x", pady=(0, 10))

        tk.Label(
            folder_card.inner,
            text="Simpan Arsip Folder (.kres):",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        out_row = tk.Frame(folder_card.inner, bg=theme.SURFACE)
        out_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            out_row,
            textvariable=self.output_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        ).pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            out_row,
            text="Ubah Lokasi...",
            command=self._browse_output,
            variant="outline",
            padx=14,
            pady=7,
        ).pack(side="right")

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

        self.algo_selector = AlgorithmSelector(algo_card.inner, default="LZ77")
        self.algo_selector.pack(fill="x")

        proc_card = Card(container)
        proc_card.pack(fill="x", pady=(0, 14))

        top_proc = tk.Frame(proc_card.inner, bg=theme.SURFACE)
        top_proc.pack(fill="x", pady=(0, 10))

        self.run_btn = ModernButton(
            top_proc,
            text="▤  Kompres Folder",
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

        self.metrics_card = ComparisonMetricsCard(container)
        self.metrics_card.pack(fill="x")

    def _browse_folder(self) -> None:
        path_str = filedialog.askdirectory(title="Pilih Folder untuk Dikompresi")
        if not path_str:
            return
        src_dir = Path(path_str)
        self.folder_var.set(str(src_dir))
        self.output_var.set(str(src_dir.parent / f"{src_dir.name}.kres"))

        file_count = 0
        dir_count = 1
        total_bytes = 0
        for _root, dirs, files in os.walk(src_dir):
            dir_count += len(dirs)
            for fname in files:
                file_count += 1
                try:
                    total_bytes += (Path(_root) / fname).stat().st_size
                except OSError:
                    pass

        self.folder_info_lbl.configure(
            text=(
                f"Folder: {src_dir.name}  •  {file_count} berkas dalam {dir_count} folder  •  "
                f"Total ukuran: {format_bytes_detailed(total_bytes)}"
            ),
            fg=theme.TEXT_SECONDARY,
        )
        self.banner.hide()

    def _browse_output(self) -> None:
        initial = self.output_var.get().strip()
        initial_dir = str(Path(initial).parent) if initial else None
        initial_file = Path(initial).name if initial else "folder.kres"
        path_str = filedialog.asksaveasfilename(
            title="Simpan Arsip Folder (.kres)",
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

        folder_text = self.folder_var.get().strip()
        out_text = self.output_var.get().strip()
        if not folder_text:
            self.banner.show("warning", "Folder Belum Dipilih", "Silakan pilih folder sumber terlebih dahulu.")
            return

        src_dir = Path(folder_text)
        if not src_dir.exists() or not src_dir.is_dir():
            self.banner.show("error", "Folder Tidak Ditemukan", f"Folder tidak valid: {src_dir}")
            return

        out = Path(out_text) if out_text else (src_dir.parent / f"{src_dir.name}.kres")
        if out.suffix.lower() != ".kres":
            out = out.with_name(out.name + ".kres")
        self.output_var.set(str(out))

        overwrite = False
        if out.exists():
            agree = messagebox.askyesno(
                "Konfirmasi Timpa Berkas",
                f"Berkas '{out.name}' sudah ada.\nApakah Anda ingin menimpanya?",
            )
            if not agree:
                self.status_var.set("Kompresi folder dibatalkan oleh pengguna.")
                return
            overwrite = True

        algo_name = self.algo_selector.get()
        self._set_running(True)
        self.banner.hide()
        self.metrics_card.reset()
        self.progress["value"] = 0
        self.status_var.set("Memindai dan mengompresi folder...")

        def worker() -> None:
            try:
                report = self.service.compress_folder(
                    folder_path=src_dir,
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
            "Kompresi Folder Berhasil!",
            f"{report.file_count} berkas dalam {report.folder_count} folder berhasil diarsipkan ke "
            f"'{Path(report.output_path).name}' menggunakan {report.algorithm_name} dalam {report.elapsed_seconds:.4f} detik.",
        )
        if self.on_activity:
            self.on_activity()

    def _on_error(self, error_msg: str) -> None:
        self._set_running(False)
        self.progress["value"] = 0
        self.status_var.set("Kompresi folder gagal.")
        self.banner.show("error", "Kompresi Folder Gagal", error_msg)
        messagebox.showerror("Kompresi Folder Gagal", error_msg)

    def _open_output_folder(self) -> None:
        if self._last_output_dir and self._last_output_dir.exists():
            os.startfile(str(self._last_output_dir))
