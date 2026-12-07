"""Implementasi mandiri algoritma LZ77 (Lempel-Ziv 77) dengan Sliding Window.

Struktur aliran terkompresi LZ77:
1. `original_size` (8 byte uint64 big-endian)
2. Blok grup token: setiap grup diawali 1 byte flag (8 bit, LSB ke MSB):
   - Bit `0`: token literal -> 1 byte data asli mengikuti.
   - Bit `1`: token referensi kecocokan (match) -> 2 byte uint16 big-endian:
       - 12 bit atas: `distance - 1` (jangkauan jarak 1..4096 byte ke belakang)
       - 4 bit bawah: `length - 3` (jangkauan panjang kecocokan 3..18 byte)
"""

from __future__ import annotations

import struct
from collections import defaultdict, deque

from .base import AlgorithmID, BaseAlgorithm, CompressionDataError


class LZ77Algorithm(BaseAlgorithm):
    """Algoritma LZ77 berbasis sliding window dan kamus dinamis."""

    algo_id = AlgorithmID.LZ77
    name = "LZ77"
    display_name = "LZ77 (Lempel-Ziv 77)"
    short_description = (
        "Mengganti pola byte yang sudah pernah muncul dalam jendela geser (sliding window) "
        "dengan pasangan (jarak, panjang); sangat baik untuk teks, dokumen, dan kode."
    )

    _WINDOW_SIZE = 4096
    _MIN_MATCH = 3
    _MAX_MATCH = 18
    _MAX_CHAIN = 24

    def compress(self, data: bytes) -> bytes:
        n = len(data)
        out = bytearray(struct.pack(">Q", n))
        if n == 0:
            return bytes(out)

        chains: dict[bytes, deque[int]] = defaultdict(lambda: deque(maxlen=self._MAX_CHAIN))
        pos = 0

        flag_byte = 0
        bit_index = 0
        group_buf = bytearray()

        def flush_group() -> None:
            nonlocal flag_byte, bit_index
            if bit_index > 0:
                out.append(flag_byte)
                out.extend(group_buf)
                flag_byte = 0
                bit_index = 0
                group_buf.clear()

        def insert_hash(idx: int) -> None:
            if idx + self._MIN_MATCH <= n:
                chains[data[idx : idx + 3]].append(idx)

        while pos < n:
            best_dist = 0
            best_len = 0

            if pos + self._MIN_MATCH <= n:
                key = data[pos : pos + 3]
                candidates = chains.get(key)
                if candidates:
                    window_start = max(0, pos - self._WINDOW_SIZE)
                    max_len = min(self._MAX_MATCH, n - pos)

                    for cand in reversed(candidates):
                        if cand < window_start:
                            break
                        if best_len >= self._MIN_MATCH and data[cand + best_len] != data[pos + best_len] if best_len < max_len else False:
                            # Cepat lewati kandidat yang tidak bisa lebih panjang dari best_len
                            continue

                        match_len = 0
                        while (
                            match_len < max_len
                            and data[cand + match_len] == data[pos + match_len]
                        ):
                            match_len += 1

                        if match_len >= self._MIN_MATCH and match_len > best_len:
                            best_len = match_len
                            best_dist = pos - cand
                            if best_len == max_len:
                                break

            if best_len >= self._MIN_MATCH:
                flag_byte |= 1 << bit_index
                packed_match = ((best_dist - 1) << 4) | (best_len - self._MIN_MATCH)
                group_buf.extend(struct.pack(">H", packed_match))
                for offset in range(best_len):
                    insert_hash(pos + offset)
                pos += best_len
            else:
                group_buf.append(data[pos])
                insert_hash(pos)
                pos += 1

            bit_index += 1
            if bit_index == 8:
                flush_group()

        flush_group()
        return bytes(out)

    def decompress(self, data: bytes) -> bytes:
        if len(data) < 8:
            raise CompressionDataError("Data LZ77 terlalu pendek atau terpotong.")

        (original_size,) = struct.unpack(">Q", data[:8])
        if original_size == 0:
            if len(data) != 8:
                raise CompressionDataError("Payload LZ77 kosong tidak valid.")
            return b""

        n = len(data)
        pos = 8
        out = bytearray()

        while len(out) < original_size:
            if pos >= n:
                raise CompressionDataError(
                    "Data LZ77 terpotong sebelum mencapai ukuran asli."
                )

            flag_byte = data[pos]
            pos += 1

            for bit in range(8):
                if len(out) == original_size:
                    break

                if (flag_byte >> bit) & 1:
                    if pos + 2 > n:
                        raise CompressionDataError(
                            "Token referensi LZ77 terpotong atau rusak."
                        )
                    (packed_match,) = struct.unpack(">H", data[pos : pos + 2])
                    pos += 2

                    distance = (packed_match >> 4) + 1
                    length = (packed_match & 0x0F) + self._MIN_MATCH

                    if distance > len(out):
                        raise CompressionDataError(
                            "Referensi jarak LZ77 di luar batas data yang sudah didekode."
                        )
                    if len(out) + length > original_size:
                        raise CompressionDataError(
                            "Panjang kecocokan LZ77 melebihi ukuran asli berkas."
                        )

                    for _ in range(length):
                        out.append(out[-distance])
                else:
                    if pos >= n:
                        raise CompressionDataError(
                            "Token literal LZ77 terpotong atau rusak."
                        )
                    out.append(data[pos])
                    pos += 1

        if pos != n:
            raise CompressionDataError(
                "Terdapat sisa data tidak valid pada akhir aliran LZ77."
            )

        return bytes(out)
