"""Spesifikasi, serializer, parser, dan validator berkas format .kres."""

from __future__ import annotations

import hashlib
import json
import struct
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from typing import Any

from kompress.algorithms import AlgorithmID, get_algorithm_by_id
from kompress.utils.helpers import validate_single_name

KRES_MAGIC = b"KRES"
KRES_VERSION = 1
_HEADER_STRUCT = struct.Struct(">4sBBBI")  # magic(4), version(1), mode(1), algo(1), meta_len(4)
_CHECKSUM_LEN = 32  # SHA-256 digest


class KresMode(IntEnum):
    """Jenis konten yang disimpan di dalam berkas .kres."""

    SINGLE_FILE = 1
    FOLDER = 2


class KresFormatError(ValueError):
    """Dilemparkan ketika berkas .kres tidak valid, rusak, atau tidak dikenali."""


@dataclass(slots=True)
class KresArchiveInfo:
    """Ringkasan metadata berkas .kres tanpa mendekompresi payload."""

    path: Path
    version: int
    mode: KresMode
    algorithm_id: AlgorithmID
    algorithm_name: str
    root_name: str
    original_size: int
    archive_size: int
    file_count: int
    folder_count: int
    created_at: str


def _validate_metadata_schema(mode: KresMode, metadata: dict[str, Any]) -> None:
    if not isinstance(metadata, dict):
        raise KresFormatError("Metadata .kres harus berupa objek JSON.")

    root_name = metadata.get("root_name")
    try:
        validate_single_name(root_name)
    except ValueError as exc:
        raise KresFormatError(f"Nama root pada berkas .kres tidak valid: {exc}") from exc

    if mode == KresMode.SINGLE_FILE:
        orig_size = metadata.get("original_size")
        sha = metadata.get("sha256")
        if not isinstance(orig_size, int) or orig_size < 0:
            raise KresFormatError("Metadata ukuran berkas asli tidak valid.")
        if not isinstance(sha, str) or len(sha) != 64:
            raise KresFormatError("Metadata checksum berkas tidak valid.")
    elif mode == KresMode.FOLDER:
        files = metadata.get("files")
        empty_dirs = metadata.get("empty_dirs")
        total_orig = metadata.get("total_original_size")
        if not isinstance(files, list) or not isinstance(empty_dirs, list):
            raise KresFormatError("Daftar berkas atau direktori folder .kres tidak valid.")
        if not isinstance(total_orig, int) or total_orig < 0:
            raise KresFormatError("Total ukuran asli folder pada .kres tidak valid.")
        for entry in files:
            if not isinstance(entry, dict):
                raise KresFormatError("Entri berkas pada metadata folder tidak valid.")
            if not isinstance(entry.get("path"), str):
                raise KresFormatError("Path berkas pada metadata folder tidak valid.")
            if not isinstance(entry.get("original_size"), int) or entry["original_size"] < 0:
                raise KresFormatError("Ukuran asli entri berkas tidak valid.")
            if not isinstance(entry.get("compressed_size"), int) or entry["compressed_size"] < 0:
                raise KresFormatError("Ukuran terkompresi entri berkas tidak valid.")
            if not isinstance(entry.get("sha256"), str) or len(entry["sha256"]) != 64:
                raise KresFormatError("Checksum entri berkas pada folder tidak valid.")
        for d in empty_dirs:
            if not isinstance(d, str):
                raise KresFormatError("Entri folder kosong tidak valid.")


