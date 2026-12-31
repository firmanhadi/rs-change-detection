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
| `index.qmd`, `bab/*.qmd`, `gambar`, `hasil`, `referensi.bib`, `kotak.lua`, `tabset-pdf.lua`, `_gaya-pdf.tex` | **symlink** ke `../buku` |
| `_freeze/`, `_book/` | salinan hasil eksekusi dan keluaran; tidak dikomit |

## Yang masih perlu difinalkan

- **ISBN** di `undip-copyright.tex` (dari UNDIP Press; kini `978-623-417-XXX-X`).
- **Tahun terbit**: `\tahunterbit` di `undip-gaya.tex` masih 2026. Ganti bila ISBN terbit pada 2027.
- **Kata Pengantar** (ditulis pihak lain) bila ada.
- **Lisensi**: halaman identitas memakai CC BY-NC-SA 4.0 untuk teks dan MIT untuk kode,
  sama dengan versi web. Bila lisensinya diganti, ubah di sini dan di `../buku/index.qmd`.
- **Sampul** (dengan barcode ISBN) dan **berkas administrasi** (surat keaslian karya,
  surat distribusi *open access* atau penjualan, identitas buku): templatnya ada di
  `thesis-with-quarto/undip-press/`; lihat `ISIAN-FORMULIR.md` di sana.
