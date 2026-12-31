# Gambar layar buku

Semua gambar di folder ini berasal dari perangkat lunak yang sungguh
dijalankan. Tidak ada layar yang digambar tangan. Gambar terminal **dirender
dari teks sesi nyata**; potongan ditandai `⋮ (N baris dipotong)`.

| Berkas | Isi |
|--------|-----|
| `mentah/*.ansi` | rekaman byte terminal, belum diolah |
| `mentah/*.png` | tangkapan peramban, belum diberi tanda |
| `NN-UU-apa.png` | gambar akhir yang dipakai bab NN |
| `tangkap_terminal.py` | merekam sesi terminal (zsh, macOS) |
| `render_terminal.py` | rekaman `.ansi` menjadi gambar |
| `tangkap_jupyter.py` | kelas `Lab`: JupyterLab + peramban tanpa jendela |
| `tangkap_02.py`, `tangkap_03.py` | tangkapan peramban untuk `02-*.qmd` dan `03-*.qmd` |
| `buat_02.py`, `buat_03.py` | potong, beri tanda, simpan gambar akhir |
| `tangkap_qgis.py` | semua tangkapan QGIS; dijalankan di dalam QGIS |
| `qgis_profil.ini` | setelan profil QGIS sementara |
| `buat_qgis.py` | potong dan beri tanda semua gambar QGIS |
| `buat_windows.py` | beri tanda tangkapan layar Windows 11 (`mentah/*-win-*.png`) |
| `anotasi.py` | pembantu tanda bernomor, kotak, potong, bingkai |
| `PERLU-DIAMBIL.md` | layar yang hanya bisa diambil penulis |

## Lingkungan netral

Tidak ada yang dipasang ke komputer penulis. `HOME` dialihkan ke folder kosong,
sehingga nama pengguna, folder rumah, dan kunci tidak pernah ikut terekam:

    /tmp/ecbook/rumah                       HOME sesi (di layar tampil sebagai ~)
    /tmp/ecbook/rumah/miniforge3            Miniforge asli, dipasang saat direkam
    /tmp/ecbook/env                         -> environment `earthchange` di dalamnya
    /tmp/ecbook/belajar-earthchange         -> folder kerja pembaca
    /tmp/ecbook/dasar-a/alat                venv untuk skrip tangkap (Playwright)

Membangun ulang dari nol:

    mkdir -p /tmp/ecbook/rumah/Downloads /tmp/ecbook/dasar-a
    cd /tmp/ecbook/rumah/Downloads
    curl -LO https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Darwin-arm64.sh
    python3 -m venv /tmp/ecbook/dasar-a/alat
    /tmp/ecbook/dasar-a/alat/bin/pip install playwright pexpect pyte pillow
    /tmp/ecbook/dasar-a/alat/bin/python tangkap_terminal.py    # memasang semuanya
    ln -s /tmp/ecbook/rumah/miniforge3/envs/earthchange /tmp/ecbook/env
    ln -s /tmp/ecbook/rumah/belajar-earthchange /tmp/ecbook/belajar-earthchange

`tangkap_terminal.py` mengerjakan `conda create`, `pip install`, dan seterusnya
sungguhan (sekitar 3 menit). Bila Chromium milik Playwright tidak cocok
versinya, `buka_peramban()` memakai yang tersimpan di
`~/Library/Caches/ms-playwright`.

## Menangkap JupyterLab

Satu skrip mengerjakan semuanya: menyalakan JupyterLab, menangkap, lalu
mematikannya. Letakkan di folder ini sebagai `tangkap_NN.py`:

    from tangkap_jupyter import Lab
    with Lab(port=8901) as lab:              # menyalakan server
        lab.buka("analisis-pertama.ipynb")   # atau berkas apa pun di folder kerja
        lab.ketik_sel("run.files")           # mengisi sel terakhir
        lab.jalankan()                       # Shift-Enter
        lab.tunggu_selesai()                 # sampai [*] hilang
        lab.potret("04-01-daftar")           # -> mentah/04-01-daftar.png
        print(lab.kotak(".jp-OutputArea"))   # x, y, lebar, tinggi untuk anotasi

Jalankan:

    /tmp/ecbook/dasar-a/alat/bin/python tangkap_NN.py

- Server mati sendiri saat skrip berakhir, juga bila skripnya gagal. Tidak ada
  mode "nyalakan lalu tinggalkan". `matikan(port)` hanya untuk mematikan lebih
  awal, misalnya sebelum membersihkan folder kerja.
- Dua blok `with Lab(...)` di satu skrip dengan port yang sama memakai server
  dan kernel yang sama. Skrip berikutnya mulai dari kernel baru; hasil run lama
  dibaca lagi dengan `ec.Run("konawe-mpc", [])`.
- Jangan menutup sesi peramban selama sebuah sel masih berjalan: keluaran yang
  tercetak saat itu bisa hilang.
- Beberapa penulis sekaligus: pakai port dan nama notebook sendiri, dan folder
  kerja sendiri lewat `EC_KERJA` (nama folder terakhirnya tetap
  `belajar-earthchange`).
