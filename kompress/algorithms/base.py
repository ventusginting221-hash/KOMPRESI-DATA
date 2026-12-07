"""Antarmuka dasar dan registri algoritma kompresi KOMPRESS."""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import IntEnum


class AlgorithmID(IntEnum):
    """Kode pengenal unik algoritma di dalam berkas .kres."""

    RLE = 1
    HUFFMAN = 2
    LZ77 = 3


class CompressionDataError(ValueError):
    """Dilemparkan ketika aliran data terkompresi rusak atau tidak valid."""


class BaseAlgorithm(ABC):
    """Kelas abstrak untuk algoritma kompresi mandiri."""

    algo_id: AlgorithmID
    name: str
    display_name: str
    short_description: str

    @abstractmethod
    def compress(self, data: bytes) -> bytes:
        """Mengompresi data mentah menjadi aliran byte terkompresi."""

    @abstractmethod
    def decompress(self, data: bytes) -> bytes:
        """Mendekompresi aliran byte kembali ke data asli."""
