"""Gambar akhir Bab 2: terminal dari rekaman, peramban dari mentah/*.png.

    python buat_02.py            # semua
    python buat_02.py terminal   # hanya dari rekaman terminal
"""

import os
import sys

from anotasi import anotasi
from render_terminal import cari, gambar, layar

SINI = os.path.dirname(os.path.abspath(__file__))


def ke(nama):
    return os.path.join(SINI, nama + ".png")


def mentah(nama):
    return os.path.join(SINI, "mentah", nama + ".png")


def terminal():
    b = layar("02-halo")
    gambar("02-halo", ke("02-01-terminal-halo"), [(0, len(b))])

    b = layar("02-miniforge")
    lis = cari(b, "Miniforge installer code uses")
    tanya = cari(b, "Do you accept the license")
    gambar("02-miniforge", ke("02-03-pasang-lisensi"),
           [(0, lis + 3), (tanya, tanya + 2)])
    lok = cari(b, "will now be installed into")
    init = cari(b, "Do you wish to update your shell")
    ubah = cari(b, "modified  ")
    gambar("02-miniforge", ke("02-04-pasang-inisialisasi"),
           [(lok, cari(b, ">>>", lok) + 1), (init, cari(b, ">>> yes", init) + 1),
            (ubah, cari(b, "For changes to take effect") + 1)])

    b = layar("02-conda")
    gambar("02-conda", ke("02-05-conda-versi"), [(0, len(b))])

    b = layar("02-buat")
    setuju = cari(b, "Proceed ([y]/n)?")
    gambar("02-buat", ke("02-06-buat-environment"),
           [(0, 1), (setuju, setuju + 1),
            (cari(b, "# To activate this environment") - 1, len(b))])

    b = layar("02-aktif")
    gambar("02-aktif", ke("02-07-aktifkan"), [(0, len(b))])

    b = layar("02-pasang")
    suk = cari(b, "Successfully installed")
    gambar("02-pasang", ke("02-08-pasang-paket"),
           [(1, 4), (suk, suk + 6), (len(b) - 1, len(b))])

    b = layar("02-periksa")
    daf = cari(b, "earthchange --list")
    gambar("02-periksa", ke("02-09-periksa"),
           [(1, 4), (daf, daf + 10)])

    b = layar("02-folder")
    gambar("02-folder", ke("02-10-folder"), [(1, len(b))])

    b = layar("02-jupyter")
    gambar("02-jupyter", ke("02-11-jupyter-lab"),
           [(1, 3), (cari(b, "Serving notebooks"), cari(b, "Use Control-C") + 2)])
    gambar("02-jupyter", ke("02-14-berhenti"),
           [(cari(b, "^C["), len(b))])

    b = layar("02-besok")
    gambar("02-besok", ke("02-15-besok"),
           [(0, 3), (cari(b, "is running at"), cari(b, "Use Control-C") + 2)])


def tandai(nama, tanda, potong=(0, 0, 2000, 1280), lebar_maks=1800):
    """Potong dan beri tanda. tanda: (x1, y1, x2, y2, nomor, xn, yn).

    Semua koordinat memakai piksel gambar mentah; nomor None = tanpa lencana.
    """
    dx, dy = potong[0], potong[1]
    anotasi(sumber=mentah(nama), tujuan=ke(nama), potong=potong,
            kotak=[{"box": (t[0] - dx, t[1] - dy, t[2] - dx, t[3] - dy),
                    "isi_transparan": False} for t in tanda],
            nomor=[(t[4], t[5] - dx, t[6] - dy) for t in tanda if t[4]],
            lebar_maks=lebar_maks)


def peramban():
    tandai("02-02-unduh-miniforge",
           [(240, 666, 964, 1162, 1, 240, 666), (1036, 666, 1760, 1162, 2, 1036, 666),
            (1036, 1794, 1760, 2290, 3, 1036, 1794)],
           potong=(0, 500, 2000, 2330), lebar_maks=1400)
    tandai("02-12-launcher",
           [(70, 4, 836, 54, 1, 880, 30), (72, 66, 560, 1220, 2, 316, 640),
            (590, 142, 1912, 1210, 3, 1500, 420), (752, 310, 976, 530, 4, 976, 420)])
    tandai("02-13-notebook",
           [(750, 206, 1898, 274, 1, 1500, 240), (750, 280, 1898, 324, 2, 1500, 302),
            (750, 334, 1898, 404, 3, 1500, 370), (1612, 126, 1918, 176, 4, 1540, 150)],
           potong=(566, 56, 1936, 480), lebar_maks=1600)


def mac():
    """About This Mac, tangkapan layar penulis. Nomor seri sudah dikaburkan
    di berkas mentahnya; koordinat = berkas mentah."""
    tandai("02-24-mac-about", [(188, 594, 404, 626, 1, 404, 610)],
           potong=(0, 0, 576, 1022))
    # Untuk Bab 4: daftar berkas di Finder. Berkas mentahnya hanya memuat
    # daftarnya; bilah sisi, judul, dan baris alamat sudah dibuang.
    tandai("04-15-mac-finder", [], potong=(0, 0, 1348, 288))


if __name__ == "__main__":
    mau = sys.argv[1:]
    if not mau or "terminal" in mau:
        terminal()
    if not mau or "peramban" in mau:
        peramban()
    if not mau or "mac" in mau:
        mac()
