"""Modul inti KOMPRESS (.kres format, layanan kompresi, riwayat)."""

from .compressor import CompressionReport, CompressionService
from .format_kres import KresArchiveInfo, KresFormatError, KresMode
from .history import HistoryManager

__all__ = [
    "CompressionReport",
    "CompressionService",
    "HistoryManager",
    "KresArchiveInfo",
    "KresFormatError",
    "KresMode",
]
