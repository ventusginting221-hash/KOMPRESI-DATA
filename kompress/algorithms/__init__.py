"""Registri algoritma kompresi mandiri untuk KOMPRESS."""

from __future__ import annotations

from .base import AlgorithmID, BaseAlgorithm, CompressionDataError
from .huffman import HuffmanAlgorithm
from .lz77 import LZ77Algorithm
from .rle import RLEAlgorithm

_INSTANCES: list[BaseAlgorithm] = [
    RLEAlgorithm(),
    HuffmanAlgorithm(),
    LZ77Algorithm(),
]

_BY_ID: dict[AlgorithmID, BaseAlgorithm] = {algo.algo_id: algo for algo in _INSTANCES}
_BY_NAME: dict[str, BaseAlgorithm] = {algo.name.lower(): algo for algo in _INSTANCES}


def list_algorithms() -> list[BaseAlgorithm]:
    """Mengembalikan daftar seluruh algoritma yang tersedia."""
    return list(_INSTANCES)


def get_algorithm_by_name(name: str) -> BaseAlgorithm:
    """Mengambil instance algoritma berdasarkan nama (case-insensitive)."""
    key = name.strip().lower()
    if key not in _BY_NAME:
        raise ValueError(f"Algoritma tidak dikenal: {name}")
    return _BY_NAME[key]


def get_algorithm_by_id(algo_id: int) -> BaseAlgorithm:
    """Mengambil instance algoritma berdasarkan ID numerik di berkas .kres."""
    try:
        enum_id = AlgorithmID(algo_id)
    except ValueError as exc:
        raise ValueError(f"ID algoritma pada berkas .kres tidak dikenal: {algo_id}") from exc
    return _BY_ID[enum_id]


__all__ = [
    "AlgorithmID",
    "BaseAlgorithm",
    "CompressionDataError",
    "RLEAlgorithm",
    "HuffmanAlgorithm",
    "LZ77Algorithm",
    "list_algorithms",
    "get_algorithm_by_name",
    "get_algorithm_by_id",
]
