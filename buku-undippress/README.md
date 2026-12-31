# buku-undippress — versi cetak UNDIP Press

Proyek Quarto terpisah yang menghasilkan **versi cetak** buku *Deteksi Perubahan
dengan Citra Satelit* sesuai spesifikasi **UNDIP Press**, tanpa mengubah versi web
di `../buku`. Susunannya mengikuti `buku-undippress/` di repo `thesis-with-quarto`
(buku *Quarto untuk Skripsi*).

## Spesifikasi (Panduan UNDIP Press)

| Item | Nilai |
|---|---|
| Ukuran | **15,5 × 23 cm** (UNESCO) |
| Margin | **22 mm** (atas/bawah/kiri/kanan) |
| Huruf | serif **TeX Gyre Termes** (pengganti Times New Roman), **11 pt**; judul dan kode tetap IBM Plex |
| Spasi | **1,2** |
| Halaman depan | judul → **hak cipta/identitas** → Kata Pengantar → Prakata ("Sebelum mulai") → Daftar Isi → Daftar Gambar → Daftar Tabel → isi |
| Judul bab | "BAB I", rata tengah; subbab, gambar, dan tabel bernomor arab (2.1, Gambar 2.1) |
| Bagian akhir | Lampiran A–C, lalu **Biografi Singkat Penulis** |

## Cara render

```bash
cd buku-undippress
quarto render --to pdf     # -> _book/Deteksi-Perubahan-dengan-Citra-Satelit.pdf
```

Render pertama di komputer baru: salin dulu hasil eksekusi dari versi web supaya
analisisnya tidak dijalankan ulang, `cp -R ../buku/_freeze _freeze`.

Versi **Word** (`quarto render --to docx`, memakai `undip-reference.docx`, salinan
templat ukuran UNDIP Press) sudah dikonfigurasi tetapi **belum pernah dirender dan
diperiksa**. Kotak-kotak dan tata letak gambar di Word akan lebih sederhana daripada PDF.

## Struktur

Isi buku **dibagi dengan `../buku` lewat symlink**, jadi selalu sama dengan versi
web. Yang berbeda hanya format cetaknya:

| Berkas | Keterangan |
|---|---|
| `_quarto.yml` | konfigurasi format cetak (ukuran, huruf, margin, urutan halaman depan) |
| `undip-awal.tex` | mematikan sampul A4 versi web (sampul dicetak terpisah) |
| `undip-gaya.tex` | huruf, halaman judul, "BAB I", penomoran, tahun terbit (`\tahunterbit`) |
| `undip-copyright.tex` | halaman hak cipta/identitas; jumlah halaman terisi sendiri |
| `undip-kata-pengantar.tex` | Kata Pengantar, masih kosong |
| `biografi-penulis.qmd`, `foto-penulis/` | biografi singkat penulis |
| `daftar-pendek.lua` | Daftar Gambar memuat kalimat pertama tiap keterangan saja |
| `tabel-muat.lua` | tabel lebar melipat di dalam halaman 15,5 cm |
| `sampul/` | sampul cetak: `buat_sampul.py` dan hasilnya; `gabung.py` menyatukannya dengan isi buku |
| `buku-undippress.Rproj` | proyek RStudio (lihat "Menyunting di RStudio") |
| `index.qmd`, `bab/*.qmd`, `gambar`, `hasil`, `referensi.bib`, `kotak.lua`, `tabset-pdf.lua`, `_gaya-pdf.tex` | **symlink** ke `../buku` |
| `_freeze/`, `_book/`, `_ebook/` | salinan hasil eksekusi dan keluaran; tidak dikomit |

## Sampul cetak

```bash
python buku-undippress/sampul/buat_sampul.py    # perlu rasterio, matplotlib, Pillow, lualatex
```

Menghasilkan satu lembar **belakang + punggung + depan** mengikuti *TEMPLATE COVER BUKU*
UNDIP Press: 343 × 236 mm, yaitu 2 × 155 mm ditambah punggung 27 mm dan *bleed* 3 mm di
keempat sisi.

