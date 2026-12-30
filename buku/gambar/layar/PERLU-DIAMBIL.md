# Layar yang perlu diambil penulis

Layar berikut butuh Windows, dialog grafis, atau akun, sehingga tidak bisa
ditangkap otomatis. Babnya sudah lengkap tanpa gambar ini; langkahnya ditulis
penuh dalam teks. Simpan berkas mentah di `mentah/`, olah dengan `anotasi.py`,
lalu sisipkan di langkah yang disebut.

Penulis bab lain: tambahkan baris di bawah judul bab masing-masing.

## Menyiapkan komputer (`02-instalasi.qmd`)

| Langkah | Yang harus tampak | Yang harus disamarkan |
|---------|-------------------|------------------------|
| 1 (Windows) | Menu Start setelah mengetik `cmd`, **Command Prompt** tersorot | nama akun, aplikasi lain di menu |
| 1 (macOS) | Spotlight setelah mengetik `Terminal` | berkas pribadi di hasil pencarian |
| 2 (macOS) | **About This Mac**, baris **Chip** | nomor seri |
| 3 (Windows) | Pemasang Miniforge: **Just Me (recommended)** | tidak ada |
| 3 (Windows) | **Advanced Installation Options**, **Create shortcuts** tercentang | tidak ada |
| 3 (Windows) | Menu Start setelah mengetik `Miniforge Prompt` | nama akun |
| 3 (Windows) | Miniforge Prompt: `(base)` dan jawaban `conda --version` | nama pengguna di `C:\Users\...` |
| 6 (Windows) | Akhir `pip install` di Miniforge Prompt | nama pengguna |
| 11 (Windows) | JupyterLab dihentikan dengan Ctrl-C (periksa: apakah ada pertanyaan y/n?) | nama pengguna |

## Membaca hasil (`04-membaca-hasil.qmd`)

| Langkah | Yang harus tampak | Yang harus disamarkan |
|---------|-------------------|------------------------|
| 1 (macOS) | **Go to Folder…** di Finder, lalu enam berkas di `konawe-mpc` | nama pengguna di alamat, bilah sisi Finder |
| 1 (Windows) | Baris alamat File Explorer tersorot, lalu enam berkasnya | nama pengguna di alamat, folder lain |

## Menyiapkan Google Earth Engine (`05-earth-engine.qmd`)

| Langkah | Yang harus tampak | Yang harus disamarkan |
|---------|-------------------|------------------------|
| 3 | **New project**: kolom nama dan **Project ID** | Project ID, organisasi, foto dan alamat akun |
| 4 | Halaman **Earth Engine API** saat belum aktif | nama dan ID proyek, akun |
| 4 | **Organization category** | akun, ID proyek |
| 4 | **Noncommercial eligibility**, contoh pertanyaannya | jawaban pribadi, akun |
| 4 | Pemilihan tier, **Community Tier** terpilih | akun, rekening penagihan |
| 4 | Halaman konfigurasi setelah proyek terdaftar | ID proyek, akun |
| 5 | Pemilihan akun, lalu halaman persetujuan dengan **Allow** | semua alamat surel dan foto |
| 5 | Halaman "authorization successful" dan `Successfully saved authorization token.` | alamat di bilah peramban, nama pengguna |
| 7 | Sel uji berhasil: baris `GEE: user credentials …` dan jawabannya | tidak ada |
| Akun layanan | **Service accounts** dan **Create key → JSON** | alamat akun layanan, ID kunci, ID proyek |
