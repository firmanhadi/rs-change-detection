"""Rekam sesi terminal sungguhan untuk Bab 7 (memakai alat dari Bab 2).

    python tangkap_07_terminal.py bantuan kesalahan      # cepat
    python tangkap_07_terminal.py tembalang              # mengunduh citra
"""

import sys

from tangkap_terminal import RUMAH, _aktif, siapkan

KERJA = RUMAH + "/belajar-earthchange"


def bantuan():
    s = _aktif("07-bantuan", KERJA)
    s.ketik("earthchange")
    s.tutup()


def kesalahan():
    s = _aktif("07-kesalahan", KERJA)
    s.ketik('earthchange hutan "Tembalangg, Semarang" 2019 2025')
    s.ketik('earthchange banjir "Tembalang, Semarang" 15-01-2026')
    s.ketik('earthchange hutan "Ketapang, Kalimantan Barat" 2019 2025')
    s.tutup()


def tembalang():
    s = _aktif("07-tembalang", KERJA)
    s.ketik('earthchange kota "Tembalang, Semarang" 2019 2025 '
            "--keluar kota-tembalang", r"Pilih nomor 1-\d: ", timeout=40)
    s.ketik("2", timeout=85)       # kelurahan: kotaknya kecil, unduhannya sebentar
    s.tutup()


if __name__ == "__main__":
    siapkan()
    for n in sys.argv[1:]:
        globals()[n]()
        print("selesai", n, flush=True)
