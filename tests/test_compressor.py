"""Pengujian integrasi untuk layanan kompresi berkas & folder serta validasi .kres."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from kompress.core import CompressionService, KresFormatError


class TestCompressionService(unittest.TestCase):
    def setUp(self) -> None:
        self.service = CompressionService()

    def test_compress_and_decompress_single_file_all_algorithms(self) -> None:
        content = (
            "Laporan pengujian KOMPRESS – aplikasi kompresi berkas.\n" * 60
            + "Baris penutup dengan karakter unicode: αβγ 🚀\n"
        ).encode("utf-8")

        for algo_name in ("RLE", "Huffman", "LZ77"):
            with self.subTest(algo=algo_name):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_path = Path(tmp)
                    src_file = tmp_path / "dokumen_asli.txt"
                    src_file.write_bytes(content)

                    kres_file = tmp_path / "arsip.kres"
                    comp_report = self.service.compress_file(
                        src_file, kres_file, algo_name
                    )

                    # File asli tetap utuh dan tidak berubah
                    self.assertTrue(src_file.exists())
                    self.assertEqual(src_file.read_bytes(), content)
                    self.assertTrue(kres_file.exists())
                    self.assertEqual(comp_report.algorithm_name, algo_name)

                    # Dekompresi ke folder lain mempertahankan nama dan ekstensi asli
                    extract_dir = tmp_path / "extracted"
                    decomp_report = self.service.decompress_kres(kres_file, extract_dir)
                    restored_file = extract_dir / "dokumen_asli.txt"

                    self.assertTrue(restored_file.exists())
                    self.assertEqual(restored_file.read_bytes(), content)
                    self.assertTrue(decomp_report.verified_integrity)

    def test_compress_and_decompress_folder_preserves_structure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            project_dir = tmp_path / "proyek_sampel"
            (project_dir / "docs").mkdir(parents=True)
            (project_dir / "assets" / "icons").mkdir(parents=True)
            (project_dir / "folder_kosong").mkdir(parents=True)

            f1 = project_dir / "catatan.txt"
            f2 = project_dir / "docs" / "panduan.md"
            f3 = project_dir / "assets" / "icons" / "biner.dat"

            f1.write_text("Halo dunia KOMPRESS!\n" * 25, encoding="utf-8")
            f2.write_text("# Panduan\n" + ("Isi dokumentasi berulang.\n" * 30), encoding="utf-8")
            f3.write_bytes(bytes(range(256)) * 3)

            kres_file = tmp_path / "proyek_sampel.kres"
            report = self.service.compress_folder(project_dir, kres_file, "LZ77")
            self.assertEqual(report.file_count, 3)
            self.assertGreaterEqual(report.folder_count, 4)

            out_dir = tmp_path / "restore_here"
            decomp = self.service.decompress_kres(kres_file, out_dir)
            self.assertEqual(decomp.file_count, 3)

            restored_root = out_dir / "proyek_sampel"
            self.assertTrue((restored_root / "folder_kosong").is_dir())
            self.assertEqual((restored_root / "catatan.txt").read_bytes(), f1.read_bytes())
            self.assertEqual((restored_root / "docs" / "panduan.md").read_bytes(), f2.read_bytes())
            self.assertEqual(
                (restored_root / "assets" / "icons" / "biner.dat").read_bytes(),
                f3.read_bytes(),
            )

    def test_overwrite_protection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "data.txt"
            src.write_bytes(b"Data penting!" * 20)
            kres = tmp_path / "data.txt.kres"

            self.service.compress_file(src, kres, "Huffman")

            # Tidak boleh menimpa tanpa persetujuan (overwrite=False)
            with self.assertRaises(FileExistsError):
                self.service.compress_file(src, kres, "Huffman", overwrite=False)

            # Dekompresi ke folder yang sudah berisi data.txt harus ditolak jika overwrite=False
            with self.assertRaises(FileExistsError):
                self.service.decompress_kres(kres, tmp_path, overwrite=False)

            # Jika overwrite=True, berhasil
            self.service.decompress_kres(kres, tmp_path, overwrite=True)

    def test_invalid_or_corrupted_kres_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            fake_file = tmp_path / "palsu.kres"
            fake_file.write_bytes(b"Bukan format KRES yang valid")
            with self.assertRaises(KresFormatError):
                self.service.inspect_kres(fake_file)
            with self.assertRaises(KresFormatError):
                self.service.decompress_kres(fake_file, tmp_path / "out")

            # Buat .kres valid lalu rusak 1 byte di tengah payload
            src = tmp_path / "asli.txt"
            src.write_bytes(b"Konten asli untuk uji kerusakan bit. " * 20)
            valid_kres = tmp_path / "asli.kres"
            self.service.compress_file(src, valid_kres, "Huffman")

            corrupted = bytearray(valid_kres.read_bytes())
            corrupted[len(corrupted) // 2] ^= 0xFF
            bad_kres = tmp_path / "rusak.kres"
            bad_kres.write_bytes(bytes(corrupted))

            with self.assertRaises(KresFormatError):
                self.service.decompress_kres(bad_kres, tmp_path / "out")


if __name__ == "__main__":
    unittest.main()
