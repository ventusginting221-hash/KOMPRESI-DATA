"""Halaman Dekompres File (.kres -> berkas atau folder asli)."""

from __future__ import annotations

import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from kompress.core.compressor import CompressionReport, CompressionService
from kompress.core.format_kres import KresArchiveInfo, KresMode
from kompress.core.history import HistoryManager
from kompress.gui import theme
from kompress.gui.widgets import (
    Card,
    ComparisonMetricsCard,
    ModernButton,
    NotificationBanner,
    ScrollablePage,
)
from kompress.utils.helpers import format_bytes_detailed


class DecompressPage(ScrollablePage):
    """Menu untuk memvalidasi dan mendekompresi berkas .kres menjadi berkas/folder asli."""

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

        self.kres_var = tk.StringVar()
        self.dest_dir_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Pilih berkas .kres untuk melihat informasi arsip dan mendekompresi.")
        self._is_running = False
        self._inspected_info: KresArchiveInfo | None = None
        self._last_output_dir: Path | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.body, bg=theme.BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            container,
            text="Dekompres File (.kres)",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_TITLE,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            container,
            text="Pilih berkas .kres untuk mengembalikan berkas atau struktur folder ke bentuk aslinya (100% identik).",
            bg=theme.BG_MAIN,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 14))

        self.banner = NotificationBanner(container)
        self.banner.pack(fill="x")

        # Kartu pilihan file .kres & folder tujuan
        pick_card = Card(container)
        pick_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            pick_card.inner,
            text="1. Pilih Berkas .kres & Folder Tujuan Ekstraksi",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        tk.Label(
            pick_card.inner,
            text="Berkas Terkompresi (.kres):",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        in_row = tk.Frame(pick_card.inner, bg=theme.SURFACE)
        in_row.pack(fill="x", pady=(4, 10))
        tk.Entry(
            in_row,
            textvariable=self.kres_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        ).pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            in_row,
            text="Pilih File .kres...",
            command=self._browse_kres,
            variant="secondary",
            padx=14,
            pady=7,
        ).pack(side="right")

        tk.Label(
            pick_card.inner,
            text="Folder Tujuan:",
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL_BOLD,
            anchor="w",
        ).pack(fill="x")

        out_row = tk.Frame(pick_card.inner, bg=theme.SURFACE)
        out_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            out_row,
            textvariable=self.dest_dir_var,
            font=theme.FONT_BODY,
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_PRIMARY,
            relief="flat",
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        ).pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))

        ModernButton(
            out_row,
            text="Pilih Folder...",
            command=self._browse_dest,
            variant="outline",
            padx=14,
            pady=7,
        ).pack(side="right")

        # Pratinjau Metadata .kres
        preview_card = Card(container)
        preview_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            preview_card.inner,
            text="2. Validasi & Pratinjau Isi Arsip .kres",
            bg=theme.SURFACE,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SECTION,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        self._preview_lbl = tk.Label(
            preview_card.inner,
            text="Belum ada berkas .kres dipilih. Header arsip akan divalidasi otomatis saat Anda memilih berkas.",
            bg=theme.SURFACE_ALT,
            fg=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL,
            anchor="w",
            justify="left",
            padx=12,
            pady=10,
            highlightthickness=1,
            highlightbackground=theme.BORDER,
        )
        self._preview_lbl.pack(fill="x")

        # Kartu eksekusi
        proc_card = Card(container)
        proc_card.pack(fill="x", pady=(0, 14))

        top_proc = tk.Frame(proc_card.inner, bg=theme.SURFACE)
        top_proc.pack(fill="x", pady=(0, 10))

        self.run_btn = ModernButton(
            top_proc,
            text="⇩  Mulai Dekompresi",
            command=self._start_decompress,
            variant="primary",
            padx=20,
            pady=10,
        )
        self.run_btn.pack(side="left")

        self.open_folder_btn = ModernButton(
            top_proc,
            text="Buka Folder Hasil",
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

    def _browse_kres(self) -> None:
        path_str = filedialog.askopenfilename(
            title="Pilih Berkas .kres",
            filetypes=[("KOMPRESS Archive", "*.kres"), ("Semua Berkas", "*.*")],
        )
        if not path_str:
            return
        kres_path = Path(path_str)
        self.kres_var.set(str(kres_path))
        if not self.dest_dir_var.get().strip():
            self.dest_dir_var.set(str(kres_path.parent))
        self._inspect_selected(kres_path)

    def _browse_dest(self) -> None:
        path_str = filedialog.askdirectory(title="Pilih Folder Tujuan Ekstraksi")
        if path_str:
            self.dest_dir_var.set(path_str)

    def _inspect_selected(self, kres_path: Path) -> None:
        self.banner.hide()
        try:
            info = self.service.inspect_kres(kres_path)
            self._inspected_info = info
            jenis = "Berkas Tunggal" if info.mode == KresMode.SINGLE_FILE else f"Arsip Folder ({info.file_count} berkas, {info.folder_count} folder)"
            self._preview_lbl.configure(
                text=(
                    f"Status Format: Valid (KOMPRESS v{info.version})  •  Jenis: {jenis}\n"
                    f"Nama Asli: {info.root_name}  •  Algoritma: {info.algorithm_name}\n"
                    f"Ukuran Asli: {format_bytes_detailed(info.original_size)}  •  "
                    f"Ukuran .kres: {format_bytes_detailed(info.archive_size)}  •  Dibuat: {info.created_at}"
                ),
                bg=theme.ACCENT_LIGHT,
                fg=theme.TEXT_PRIMARY,
                highlightbackground=theme.ACCENT_BORDER,
            )
            self.status_var.set(f"Arsip siap didekompresi menjadi '{info.root_name}'.")
        except Exception as exc:
            self._inspected_info = None
            self._preview_lbl.configure(
                text=f"Validasi Gagal: {exc}",
                bg=theme.ERROR_BG,
                fg=theme.ERROR_TEXT,
                highlightbackground=theme.ERROR_BORDER,
            )
            self.banner.show("error", "Format .kres Tidak Valid", str(exc))

    def _start_decompress(self) -> None:
        if self._is_running:
            return

        kres_text = self.kres_var.get().strip()
        dest_text = self.dest_dir_var.get().strip()

        if not kres_text:
            self.banner.show("warning", "Berkas Belum Dipilih", "Silakan pilih berkas .kres terlebih dahulu.")
            return

        kres_path = Path(kres_text)
        if not kres_path.exists() or not kres_path.is_file():
            self.banner.show("error", "Berkas Tidak Ditemukan", f"Berkas tidak ditemukan: {kres_path}")
            return

        dest_dir = Path(dest_text) if dest_text else kres_path.parent
        if not dest_text:
            self.dest_dir_var.set(str(dest_dir))

        try:
            expected_target = self.service.get_expected_output_path(kres_path, dest_dir)
        except Exception as exc:
            self.banner.show("error", "Validasi .kres Gagal", str(exc))
            messagebox.showerror("Format Tidak Valid", str(exc))
            return

        overwrite = False
        if expected_target.exists():
            jenis = "Folder" if expected_target.is_dir() else "Berkas"
            agree = messagebox.askyesno(
                "Konfirmasi Timpa",
                f"{jenis} tujuan '{expected_target.name}' sudah ada di '{dest_dir}'.\n"
                "Apakah Anda ingin menimpanya?",
            )
            if not agree:
                self.status_var.set("Dekompresi dibatalkan oleh pengguna (target tidak ditimpa).")
                return
            overwrite = True

        self._set_running(True)
        self.banner.hide()
        self.metrics_card.reset()
        self.progress["value"] = 0
        self.status_var.set("Memvalidasi dan mendekompresi...")

        def worker() -> None:
            try:
                report = self.service.decompress_kres(
                    kres_path=kres_path,
                    destination_dir=dest_dir,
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
        out_path = Path(report.output_path)
        self._last_output_dir = out_path if out_path.is_dir() else out_path.parent
        self.open_folder_btn.configure(state="normal")
        self.metrics_card.update_report(report)
        self.banner.show(
            "success",
            "Dekompresi Berhasil & Integritas Terverifikasi!",
            f"Hasil dikembalikan ke '{report.output_path}' ({report.file_count} berkas) "
            f"dalam {report.elapsed_seconds:.4f} detik. Hash SHA-256 cocok 100% dengan data asli.",
        )
        if self.on_activity:
            self.on_activity()

    def _on_error(self, error_msg: str) -> None:
        self._set_running(False)
        self.progress["value"] = 0
        self.status_var.set("Dekompresi gagal.")
        self.banner.show("error", "Dekompresi Gagal", error_msg)
        messagebox.showerror("Dekompresi Gagal", error_msg)

    def _open_output_folder(self) -> None:
        if self._last_output_dir and self._last_output_dir.exists():
            os.startfile(str(self._last_output_dir))