- `lab.hal` adalah halaman Playwright biasa. Ukuran bawaan 1000 x 640 titik,
  skala 2, tema terang: teks masih terbaca di lebar cetak 160 mm.
- Lingkungan ini tidak punya kunci Earth Engine.

### Tangkapan yang lama

Perintah biasa di sesi agen berhenti setelah 120 detik. Tangkapan yang memuat
run satelit (misalnya `tangkap_03.py`, sekitar tiga menit) dijalankan sebagai
pekerjaan latar lean-ctx: alat `ctx_shell` dengan `run_in_background: true` dan
`timeout_ms` secukupnya, lalu periksa dengan `background_action: "status"`.
Jangan melepaskan proses dengan `nohup`, `&`, atau `start_new_session`. Dari
terminal biasa, skrip yang sama cukup dijalankan langsung.

## Menangkap QGIS

`tangkap_qgis.py` berjalan di dalam QGIS 3.44 dan memotret jendelanya dengan
`widget.grab()`. Layar komputer tidak direkam, dan jendela QGIS tidak muncul
(`QT_QPA_PLATFORM=offscreen`). Profil QGIS milik penulis tidak dipakai.

Siapkan folder sementara satu kali. Jalankan dari folder ini:

    mkdir -p /tmp/ecbook/qgis/rumah/belajar-earthchange /tmp/ecbook/qgis/mentah /tmp/ecbook/qgis/log
    mkdir -p /tmp/ecbook/qgis/profil/profiles/buku/qgis.org
    cp qgis_profil.ini /tmp/ecbook/qgis/profil/profiles/buku/qgis.org/QGIS3.ini

Salin juga folder run yang dipakai dari `buku/hasil/` ke
`/tmp/ecbook/qgis/rumah/belajar-earthchange/`: `konawe-mpc`, `riwayat-hutan-kalteng`, `banjir-demak`, `populasi-jawa`,
`deforestasi-contoh`, `bukaan-konawe`, dan `proyek-temayang`.

Lalu tangkap satu bab. Tempelkan sebagai satu perintah:

    HOME=/tmp/ecbook/qgis/rumah \
    EC_KERJA=/tmp/ecbook/qgis/rumah/belajar-earthchange \
    EC_MENTAH=/tmp/ecbook/qgis/mentah \
    EC_LOG=/tmp/ecbook/qgis/log/bab15.log \
    EC_BATAS=80 EC_MODE=bab15 \
    QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 \
    /Applications/QGIS.app/Contents/MacOS/QGIS \
      --profiles-path /tmp/ecbook/qgis/profil --profile buku \
      --lang en --nologo --noversioncheck --noplugins --code "$PWD/tangkap_qgis.py"

Setelah itu salin hasilnya ke `mentah/`, lalu beri tanda:

    cp /tmp/ecbook/qgis/mentah/15-0*.png mentah/
    /tmp/ecbook/dasar-a/alat/bin/python buat_qgis.py 15

- Isi `EC_MODE`: `bab04a`, `bab04b`, `bab04c`, `bab10`, `bab12`, `bab13`, `bab15`,
  `bab40`. Beberapa mode dipisah koma. `bab04c` memakai proyek yang disimpan
  `bab04b`, jadi jalankan `bab04b` lebih dulu.
- QGIS menutup diri setelah selesai, atau setelah `EC_BATAS` detik. Jalankan satu
  QGIS pada satu waktu. Peta OpenStreetMap (`bab04c`, `bab12`, `bab40`) butuh internet.
- Baris `letak` di log memuat posisi tombol dalam piksel gambar mentah. Pakai angka
  itu di `buat_qgis.py`. Galat Python juga tertulis di log.
- Bila log tidak pernah terisi, periksa `qgis_profil.ini`. Tanpa setelan
  `generate-random-password-for-keychain=false`, QGIS berhenti saat mulai karena `HOME`
  sementara tidak punya keychain.
- Menu, tombol, kolom, dan kotak pilihan digerakkan lewat jendela aslinya. Yang diatur
  langsung oleh skrip: ukuran jendela dan panel, perbesaran kanvas di sebagian gambar,
  isi tabel warna di `bab10` dan `bab12`, warna garis, membuka bagian
  **Geometry Definition** di `bab13`, serta menyimpan `konawe.qgz`.
  Dialog berkas milik macOS (tombol **…**) tidak dibuka.

Skrip ini menggantikan `tangkap_12_14_qgis.py`, `qgis_bab12_14.py`, dan
`qgis_bab40.py`. Yang pertama menjalankan QGIS lewat Python; jangan dipakai lagi.
Tangkapan bab 14 di skrip lama tidak ikut dipindahkan.

## Sebelum gambar dipakai

Buka setiap gambar. Tidak boleh ada nama pengguna, surel, token, ID proyek,
atau folder pribadi. Alamat `/private/tmp/ecbook/...` netral dan boleh tampak.
