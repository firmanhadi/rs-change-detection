"""Gambar akhir untuk bab "Menyiapkan Google Earth Engine"."""

from buat_02 import ke, tandai
from render_terminal import cari, gambar, layar


def terminal():
    b = layar("05-pustaka")
    gambar("05-pustaka", ke("05-01-pip-show"), [(1, cari(b, "Summary") + 1)])
    b = layar("05-masuk")
    # Alamat masuk (panjang dan sekali pakai) sengaja dipotong.
    alamat = cari(b, "https://")
    tunggu = cari(b, "Waiting for")
    gambar("05-masuk", ke("05-05-authenticate"), [(1, alamat), (tunggu, tunggu + 1)])
    b = layar("05-proyek")
    gambar("05-proyek", ke("05-06-set-project"), [(1, len(b))])


if __name__ == "__main__":
    tandai("05-02-noncommercial", [(320, 862, 1690, 938, 1, 1690, 900)],
           potong=(150, 110, 1850, 1240), lebar_maks=1400)
    tandai("05-03-panduan-akses", [(688, 906, 1300, 1104, 1, 1300, 1005)],
           potong=(580, 200, 1860, 1130), lebar_maks=1400)
    # Dipotong sebelum daftar lokasi kunci di bagian bawah pesan.
    tandai("05-04-belum-masuk", [], potong=(566, 56, 1936, 826))
    tandai("05-07-isi-folder", [(90, 498, 1030, 592, 1, 860, 545)],
           potong=(66, 56, 1044, 656))
    terminal()
