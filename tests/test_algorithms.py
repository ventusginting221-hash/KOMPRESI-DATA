"""Pengujian unit untuk algoritma mandiri RLE, Huffman Coding, dan LZ77."""

from __future__ import annotations

import os
import unittest

from kompress.algorithms import (
    CompressionDataError,
    HuffmanAlgorithm,
    LZ77Algorithm,
    RLEAlgorithm,
    list_algorithms,
)


class TestAlgorithms(unittest.TestCase):
    def setUp(self) -> None:
        self.algorithms = list_algorithms()

    def test_roundtrip_empty(self) -> None:
        for algo in self.algorithms:
            with self.subTest(algo=algo.name):
                compressed = algo.compress(b"")
                restored = algo.decompress(compressed)
                self.assertEqual(restored, b"")

    def test_roundtrip_single_byte_and_uniform(self) -> None:
        samples = [b"A", b"Z" * 10, b"\x00" * 500, b"\xff" * 1024]
        for algo in self.algorithms:
            for sample in samples:
                with self.subTest(algo=algo.name, length=len(sample)):
                    compressed = algo.compress(sample)
                    restored = algo.decompress(compressed)
                    self.assertEqual(restored, sample)

    def test_roundtrip_repetitive_text(self) -> None:
        sample = (
            b"KOMPRESS aplikasi kompresi berkas! " * 80
            + b"AAAAAAAAAABBBBBBBBBBCCCCCCCCCC" * 20
        )
        for algo in self.algorithms:
            with self.subTest(algo=algo.name):
                compressed = algo.compress(sample)
                restored = algo.decompress(compressed)
                self.assertEqual(restored, sample)
                self.assertLess(len(compressed), len(sample))

    def test_roundtrip_all_byte_values_and_random(self) -> None:
        all_bytes = bytes(range(256)) * 4
        random_bytes = os.urandom(4096)
        for algo in self.algorithms:
            for sample in (all_bytes, random_bytes):
                with self.subTest(algo=algo.name, size=len(sample)):
                    compressed = algo.compress(sample)
                    restored = algo.decompress(compressed)
                    self.assertEqual(restored, sample)

    def test_rle_bound_on_incompressible_data(self) -> None:
        rle = RLEAlgorithm()
        sample = bytes(range(256)) * 2
        compressed = rle.compress(sample)
        self.assertEqual(rle.decompress(compressed), sample)
        # RLE PackBits overhead maksimal < 2% pada data tanpa pengulangan
        self.assertLess(len(compressed), int(len(sample) * 1.03))

    def test_corrupted_streams_raise_error(self) -> None:
        rle = RLEAlgorithm()
        with self.assertRaises(CompressionDataError):
            rle.decompress(b"\x05ABC")  # Klaim 6 byte literal tetapi hanya 3 byte tersedia
        with self.assertRaises(CompressionDataError):
            rle.decompress(b"\x80")  # Repeat run tanpa byte nilai

        huffman = HuffmanAlgorithm()
        with self.assertRaises(CompressionDataError):
            huffman.decompress(b"\x00\x01")  # Header terlalu pendek
        valid_huff = huffman.compress(b"ABRACADABRA" * 5)
        with self.assertRaises(CompressionDataError):
            huffman.decompress(valid_huff[:-3])  # Terpotong

        lz77 = LZ77Algorithm()
        with self.assertRaises(CompressionDataError):
            lz77.decompress(b"\x00\x00\x00")
        valid_lz = lz77.compress(b"ulang_ulang_ulang_" * 10)
        with self.assertRaises(CompressionDataError):
            lz77.decompress(valid_lz[:-2])


if __name__ == "__main__":
    unittest.main()
