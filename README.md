# KOMPRESS – Aplikasi Kompresi Berkas

Aplikasi desktop Windows berbasis Python dan Tkinter untuk mengompresi serta mendekompresi berkas dan folder ke format `.kres` menggunakan implementasi mandiri algoritma **RLE**, **Huffman Coding**, dan **LZ77**.

## Cara Menjalankan Aplikasi

Pastikan Python 3.10+ (teruji di Python 3.14.0) dengan Tkinter bawaan sudah terpasang. Tidak diperlukan instalasi paket eksternal.

```powershell
cd C:\Users\Ventus\.gemini\antigravity\scratch\kompress
python main.py
```

## Menjalankan Pengujian & Benchmark

```powershell
python -m unittest discover -s tests -v
python -m tests.benchmark_sample
```
