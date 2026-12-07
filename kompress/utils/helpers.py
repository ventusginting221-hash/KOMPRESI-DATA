"""Fungsi utilitas umum untuk KOMPRESS."""

from __future__ import annotations

import hashlib
from pathlib import Path, PurePosixPath


def format_bytes(size: int) -> str:
    """Memformat ukuran byte menjadi satuan yang mudah dibaca manusia."""
    if size < 0:
        return "0 B"
    if size < 1024:
        return f"{size} B"
    units = ["KB", "MB", "GB", "TB"]
    value = float(size)
    for unit in units:
        value /= 1024.0
        if value < 1024.0 or unit == units[-1]:
            return f"{value:.2f} {unit}"
    return f"{size} B"


def format_bytes_detailed(size: int) -> str:
    """Memformat ukuran dengan satuan terbaca dan jumlah byte eksak."""
    if size < 1024:
        return f"{size:,} B"
    return f"{format_bytes(size)} ({size:,} B)"


def compute_sha256(data: bytes) -> str:
    """Menghitung hash SHA-256 heksadesimal untuk verifikasi integritas data."""
    return hashlib.sha256(data).hexdigest()


def calculate_metrics(original_size: int, compressed_size: int) -> tuple[float, float]:
    """Menghitung (rasio_kompresi_persen, penghematan_persen).

    - Rasio kompresi (%) = (ukuran_kompresi / ukuran_asli) * 100
      Semakin kecil nilainya, semakin ringkas berkas hasil kompresi.
    - Penghematan (%) = ((ukuran_asli - ukuran_kompresi) / ukuran_asli) * 100
      Nilai positif berarti ukuran berkurang; negatif berarti terjadi ekspansi.
    """
    if original_size <= 0:
        if compressed_size == 0:
            return 0.0, 0.0
        return 100.0, 0.0

    ratio_pct = (compressed_size / original_size) * 100.0
    savings_pct = ((original_size - compressed_size) / original_size) * 100.0
    return ratio_pct, savings_pct


def validate_single_name(name: str) -> str:
    """Memastikan nama berkas/folder tunggal aman (tanpa pemisah path atau traversal)."""
    if not name or not isinstance(name, str):
        raise ValueError("Nama berkas atau folder pada metadata tidak valid.")
    cleaned = name.strip()
    if (
        not cleaned
        or cleaned in {".", ".."}
        or "/" in cleaned
        or "\\" in cleaned
        or ":" in cleaned
        or "\x00" in cleaned
    ):
        raise ValueError(f"Nama berkas/folder tidak aman: {name!r}")
    return cleaned


def safe_join_relative_path(base_dir: Path, relative_posix: str) -> Path:
    """Menggabungkan path relatif POSIX ke base_dir secara aman (anti path-traversal)."""
    if not relative_posix or not isinstance(relative_posix, str):
        raise ValueError("Path relatif di dalam arsip tidak valid.")
    if "\\" in relative_posix or "\x00" in relative_posix or ":" in relative_posix:
        raise ValueError(f"Karakter path tidak diizinkan: {relative_posix!r}")

    posix_path = PurePosixPath(relative_posix)
    if posix_path.is_absolute():
        raise ValueError(f"Path absolut tidak diizinkan di dalam arsip: {relative_posix!r}")

    parts = posix_path.parts
    if not parts or any(p in {"", ".", ".."} for p in parts):
        raise ValueError(f"Path traversal terdeteksi pada arsip: {relative_posix!r}")

    base_resolved = base_dir.resolve()
    target = base_resolved.joinpath(*parts)
    try:
        target.resolve().relative_to(base_resolved)
    except ValueError as exc:
        raise ValueError(f"Path keluar dari direktori tujuan: {relative_posix!r}") from exc
    return target
