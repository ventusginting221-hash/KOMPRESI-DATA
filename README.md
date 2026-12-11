# KOMPRESS – Aplikasi Kompresi Berkas

**KOMPRESS** adalah aplikasi desktop berbasis Python dan Tkinter yang dirancang untuk melakukan kompresi dan dekompresi berkas maupun folder menggunakan format arsip khusus `.kres`.

Aplikasi ini mengimplementasikan tiga algoritma kompresi data, yaitu **Run-Length Encoding (RLE), Huffman Coding, dan LZ77**. Seluruh algoritma dikembangkan secara mandiri tanpa menggunakan library kompresi eksternal.

KOMPRESS dibuat sebagai proyek pembelajaran untuk memahami konsep algoritma kompresi data, struktur penyimpanan berkas, serta penerapan algoritma dalam aplikasi desktop.

---

## 📌 Daftar Isi

- [Fitur Utama](#-fitur-utama)
- [Algoritma Kompresi](#-algoritma-kompresi)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Struktur Proyek](#-struktur-proyek)
- [Persyaratan Sistem](#-persyaratan-sistem)
- [Cara Instalasi](#-cara-instalasi)
- [Cara Menjalankan Aplikasi](#-cara-menjalankan-aplikasi)
- [Cara Menggunakan](#-cara-menggunakan)
- [Format Berkas](#-format-berkas)
- [Pengujian dan Benchmark](#-pengujian-dan-benchmark)
- [Tujuan Pengembangan](#-tujuan-pengembangan)
- [Kontribusi](#-kontribusi)
- [Lisensi](#-lisensi)

---

## 🚀 Fitur Utama

KOMPRESS menyediakan beberapa fitur utama untuk mempermudah pengelolaan dan kompresi data.

- **Kompresi Berkas:** Mengompresi berbagai jenis berkas ke dalam format `.kres`.
- **Dekompresi Berkas:** Mengembalikan berkas yang telah dikompresi ke bentuk aslinya.
- **Kompresi Folder:** Mendukung kompresi folder beserta struktur direktori dan berkas di dalamnya.
- **Dekompresi Folder:** Mengekstrak kembali arsip folder yang tersimpan dalam format `.kres`.
- **Pilihan Algoritma:** Menggunakan RLE, Huffman Coding, dan LZ77.
- **Antarmuka Grafis:** Menggunakan Tkinter agar aplikasi mudah digunakan.
- **Implementasi Mandiri:** Algoritma kompresi dibuat tanpa bergantung pada library kompresi eksternal.
- **Pengujian Otomatis:** Menyediakan unit testing dan benchmark untuk menguji implementasi algoritma.

---

## 🧠 Algoritma Kompresi

KOMPRESS menggunakan tiga algoritma kompresi data:

### 1. Run-Length Encoding (RLE)

RLE merupakan algoritma kompresi sederhana yang bekerja dengan mengganti rangkaian karakter atau byte yang berulang menjadi satu nilai beserta jumlah pengulangannya.

Contoh:

Input:
`AAAAABBBBCC`

Hasil representasi:
`5A4B2C`

Algoritma ini efektif untuk data yang memiliki banyak karakter atau byte berulang.

### 2. Huffman Coding

Huffman Coding merupakan algoritma kompresi lossless yang menggunakan kode biner dengan panjang berbeda berdasarkan frekuensi kemunculan setiap simbol.

Simbol yang lebih sering muncul akan memperoleh kode yang lebih pendek, sedangkan simbol yang jarang muncul memperoleh kode yang lebih panjang.

Algoritma ini menggunakan struktur pohon biner untuk membangun kode Huffman.

### 3. LZ77

LZ77 merupakan algoritma kompresi berbasis dictionary atau sliding window.

Algoritma ini mencari pola data yang pernah muncul sebelumnya, kemudian menggantinya dengan referensi posisi dan panjang pola tersebut.

LZ77 efektif untuk data yang memiliki pola atau rangkaian byte berulang.

---

## 🛠 Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python 3.10+ | Bahasa pemrograman utama |
| Python 3.14.0 | Versi yang telah diuji |
| Tkinter | Antarmuka grafis desktop |
| Unittest | Pengujian otomatis |
| PowerShell | Menjalankan aplikasi di Windows |

**Tidak memerlukan instalasi library eksternal.** Seluruh kebutuhan aplikasi menggunakan modul bawaan Python.

---

## 📁 Struktur Proyek

```text
kompress/
│
├── main.py
│
├── kompress/
│   ├── __init__.py
│   │
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── huffman.py
│   │   ├── lz77.py
│   │   └── rle.py
│   │
│   └── core/
│       └── ...
│
├── tests/
│   ├── ...
│   └── benchmark_sample.py
│
└── README.md
```

Keterangan:

- `main.py` : Titik masuk untuk menjalankan aplikasi.
- `kompress/` : Direktori utama kode sumber aplikasi.
- `algorithms/` : Implementasi algoritma kompresi.
- `base.py` : Dasar atau antarmuka algoritma kompresi.
- `huffman.py` : Implementasi Huffman Coding.
- `lz77.py` : Implementasi LZ77.
- `rle.py` : Implementasi Run-Length Encoding.
- `core/` : Komponen inti pengelolaan proses kompresi dan dekompresi.
- `tests/` : Kumpulan pengujian aplikasi.
- `benchmark_sample.py` : Program pengujian performa algoritma.

---

## 💻 Persyaratan Sistem

Sebelum menjalankan aplikasi, pastikan perangkat memenuhi persyaratan berikut:

- Sistem operasi Windows.
- Python versi 3.10 atau lebih baru.
- Tkinter sudah tersedia pada instalasi Python.
- Ruang penyimpanan yang cukup untuk berkas hasil kompresi.
- Tidak memerlukan koneksi internet.

---

## 📥 Cara Instalasi

### 1. Clone Repository

Buka PowerShell atau terminal, kemudian jalankan:

```powershell
git clone https://github.com/ventusginting221-hash/KOMPRESI-DATA.git
```

### 2. Masuk ke Direktori Proyek

```powershell
cd KOMPRESI-DATA
```

### 3. Pastikan Python Terpasang

```powershell
python --version
```

Pastikan versi Python adalah 3.10 atau lebih baru.

---

## ▶️ Cara Menjalankan Aplikasi

Setelah proses instalasi selesai, jalankan perintah berikut:

```powershell
python main.py
```

Aplikasi KOMPRESS akan terbuka dalam bentuk jendela desktop dengan antarmuka Tkinter.

Jika Tkinter belum tersedia, pastikan instalasi Python yang digunakan sudah menyertakan komponen Tcl/Tk.

---

## 📖 Cara Menggunakan

Secara umum, alur penggunaan aplikasi adalah sebagai berikut:

### Kompresi

1. Buka aplikasi KOMPRESS.
2. Pilih fitur kompresi.
3. Pilih berkas atau folder yang ingin dikompresi.
4. Tentukan algoritma kompresi yang tersedia.
5. Tentukan lokasi penyimpanan hasil kompresi.
6. Jalankan proses kompresi.
7. Hasil kompresi akan disimpan dalam format `.kres`.

### Dekompresi

1. Buka aplikasi KOMPRESS.
2. Pilih fitur dekompresi.
3. Pilih berkas dengan ekstensi `.kres`.
4. Tentukan lokasi penyimpanan hasil ekstraksi.
5. Jalankan proses dekompresi.
6. Berkas atau folder akan dikembalikan ke bentuk semula.

---

## 📦 Format Berkas

KOMPRESS menggunakan ekstensi khusus:

`.kres`

Format ini digunakan sebagai wadah untuk menyimpan data hasil kompresi beserta informasi yang diperlukan dalam proses dekompresi.

Format `.kres` merupakan format khusus aplikasi KOMPRESS dan bukan format arsip standar seperti `.zip` atau `.rar`.

---

## 🧪 Pengujian dan Benchmark

KOMPRESS menyediakan pengujian otomatis untuk memastikan algoritma berjalan sesuai dengan fungsinya.

### Menjalankan Unit Testing

```powershell
python -m unittest discover -s tests -v
```

Pengujian ini digunakan untuk memeriksa fungsi kompresi dan dekompresi serta memastikan hasil pengembalian data sesuai dengan data aslinya.

### Menjalankan Benchmark

```powershell
python -m tests.benchmark_sample
```

Benchmark digunakan untuk mengamati performa algoritma berdasarkan pengujian yang tersedia, seperti:

- Waktu proses kompresi.
- Waktu proses dekompresi.
- Ukuran data sebelum kompresi.
- Ukuran data setelah kompresi.
- Rasio kompresi.

Hasil benchmark dapat digunakan untuk membandingkan karakteristik performa RLE, Huffman Coding, dan LZ77.

---

## 🎯 Tujuan Pengembangan

Pengembangan KOMPRESS memiliki beberapa tujuan:

1. Mempelajari penerapan algoritma kompresi data dalam pemrograman Python.
2. Memahami perbedaan metode kerja RLE, Huffman Coding, dan LZ77.
3. Mengimplementasikan algoritma kompresi secara mandiri.
4. Mengembangkan aplikasi desktop dengan antarmuka grafis menggunakan Tkinter.
5. Menganalisis efisiensi algoritma melalui pengujian dan benchmark.
6. Memahami proses penyimpanan, pengelolaan, kompresi, dan dekompresi data.

---

## 🤝 Kontribusi

Kontribusi untuk pengembangan KOMPRESS sangat terbuka.

Jika ingin memberikan masukan, menemukan bug, atau mengembangkan fitur baru, silakan:

1. Fork repository ini.
2. Buat branch baru.
3. Lakukan perubahan yang diperlukan.
4. Commit perubahan.
5. Ajukan Pull Request.

---

## 📄 Lisensi

Informasi lisensi dapat ditambahkan sesuai ketentuan penggunaan dan distribusi proyek.

---

**KOMPRESS – Data Compression Application**

Dikembangkan menggunakan Python dengan implementasi mandiri algoritma RLE, Huffman Coding, dan LZ77.