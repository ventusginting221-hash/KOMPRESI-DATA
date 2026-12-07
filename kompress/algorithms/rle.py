"""Implementasi mandiri algoritma Run Length Encoding (RLE) gaya PackBits.

Format blok RLE:
- Byte kontrol `c` (0..127): Literal run sebanyak `c + 1` byte (1..128 byte) mengikuti.
- Byte kontrol `c` (128..255): Repeat run sebanyak `(c - 128) + 3` kali (3..130 kali)
  untuk 1 byte yang mengikuti.

Keunggulan dibanding RLE naif (count, byte):
Data acak atau tidak berulang tidak mengalami pembengkakan 2x lipat, melainkan
overhead maksimal < 1% (1 byte kontrol per 128 byte literal).
"""

from __future__ import annotations

from .base import AlgorithmID, BaseAlgorithm, CompressionDataError


class RLEAlgorithm(BaseAlgorithm):
    """Algoritma Run Length Encoding (RLE) aman untuk seluruh data biner."""

    algo_id = AlgorithmID.RLE
    name = "RLE"
    display_name = "RLE (Run Length Encoding)"
    short_description = (
        "Menyingkat urutan byte identik yang berulang secara berurutan; "
        "sangat cepat dan efektif untuk data berpola repetitif."
    )

    _MAX_LITERAL = 128
    _MIN_REPEAT = 3
    _MAX_REPEAT = 130

    def compress(self, data: bytes) -> bytes:
        if not data:
            return b""

        n = len(data)
        out = bytearray()
        literal_buf = bytearray()
        i = 0

        def flush_literal() -> None:
            if literal_buf:
                out.append(len(literal_buf) - 1)
                out.extend(literal_buf)
                literal_buf.clear()

        while i < n:
            current = data[i]
            run_len = 1
            limit = min(self._MAX_REPEAT, n - i)
            while run_len < limit and data[i + run_len] == current:
                run_len += 1

            if run_len >= self._MIN_REPEAT:
                flush_literal()
                out.append(128 + (run_len - self._MIN_REPEAT))
                out.append(current)
                i += run_len
            else:
                literal_buf.append(current)
                i += 1
                if len(literal_buf) == self._MAX_LITERAL:
                    flush_literal()

        flush_literal()
        return bytes(out)

    def decompress(self, data: bytes) -> bytes:
        if not data:
            return b""

        n = len(data)
        out = bytearray()
        i = 0

        while i < n:
            ctrl = data[i]
            i += 1

            if ctrl <= 127:
                count = ctrl + 1
                if i + count > n:
                    raise CompressionDataError(
                        "Data RLE rusak atau terpotong pada blok literal."
                    )
                out.extend(data[i : i + count])
                i += count
            else:
                count = (ctrl - 128) + self._MIN_REPEAT
                if i >= n:
                    raise CompressionDataError(
                        "Data RLE rusak atau terpotong pada blok perulangan."
                    )
                out.extend(bytes([data[i]]) * count)
                i += 1

        return bytes(out)
