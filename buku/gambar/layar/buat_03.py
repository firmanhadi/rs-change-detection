"""Gambar akhir untuk 03-run-pertama.qmd, dari mentah/03-*.png."""

import os

from buat_02 import tandai as _tandai

KANAN = (566, 56, 1936, 1230)       # hanya bagian notebook


def tandai(nama, *a, **k):
    if os.path.exists(os.path.join("mentah", nama + ".png")):
        _tandai(nama, *a, **k)
    else:
        print("belum ada tangkapan:", nama)


def semua():
    tandai("03-01-launcher", [(752, 310, 976, 530, None, 0, 0)],
           potong=(566, 56, 1936, 900), lebar_maks=1600)
    tandai("03-02-notebook-kosong",
           [(586, 72, 1006, 116, 1, 870, 94), (750, 206, 1898, 276, 2, 1300, 240),
            (1612, 126, 1918, 176, 3, 1540, 150)],
           potong=(566, 56, 1936, 480), lebar_maks=1600)
    tandai("03-03-menu-ganti-nama", [(806, 440, 1460, 484, None, 0, 0)],
           potong=(566, 56, 1936, 800), lebar_maks=1600)
    tandai("03-04-ganti-nama",
           [(742, 660, 1260, 726, 1, 1290, 693), (1090, 740, 1260, 818, 2, 1290, 779)],
           potong=(566, 400, 1436, 900), lebar_maks=1400)
    tandai("03-06-sel-selesai", [(672, 214, 746, 266, None, 0, 0)],
           potong=(566, 56, 1936, 460), lebar_maks=1600)
    tandai("03-08-sibuk",
           [(672, 290, 746, 342, 1, 640, 316), (1874, 126, 1918, 176, 2, 1850, 196),
            (758, 424, 1894, 704, 3, 1860, 454)],
           potong=(566, 56, 1936, 960), lebar_maks=1600)
    tandai("03-09-selesai",
           [(758, 458, 1894, 902, 1, 1860, 490), (758, 904, 1894, 942, 2, 1860, 923),
            (758, 970, 1894, 1212, 3, 1860, 1002),
            (1874, 126, 1918, 176, 4, 1850, 196)],
           potong=KANAN, lebar_maks=1600)
    tandai("03-13-perintah", [(758, 254, 1894, 334, None, 0, 0)],
           potong=(566, 56, 1936, 460), lebar_maks=1600)
    tandai("03-14-folder", [(72, 152, 560, 196, None, 0, 0)],
           potong=(0, 56, 568, 580), lebar_maks=1400)


if __name__ == "__main__":
    semua()
