"""Layanan utama kompresi dan dekompresi berkas serta folder."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from kompress.algorithms import CompressionDataError, get_algorithm_by_id, get_algorithm_by_name
from kompress.core.format_kres import (
    KresArchiveInfo,
    KresFormatError,
    KresMode,
    inspect_kres_header,
    pack_kres,
    read_and_validate_kres,
)
from kompress.utils.helpers import (
    calculate_metrics,
    compute_sha256,
    safe_join_relative_path,
    validate_single_name,
)

ProgressCallback = Callable[[float, str], None]


@dataclass(slots=True)
class CompressionReport:
    """Laporan lengkap hasil kompresi atau dekompresi."""

    operation: str  # "compress_file", "compress_folder", "decompress_file", "decompress_folder"
    source_path: str
    output_path: str
    algorithm_name: str
    original_size: int
    compressed_size: int
    compression_ratio_pct: float
    space_savings_pct: float
    elapsed_seconds: float
    file_count: int
    folder_count: int
    verified_integrity: bool
    timestamp: str


def _emit_progress(cb: ProgressCallback | None, percent: float, message: str) -> None:
    if cb is not None:
        cb(max(0.0, min(100.0, percent)), message)


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class CompressionService:
    """Mengelola proses kompresi, dekompresi, validasi, dan kalkulasi metrik."""

    def compress_file(
        self,
        input_path: str | Path,
        output_path: str | Path,
        algorithm_name: str,
        overwrite: bool = False,
        progress_cb: ProgressCallback | None = None,
    ) -> CompressionReport:
        src = Path(input_path)
        if not src.exists() or not src.is_file():
            raise FileNotFoundError(f"Berkas sumber tidak ditemukan: {src}")

        dst = Path(output_path)
        if dst.suffix.lower() != ".kres":
            dst = dst.with_name(dst.name + ".kres")

        if dst.resolve() == src.resolve():
            raise ValueError("Lokasi tujuan tidak boleh sama dengan berkas asli.")

        if dst.exists() and not overwrite:
            raise FileExistsError(f"Berkas tujuan sudah ada: {dst}")

        algo = get_algorithm_by_name(algorithm_name)
        _emit_progress(progress_cb, 10.0, f"Membaca berkas {src.name}...")

        start_time = time.perf_counter()
        raw_data = src.read_bytes()
        original_size = len(raw_data)

        _emit_progress(progress_cb, 35.0, f"Mengompresi dengan algoritma {algo.name}...")
        compressed_payload = algo.compress(raw_data)

        _emit_progress(progress_cb, 75.0, "Menyusun header & checksum integritas .kres...")
        metadata = {
            "root_name": src.name,
            "original_size": original_size,
            "sha256": compute_sha256(raw_data),
            "created_at": _now_iso(),
        }
        kres_bytes = pack_kres(KresMode.SINGLE_FILE, algo.algo_id, metadata, compressed_payload)

        _emit_progress(progress_cb, 90.0, f"Menyimpan berkas ke {dst.name}...")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(kres_bytes)

        elapsed = time.perf_counter() - start_time
        compressed_size = len(kres_bytes)
        ratio_pct, savings_pct = calculate_metrics(original_size, compressed_size)

        _emit_progress(progress_cb, 100.0, "Kompresi berkas selesai.")
        return CompressionReport(
            operation="compress_file",
            source_path=str(src),
            output_path=str(dst),
            algorithm_name=algo.name,
            original_size=original_size,
            compressed_size=compressed_size,
            compression_ratio_pct=ratio_pct,
            space_savings_pct=savings_pct,
            elapsed_seconds=elapsed,
            file_count=1,
            folder_count=0,
            verified_integrity=True,
            timestamp=_now_iso(),
        )

    def compress_folder(
        self,
        folder_path: str | Path,
        output_path: str | Path,
        algorithm_name: str,
        overwrite: bool = False,
        progress_cb: ProgressCallback | None = None,
    ) -> CompressionReport:
        src_dir = Path(folder_path)
        if not src_dir.exists() or not src_dir.is_dir():
            raise NotADirectoryError(f"Folder sumber tidak ditemukan: {src_dir}")

        dst = Path(output_path)
        if dst.suffix.lower() != ".kres":
            dst = dst.with_name(dst.name + ".kres")

        if dst.exists() and not overwrite:
            raise FileExistsError(f"Berkas tujuan sudah ada: {dst}")

        algo = get_algorithm_by_name(algorithm_name)
        dst_resolved = dst.resolve()

        _emit_progress(progress_cb, 5.0, "Memindai struktur folder dan berkas...")
        start_time = time.perf_counter()

        file_paths: list[Path] = []
        empty_dirs: list[str] = []
        total_dirs = 1  # Termasuk root folder

        for root, dirs, files in os.walk(src_dir):
            dirs.sort()
            files.sort()
            root_path = Path(root)

            # Hitung subdirektori
            total_dirs += len(dirs)

            # Abaikan file output .kres jika kebetulan berada di dalam folder sumber
            filtered_files = [
                root_path / fname
                for fname in files
                if (root_path / fname).resolve() != dst_resolved
            ]
            file_paths.extend(filtered_files)

            if not dirs and not filtered_files and root_path != src_dir:
                empty_dirs.append(root_path.relative_to(src_dir).as_posix())

        total_files = len(file_paths)
        file_entries: list[dict[str, object]] = []
        payload_chunks: list[bytes] = []
        total_original_size = 0

        if total_files == 0:
            _emit_progress(progress_cb, 65.0, "Mengarsipkan struktur folder kosong...")
        else:
            for idx, fpath in enumerate(file_paths, start=1):
                rel_posix = fpath.relative_to(src_dir).as_posix()
                pct = 10.0 + (idx / total_files) * 75.0
                _emit_progress(
                    progress_cb,
                    pct,
                    f"Mengompresi ({idx}/{total_files}): {rel_posix}",
                )
                raw = fpath.read_bytes()
                compressed = algo.compress(raw)
                total_original_size += len(raw)

                file_entries.append(
                    {
                        "path": rel_posix,
                        "original_size": len(raw),
                        "compressed_size": len(compressed),
                        "sha256": compute_sha256(raw),
                    }
                )
                payload_chunks.append(compressed)

        _emit_progress(progress_cb, 88.0, "Menyusun arsip .kres dan checksum...")
        metadata = {
            "root_name": src_dir.name,
            "empty_dirs": empty_dirs,
            "files": file_entries,
            "total_original_size": total_original_size,
            "created_at": _now_iso(),
        }
        payload = b"".join(payload_chunks)
        kres_bytes = pack_kres(KresMode.FOLDER, algo.algo_id, metadata, payload)

        _emit_progress(progress_cb, 95.0, f"Menyimpan arsip ke {dst.name}...")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(kres_bytes)

        elapsed = time.perf_counter() - start_time
        compressed_size = len(kres_bytes)
        ratio_pct, savings_pct = calculate_metrics(total_original_size, compressed_size)

        _emit_progress(progress_cb, 100.0, "Kompresi folder selesai.")
        return CompressionReport(
            operation="compress_folder",
            source_path=str(src_dir),
            output_path=str(dst),
            algorithm_name=algo.name,
            original_size=total_original_size,
            compressed_size=compressed_size,
            compression_ratio_pct=ratio_pct,
            space_savings_pct=savings_pct,
            elapsed_seconds=elapsed,
            file_count=total_files,
            folder_count=total_dirs,
            verified_integrity=True,
            timestamp=_now_iso(),
        )

    def inspect_kres(self, kres_path: str | Path) -> KresArchiveInfo:
        """Memeriksa dan memvalidasi header berkas .kres."""
        return inspect_kres_header(Path(kres_path))

    def get_expected_output_path(
        self, kres_path: str | Path, destination_dir: str | Path
    ) -> Path:
        """Mengembalikan path target hasil dekompresi untuk pengecekan timpa (overwrite)."""
        info = self.inspect_kres(kres_path)
        safe_root = validate_single_name(info.root_name)
        return Path(destination_dir) / safe_root

    def decompress_kres(
        self,
        kres_path: str | Path,
        destination_dir: str | Path,
        overwrite: bool = False,
        progress_cb: ProgressCallback | None = None,
    ) -> CompressionReport:
        src = Path(kres_path)
        dest_base = Path(destination_dir)
        if not src.exists() or not src.is_file():
            raise FileNotFoundError(f"Berkas .kres tidak ditemukan: {src}")

        _emit_progress(progress_cb, 10.0, f"Memvalidasi format dan checksum {src.name}...")
        start_time = time.perf_counter()

        mode, algo_id, metadata, payload = read_and_validate_kres(src)
        algo = get_algorithm_by_id(algo_id)
        archive_size = src.stat().st_size
        root_name = validate_single_name(metadata["root_name"])

        if mode == KresMode.SINGLE_FILE:
            target_file = dest_base / root_name
            if target_file.exists() and not overwrite:
                raise FileExistsError(f"Berkas tujuan sudah ada: {target_file}")

            _emit_progress(
                progress_cb,
                45.0,
                f"Mendekompresi {root_name} dengan algoritma {algo.name}...",
            )
            try:
                restored = algo.decompress(payload)
            except CompressionDataError as exc:
                raise KresFormatError(f"Aliran data terkompresi rusak: {exc}") from exc

            if len(restored) != metadata["original_size"]:
                raise KresFormatError(
                    "Ukuran hasil dekompresi tidak cocok dengan metadata berkas asli."
                )
            if compute_sha256(restored) != metadata["sha256"]:
                raise KresFormatError(
                    "Verifikasi SHA-256 berkas gagal! Isi berkas tidak identik dengan aslinya."
                )

            _emit_progress(progress_cb, 85.0, f"Menulis berkas asli ke {target_file.name}...")
            dest_base.mkdir(parents=True, exist_ok=True)
            target_file.write_bytes(restored)

            elapsed = time.perf_counter() - start_time
            ratio_pct, savings_pct = calculate_metrics(len(restored), archive_size)
            _emit_progress(progress_cb, 100.0, "Dekompresi berkas selesai dan terverifikasi.")
            return CompressionReport(
                operation="decompress_file",
                source_path=str(src),
                output_path=str(target_file),
                algorithm_name=algo.name,
                original_size=len(restored),
                compressed_size=archive_size,
                compression_ratio_pct=ratio_pct,
                space_savings_pct=savings_pct,
                elapsed_seconds=elapsed,
                file_count=1,
                folder_count=0,
                verified_integrity=True,
                timestamp=_now_iso(),
            )

        # Mode FOLDER
        target_root = dest_base / root_name
        if target_root.exists() and not overwrite:
            raise FileExistsError(f"Folder tujuan sudah ada: {target_root}")

        files_meta: list[dict] = metadata["files"]
        empty_dirs: list[str] = metadata["empty_dirs"]

        # Validasi semua path dan ukuran payload terlebih dahulu sebelum menulis ke disk
        planned_dirs: list[Path] = [
            safe_join_relative_path(target_root, d) for d in empty_dirs
        ]
        planned_files: list[tuple[Path, bytes, int, str, str]] = []

        cursor = 0
        for entry in files_meta:
            rel_path = entry["path"]
            c_size = entry["compressed_size"]
            o_size = entry["original_size"]
            expected_sha = entry["sha256"]

            if cursor + c_size > len(payload):
                raise KresFormatError(
                    f"Payload arsip terpotong saat membaca entri '{rel_path}'."
                )
            chunk = payload[cursor : cursor + c_size]
            cursor += c_size

            target_path = safe_join_relative_path(target_root, rel_path)
            if target_path.exists() and not overwrite:
                raise FileExistsError(f"Berkas tujuan sudah ada: {target_path}")
            planned_files.append((target_path, chunk, o_size, expected_sha, rel_path))

        if cursor != len(payload):
            raise KresFormatError(
                "Ukuran payload arsip folder tidak sesuai dengan metadata berkas."
            )

        # Dekompresi & verifikasi seluruh berkas di memori / buffer sebelum menulis
        restored_files: list[tuple[Path, bytes]] = []
        total_files = len(planned_files)
        total_restored_bytes = 0

        for idx, (target_path, chunk, o_size, expected_sha, rel_path) in enumerate(
            planned_files, start=1
        ):
            pct = 20.0 + (idx / max(1, total_files)) * 60.0
            _emit_progress(
                progress_cb,
                pct,
                f"Mendekompresi ({idx}/{total_files}): {rel_path}",
            )
            try:
                raw = algo.decompress(chunk)
            except CompressionDataError as exc:
                raise KresFormatError(
                    f"Data terkompresi rusak pada berkas '{rel_path}': {exc}"
                ) from exc

            if len(raw) != o_size or compute_sha256(raw) != expected_sha:
                raise KresFormatError(
                    f"Verifikasi integritas gagal pada berkas '{rel_path}'."
                )
            total_restored_bytes += len(raw)
            restored_files.append((target_path, raw))

        _emit_progress(progress_cb, 88.0, "Menulis struktur folder dan seluruh berkas...")
        target_root.mkdir(parents=True, exist_ok=True)
        for dpath in planned_dirs:
            dpath.mkdir(parents=True, exist_ok=True)
        for fpath, raw in restored_files:
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_bytes(raw)

        elapsed = time.perf_counter() - start_time
        ratio_pct, savings_pct = calculate_metrics(total_restored_bytes, archive_size)
        _emit_progress(progress_cb, 100.0, "Dekompresi folder selesai dan terverifikasi.")
        return CompressionReport(
            operation="decompress_folder",
            source_path=str(src),
            output_path=str(target_root),
            algorithm_name=algo.name,
            original_size=total_restored_bytes,
            compressed_size=archive_size,
            compression_ratio_pct=ratio_pct,
            space_savings_pct=savings_pct,
            elapsed_seconds=elapsed,
            file_count=total_files,
            folder_count=len(planned_dirs) + 1,
            verified_integrity=True,
            timestamp=_now_iso(),
        )
