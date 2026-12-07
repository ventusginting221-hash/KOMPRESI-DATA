"""Implementasi mandiri algoritma Huffman Coding (biner, lossless).

Struktur aliran terkompresi Huffman:
1. `original_size` (8 byte uint64 big-endian)
   Jika `original_size == 0`, aliran selesai (8 byte saja).
2. `num_symbols` (2 byte uint16 big-endian, nilai 1..256)
3. Tabel frekuensi: `num_symbols` entri berupa `(symbol: 1 byte, freq: varint LEB128)`
   diurutkan berdasarkan `symbol` agar konstruksi pohon deterministik.
4. Bitstream terkompresi (MSB-first dalam setiap byte; padding 0 pada byte terakhir).
"""

from __future__ import annotations

import heapq
import struct
from collections import Counter
from dataclasses import dataclass

from .base import AlgorithmID, BaseAlgorithm, CompressionDataError


@dataclass(slots=True)
class _HuffmanNode:
    freq: int
    order: int
    symbol: int | None = None
    left: _HuffmanNode | None = None
    right: _HuffmanNode | None = None

    def __lt__(self, other: _HuffmanNode) -> bool:
        if self.freq != other.freq:
            return self.freq < other.freq
        return self.order < other.order


def _encode_varint(value: int, out: bytearray) -> None:
    while value >= 0x80:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)


def _decode_varint(data: bytes, offset: int) -> tuple[int, int]:
    result = 0
    shift = 0
    n = len(data)
    while offset < n:
        byte = data[offset]
        offset += 1
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, offset
        shift += 7
        if shift > 63:
            raise CompressionDataError("Varint pada header Huffman tidak valid.")
    raise CompressionDataError("Header Huffman terpotong saat membaca varint.")


def _build_tree(freq_items: list[tuple[int, int]]) -> _HuffmanNode:
    """Membangun pohon Huffman secara deterministik dari daftar (symbol, freq) terurut."""
    heap: list[_HuffmanNode] = []
    order = 0
    for sym, freq in freq_items:
        heapq.heappush(heap, _HuffmanNode(freq=freq, order=order, symbol=sym))
        order += 1

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = _HuffmanNode(
            freq=left.freq + right.freq,
            order=order,
            symbol=None,
            left=left,
            right=right,
        )
        order += 1
        heapq.heappush(heap, merged)

    return heap[0]


def _extract_codes(root: _HuffmanNode) -> dict[int, tuple[int, int]]:
    """Menghasilkan peta symbol -> (kode_bit_int, panjang_bit)."""
    codes: dict[int, tuple[int, int]] = {}
    if root.symbol is not None:
        codes[root.symbol] = (0, 1)
        return codes

    stack: list[tuple[_HuffmanNode, int, int]] = [(root, 0, 0)]
    while stack:
        node, code, length = stack.pop()
        if node.symbol is not None:
            codes[node.symbol] = (code, length)
            continue
        if node.right is not None:
            stack.append((node.right, (code << 1) | 1, length + 1))
        if node.left is not None:
            stack.append((node.left, code << 1, length + 1))
    return codes


def _build_byte_transition_table(
    root: _HuffmanNode,
) -> tuple[list[list[tuple[bytes, int]]], list[_HuffmanNode]]:
    """Membangun tabel transisi 1-byte per langkah untuk dekode cepat."""
    internal_nodes: list[_HuffmanNode] = []
    node_to_id: dict[int, int] = {}

    def register(node: _HuffmanNode) -> None:
        if node.symbol is not None:
            return
        nid = len(internal_nodes)
        internal_nodes.append(node)
        node_to_id[id(node)] = nid
        if node.left is not None:
            register(node.left)
        if node.right is not None:
            register(node.right)

    register(root)
    table: list[list[tuple[bytes, int]]] = []

    for node in internal_nodes:
        row: list[tuple[bytes, int]] = []
        for byte_val in range(256):
            cur = node
            emitted = bytearray()
            for shift in range(7, -1, -1):
                bit = (byte_val >> shift) & 1
                cur = cur.right if bit else cur.left  # type: ignore[assignment]
                if cur is None:
                    raise CompressionDataError("Struktur pohon Huffman tidak valid.")
                if cur.symbol is not None:
                    emitted.append(cur.symbol)
                    cur = root
            row.append((bytes(emitted), node_to_id[id(cur)]))
        table.append(row)

    return table, internal_nodes


