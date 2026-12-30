"""Gambar akhir Bab 6 dari tangkapan JupyterLab di mentah/.

    python buat_06.py            # semua
    python buat_06.py salah      # satu bagian
"""

import os
import sys

from anotasi import anotasi

SINI = os.path.dirname(os.path.abspath(__file__))


def ke(nama):
    return os.path.join(SINI, nama + ".png")


def mentah(nama):
    return os.path.join(SINI, "mentah", nama + ".png")


# `potong` dalam piksel gambar mentah; `kotak` dan `nomor` relatif terhadap potongannya.
def salah():
    anotasi(sumber=mentah("06-01a-salah-atas"), tujuan=ke("06-01-salah-ketik"),
            potong=(78, 184, 1922, 820), kotak=[(664, 148, 806, 192)], nomor=[(1, 850, 170)],
            lebar_maks=1600)
    anotasi(sumber=mentah("06-01b-salah-galat"), tujuan=ke("06-02-baris-galat"),
            potong=(78, 966, 1922, 1340), kotak=[(180, 338, 1030, 372)], nomor=[(2, 1076, 344)],
            lebar_maks=1600)


def folder():
    anotasi(sumber=mentah("06-03-folder"), tujuan=ke("06-03-folder-percobaan"),
            potong=PANEL, lebar_maks=1200)


PANEL = (0, 140, 880, 740)

if __name__ == "__main__":
    for nama in sys.argv[1:] or ["salah", "folder"]:
        globals()[nama]()
