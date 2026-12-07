"""Skrip benchmark untuk mengukur perbandingan ukuran & waktu RLE, Huffman, dan LZ77."""

from __future__ import annotations

import tempfile
from pathlib import Path

from kompress.core import CompressionService


def main() -> None:
    service = CompressionService()
    samples = {
        "teks_artikel.txt": (
            "KOMPRESS adalah aplikasi kompresi berkas desktop berbasis Python. "
            "Algoritma kompresi bekerja tanpa menghilangkan informasi asli (lossless). "
            "Setiap dokumen teks memiliki pola kata dan frekuensi huruf yang berulang.\n"
            * 120
        ).encode("utf-8"),
        "data_sensor_repetitif.bin": (
            (b"\x00" * 120 + b"\xFF" * 80 + b"\x41" * 60 + b"\x10\x20\x30\x40") * 40
        ),
        "kode_json_log.json": (
            '{"status":"OK","app":"KOMPRESS","algo":"LZ77","verified":true,"message":"Proses kompresi berhasil"}\n'
            * 150
        ).encode("utf-8"),
    }

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        print(f"{'Berkas':<28} {'Asli':>9} {'Algo':<8} {'Hasil .kres':>11} {'Rasio':>8} {'Hemat':>9} {'Waktu':>10} {'Identik'}")
        print("-" * 98)

        for filename, data in samples.items():
            src = tmp_path / filename
            src.write_bytes(data)

            for algo in ("RLE", "Huffman", "LZ77"):
                kres_out = tmp_path / f"{filename}.{algo}.kres"
                report = service.compress_file(src, kres_out, algo, overwrite=True)

                extract_dir = tmp_path / f"out_{algo}"
                service.decompress_kres(kres_out, extract_dir, overwrite=True)
                restored = (extract_dir / filename).read_bytes()
                identical = restored == data

                print(
                    f"{filename:<28} "
                    f"{report.original_size:>7} B "
                    f"{algo:<8} "
                    f"{report.compressed_size:>9} B "
                    f"{report.compression_ratio_pct:>7.2f}% "
                    f"{report.space_savings_pct:>8.2f}% "
                    f"{report.elapsed_seconds * 1000:>7.2f} ms "
                    f"{'YA' if identical else 'TIDAK'}"
                )


if __name__ == "__main__":
    main()