class HuffmanAlgorithm(BaseAlgorithm):
    """Algoritma Huffman Coding dengan kode prefiks optimal berbasis frekuensi."""

    algo_id = AlgorithmID.HUFFMAN
    name = "Huffman"
    display_name = "Huffman Coding"
    short_description = (
        "Menyandikan byte yang sering muncul dengan bit pendek dan byte jarang dengan "
        "bit lebih panjang berdasarkan pohon biner frekuensi."
    )

    def compress(self, data: bytes) -> bytes:
        original_size = len(data)
        out = bytearray(struct.pack(">Q", original_size))
        if original_size == 0:
            return bytes(out)

        counts = Counter(data)
        freq_items = sorted(counts.items(), key=lambda item: item[0])

        out.extend(struct.pack(">H", len(freq_items)))
        for sym, freq in freq_items:
            out.append(sym)
            _encode_varint(freq, out)

        root = _build_tree(freq_items)
        codes = _extract_codes(root)

        bit_buf = 0
        bit_count = 0
        for byte_val in data:
            code, clen = codes[byte_val]
            bit_buf = (bit_buf << clen) | code
            bit_count += clen
            while bit_count >= 8:
                bit_count -= 8
                out.append((bit_buf >> bit_count) & 0xFF)
                bit_buf &= (1 << bit_count) - 1

        if bit_count > 0:
            out.append((bit_buf << (8 - bit_count)) & 0xFF)

        return bytes(out)

    def decompress(self, data: bytes) -> bytes:
        if len(data) < 8:
            raise CompressionDataError("Data Huffman terlalu pendek atau terpotong.")

        (original_size,) = struct.unpack(">Q", data[:8])
        if original_size == 0:
            if len(data) != 8:
                raise CompressionDataError("Ukuran payload Huffman kosong tidak sesuai.")
            return b""

        if len(data) < 10:
            raise CompressionDataError("Header tabel simbol Huffman tidak lengkap.")

        (num_symbols,) = struct.unpack(">H", data[8:10])
        if num_symbols == 0 or num_symbols > 256:
            raise CompressionDataError("Jumlah simbol Huffman tidak valid.")

        offset = 10
        freq_items: list[tuple[int, int]] = []
        seen_symbols: set[int] = set()
        total_freq = 0

        for _ in range(num_symbols):
            if offset >= len(data):
                raise CompressionDataError("Tabel frekuensi Huffman terpotong.")
            sym = data[offset]
            offset += 1
            if sym in seen_symbols:
                raise CompressionDataError("Simbol duplikat pada tabel frekuensi Huffman.")
            seen_symbols.add(sym)
            freq, offset = _decode_varint(data, offset)
            if freq <= 0:
                raise CompressionDataError("Frekuensi simbol Huffman harus positif.")
            freq_items.append((sym, freq))
            total_freq += freq

        if total_freq != original_size:
            raise CompressionDataError(
                "Total frekuensi Huffman tidak cocok dengan ukuran data asli."
            )

        freq_items.sort(key=lambda item: item[0])
        payload = data[offset:]

        if num_symbols == 1:
            single_sym = freq_items[0][0]
            expected_bytes = (original_size + 7) // 8
            if len(payload) != expected_bytes:
                raise CompressionDataError(
                    "Panjang bitstream Huffman (simbol tunggal) tidak sesuai."
                )
            return bytes([single_sym]) * original_size

        if not payload:
            raise CompressionDataError("Bitstream Huffman tidak ditemukan.")

        root = _build_tree(freq_items)
        table, internal_nodes = _build_byte_transition_table(root)

        out = bytearray()
        state = 0
        last_idx = len(payload) - 1

        for idx in range(last_idx):
            emitted, state = table[state][payload[idx]]
            if emitted:
                out.extend(emitted)
                if len(out) > original_size:
                    raise CompressionDataError(
                        "Aliran bitstream Huffman melebihi ukuran asli."
                    )

        # Proses byte terakhir bit-demi-bit agar bit padding diabaikan dengan aman
        cur_node = internal_nodes[state]
        last_byte = payload[last_idx]
        for shift in range(7, -1, -1):
            if len(out) == original_size:
                break
            bit = (last_byte >> shift) & 1
            cur_node = cur_node.right if bit else cur_node.left  # type: ignore[assignment]
            if cur_node is None:
                raise CompressionDataError("Struktur pohon Huffman rusak saat dekode.")
            if cur_node.symbol is not None:
                out.append(cur_node.symbol)
                cur_node = root

        if len(out) != original_size:
            raise CompressionDataError(
                "Data Huffman terpotong sebelum mencapai ukuran asli."
            )

        return bytes(out)