def pack_kres(
    mode: KresMode,
    algo_id: AlgorithmID,
    metadata: dict[str, Any],
    payload: bytes,
) -> bytes:
    """Membungkus metadata dan payload terkompresi menjadi kontainer biner .kres."""
    _validate_metadata_schema(mode, metadata)
    meta_bytes = json.dumps(metadata, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    header = _HEADER_STRUCT.pack(
        KRES_MAGIC,
        KRES_VERSION,
        int(mode),
        int(algo_id),
        len(meta_bytes),
    )
    body = header + meta_bytes + payload
    checksum = hashlib.sha256(body).digest()
    return body + checksum


def _parse_header_bytes(header_bytes: bytes) -> tuple[int, KresMode, AlgorithmID, int]:
    if len(header_bytes) < _HEADER_STRUCT.size:
        raise KresFormatError("Berkas terlalu kecil dan bukan format .kres yang valid.")

    magic, version, mode_raw, algo_raw, meta_len = _HEADER_STRUCT.unpack(
        header_bytes[: _HEADER_STRUCT.size]
    )

    if magic != KRES_MAGIC:
        raise KresFormatError(
            "Header berkas tidak dikenali (bukan berkas .kres KOMPRESS yang valid)."
        )
    if version != KRES_VERSION:
        raise KresFormatError(
            f"Versi format .kres ({version}) tidak didukung oleh versi aplikasi ini."
        )
    try:
        mode = KresMode(mode_raw)
    except ValueError as exc:
        raise KresFormatError(f"Mode arsip .kres tidak dikenali: {mode_raw}") from exc

    try:
        algo = get_algorithm_by_id(algo_raw)
    except ValueError as exc:
        raise KresFormatError(str(exc)) from exc

    if meta_len == 0:
        raise KresFormatError("Metadata berkas .kres kosong atau rusak.")

    return version, mode, algo.algo_id, meta_len


def inspect_kres_header(file_path: Path) -> KresArchiveInfo:
    """Membaca dan memvalidasi header serta metadata .kres secara cepat."""
    if not file_path.exists() or not file_path.is_file():
        raise KresFormatError(f"Berkas tidak ditemukan: {file_path}")

    archive_size = file_path.stat().st_size
    min_size = _HEADER_STRUCT.size + _CHECKSUM_LEN
    if archive_size < min_size:
        raise KresFormatError("Berkas rusak atau terlalu pendek untuk format .kres.")

    with file_path.open("rb") as f:
        header_bytes = f.read(_HEADER_STRUCT.size)
        version, mode, algo_id, meta_len = _parse_header_bytes(header_bytes)

        if _HEADER_STRUCT.size + meta_len + _CHECKSUM_LEN > archive_size:
            raise KresFormatError("Panjang metadata melebihi ukuran berkas (berkas terpotong).")

        meta_bytes = f.read(meta_len)

    try:
        metadata = json.loads(meta_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise KresFormatError("Metadata JSON pada berkas .kres rusak.") from exc

    _validate_metadata_schema(mode, metadata)
    algo = get_algorithm_by_id(algo_id)

    if mode == KresMode.SINGLE_FILE:
        original_size = metadata["original_size"]
        file_count = 1
        folder_count = 0
    else:
        original_size = metadata["total_original_size"]
        file_count = len(metadata["files"])
        folder_count = len(metadata["empty_dirs"]) + 1

    return KresArchiveInfo(
        path=file_path,
        version=version,
        mode=mode,
        algorithm_id=algo_id,
        algorithm_name=algo.name,
        root_name=metadata["root_name"],
        original_size=original_size,
        archive_size=archive_size,
        file_count=file_count,
        folder_count=folder_count,
        created_at=str(metadata.get("created_at", "-")),
    )


def read_and_validate_kres(file_path: Path) -> tuple[KresMode, AlgorithmID, dict[str, Any], bytes]:
    """Membaca seluruh berkas .kres, memvalidasi format, metadata, dan SHA-256 integritas."""
    if not file_path.exists() or not file_path.is_file():
        raise KresFormatError(f"Berkas tidak ditemukan: {file_path}")

    raw = file_path.read_bytes()
    min_size = _HEADER_STRUCT.size + _CHECKSUM_LEN
    if len(raw) < min_size:
        raise KresFormatError("Berkas .kres rusak atau terpotong.")

    _, mode, algo_id, meta_len = _parse_header_bytes(raw[: _HEADER_STRUCT.size])
    meta_start = _HEADER_STRUCT.size
    meta_end = meta_start + meta_len
    checksum_start = len(raw) - _CHECKSUM_LEN

    if meta_end > checksum_start:
        raise KresFormatError("Struktur berkas .kres rusak (batas metadata tidak valid).")

    body = raw[:checksum_start]
    stored_checksum = raw[checksum_start:]
    actual_checksum = hashlib.sha256(body).digest()
    if stored_checksum != actual_checksum:
        raise KresFormatError(
            "Validasi checksum gagal! Berkas .kres kemungkinan rusak atau telah dimodifikasi."
        )

    try:
        metadata = json.loads(raw[meta_start:meta_end].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise KresFormatError("Metadata JSON pada berkas .kres rusak.") from exc

    _validate_metadata_schema(mode, metadata)
    payload = raw[meta_end:checksum_start]
    return mode, algo_id, metadata, payload
