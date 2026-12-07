"""Pengelola riwayat operasi kompresi dan dekompresi (tersimpan dalam JSON)."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from kompress.core.compressor import CompressionReport


class HistoryManager:
    """Menyimpan dan memuat riwayat aktivitas KOMPRESS secara persisten."""

    def __init__(self, history_file: Path | None = None) -> None:
        if history_file is None:
            history_file = Path.home() / ".kompress" / "history.json"
        self.history_file = history_file

    def load_entries(self) -> list[dict]:
        """Memuat seluruh catatan riwayat (terbaru di indeks awal)."""
        if not self.history_file.exists():
            return []
        try:
            data = json.loads(self.history_file.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return []

    def add_report(self, report: CompressionReport) -> None:
        """Menambahkan hasil laporan baru ke daftar riwayat."""
        entries = self.load_entries()
        entries.insert(0, asdict(report))
        entries = entries[:200]  # Batasi 200 catatan terbaru agar tetap ringan
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def clear(self) -> None:
        """Menghapus seluruh catatan riwayat."""
        if self.history_file.exists():
            self.history_file.unlink()

    def get_summary(self) -> dict[str, float | int]:
        """Menghitung ringkasan statistik untuk Dashboard."""
        entries = self.load_entries()
        compress_ops = [
            e for e in entries if e.get("operation") in {"compress_file", "compress_folder"}
        ]
        decompress_ops = [
            e for e in entries if e.get("operation") in {"decompress_file", "decompress_folder"}
        ]

        total_orig = sum(int(e.get("original_size", 0)) for e in compress_ops)
        total_comp = sum(int(e.get("compressed_size", 0)) for e in compress_ops)
        avg_savings = (
            ((total_orig - total_comp) / total_orig) * 100.0 if total_orig > 0 else 0.0
        )

        return {
            "total_operations": len(entries),
            "total_compressed_ops": len(compress_ops),
            "total_decompressed_ops": len(decompress_ops),
            "total_bytes_saved": max(0, total_orig - total_comp),
            "avg_savings_pct": avg_savings,
        }