| Berkas | Keterangan |
|---|---|
| `sampul/sampul-penuh-cetak.pdf` | lembar utuh untuk percetakan (dengan *bleed*, tanpa tanda potong) |
| `sampul/sampul-depan.pdf`, `sampul/sampul-belakang.pdf` | tiap sisi saja, 155 × 230 mm |
| `sampul/pratinjau.png` | pratinjau dengan garis potong (merah) dan garis lipat (biru) |
| `sampul/blok-penerbit-templat.png` | blok penerbit (logo UNDIP Press, IKAPI, APPTI, alamat) dari templat |

Tiga hal diatur di bagian atas `buat_sampul.py`:

- `HALAMAN` dan `MM_PER_LEMBAR` menentukan **tebal punggung**. Angka 27 mm untuk 555 halaman
  memakai perbandingan yang sama dengan sampul *Quarto untuk Skripsi* (12 mm untuk 249
  halaman). Tebal sebenarnya bergantung pada kertas isi: **tanyakan ke percetakan**.
- `ISBN` kini masih `978-623-417-XXX-X`.
- `BARCODE`: isi dengan berkas gambar barcode dari UNDIP Press; selama `None`, tempatnya
  berupa kotak bergaris putus-putus.

Warna berupa RGB; percetakan yang mengubahnya ke CMYK.

## Buku dengan sampul (edisi elektronik)

```bash
python buku-undippress/sampul/gabung.py     # perlu pypdf
# -> _ebook/Deteksi-Perubahan-dengan-Citra-Satelit.pdf
```

Menggabungkan **sampul depan + PDF cetak + sampul belakang** menjadi satu PDF. Isinya
diambil apa adanya dari `_book/`, jadi tata letak dan nomor halamannya sama persis dengan
PDF cetak; tautan, bookmark, dan label halaman (i, ii, ... lalu 1, 2, ...) ikut dibawa.
Render PDF cetak dan buat sampulnya lebih dulu. PDF cetak di `_book/` tetap tanpa sampul,
karena percetakan mencetak sampul terpisah.

Sampul sengaja tidak disisipkan saat render (seperti di versi web): cara itu menggeser satu
baris tabel di prakata dan menambah satu halaman depan, sehingga jumlah halamannya tidak
lagi sama dengan PDF cetak.

## Menyunting di RStudio

Buka `buku-undippress.Rproj` (versi cetak) atau `../buku/buku.Rproj` (versi web). Naskah
bab adalah berkas yang sama, jadi suntingan di salah satu proyek muncul di keduanya. Tombol
**Render** merender bab yang sedang dibuka; tab **Build → Render Book** merender seluruh
buku.

RStudio tidak membaca pengaturan terminal, jadi Python yang dipakai ditentukan lewat
`../buku/.Renviron` (di sini berupa symlink). Berkas itu **tidak dikomit** karena isinya
jalur di komputer masing-masing. Contoh isinya:

```
QUARTO_PYTHON=/Users/nama/miniforge3/bin/python
RETICULATE_PYTHON=/Users/nama/miniforge3/bin/python
PROJ_DATA=/Users/nama/miniforge3/share/proj
GDAL_DATA=/Users/nama/miniforge3/share/gdal
```

Mengubah sel Python di sebuah bab membuat bab itu dijalankan ulang, dan `../buku/_freeze`
perlu dikomit lagi. Mengubah teks saja tidak menjalankan apa pun.

## Yang masih perlu difinalkan

- **ISBN** di `undip-copyright.tex` (dari UNDIP Press; kini `978-623-417-XXX-X`).
- **Tahun terbit**: `\tahunterbit` di `undip-gaya.tex` kini 2027. Samakan dengan tahun ISBN terbit.
- **Kata Pengantar** (ditulis pihak lain) bila ada.
- **Lisensi**: halaman identitas memakai CC BY-NC-SA 4.0 untuk teks dan MIT untuk kode,
  sama dengan versi web. Bila lisensinya diganti, ubah di sini dan di `../buku/index.qmd`.
- **Sampul**: ISBN, barcode, dan tebal punggung (lihat "Sampul cetak" di atas).
- **Berkas administrasi** (surat keaslian karya, surat distribusi *open access*, identitas
  buku): sudah diisi di `undip-press/`, folder yang **tidak dikomit** karena memuat NIK dan
  alamat. Templat kosongnya ada di `thesis-with-quarto/undip-press/`; lihat
  `ISIAN-FORMULIR.md` di sana. Jumlah halaman, ISBN, dan tahun di *Identitas Buku* harus
  sama dengan halaman hak cipta di PDF.
