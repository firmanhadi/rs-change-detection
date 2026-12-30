"""Gambar akhir Bab 7: terminal dari rekaman, peramban dari mentah/*.png.

    python buat_07.py                # semua yang rekamannya sudah ada
    python buat_07.py bantuan        # satu adegan
"""

import os
import sys

from anotasi import anotasi
from render_terminal import cari, gambar, layar

SINI = os.path.dirname(os.path.abspath(__file__))


def ke(nama):
    return os.path.join(SINI, nama + ".png")


def bantuan():
    b = layar("07-bantuan")
    awal = cari(b, "earthchange — perintah singkat") - 1
    gambar("07-bantuan", ke("07-01-bantuan"),
           [(awal, cari(b, "deforestation  Deforestation") + 1)])


def tembalang():
    b = layar("07-tembalang")
    awal = cari(b, "earthchange kota")
    lokasi = cari(b, "Hasil disimpan di")
    gambar("07-tembalang", ke("07-02-mulai"), [(awal, lokasi)])
    ringkas = cari(b, "# Pertambahan lahan terbangun")
    gambar("07-tembalang", ke("07-03-selesai"), [(ringkas, cari(b, "## File"))])


def kesalahan():
    b = layar("07-kesalahan")
    gambar("07-kesalahan", ke("07-06-kesalahan"), [(1, len(b) - 1)])


def jupyter():       # mentahnya dari: tangkap_06_jupyter.py ringkasan
    m = os.path.join(SINI, "mentah")
    anotasi(sumber=os.path.join(m, "07-04a-menu.png"), tujuan=ke("07-04-menu-open-with"),
            potong=(66, 144, 1380, 700),
            kotak=[(6, 162, 246, 206), (258, 244, 886, 288), (898, 292, 1276, 338)],
            nomor=[(1, 26, 128), (2, 560, 266), (3, 1236, 316)], lebar_maks=1400)
    anotasi(sumber=os.path.join(m, "07-04b-pratinjau.png"),
            tujuan=ke("07-05-ringkasan-jupyterlab"),
            potong=(66, 56, 1936, 1352), lebar_maks=1600)


if __name__ == "__main__":
    for nama in sys.argv[1:] or ["bantuan", "tembalang", "kesalahan", "jupyter"]:
        globals()[nama]()
