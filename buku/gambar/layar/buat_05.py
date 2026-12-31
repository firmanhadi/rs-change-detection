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


def konsol():
    """Google Cloud Console, dari rekaman layar kursus (21 November 2026).

    Berkas mentahnya sudah dipotong ke isi halaman saja: akun, bilah alamat,
    dan nama proyek tidak pernah masuk ke folder ini. Koordinat = berkas mentah.
    """
    tandai("05-08-proyek-baru", [(34, 258, 748, 316, 1, 748, 287),
                                 (42, 322, 516, 358, 2, 20, 340),
                                 (34, 492, 129, 537, 3, 34, 514)])
    tandai("05-09-jenis-lembaga", [(88, 190, 712, 256, 1, 712, 223)])
    tandai("05-10-kelayakan", [(73, 206, 737, 258, 1, 737, 232),
                               (73, 412, 170, 500, 2, 170, 456),
                               (73, 511, 258, 557, 3, 258, 534)])
    tandai("05-11-tier", [(72, 288, 746, 374, 1, 746, 374)])
    tandai("05-12-aktifkan-api", [(652, 312, 738, 358, 1, 652, 335)])
    tandai("05-13-terdaftar", [(18, 20, 1090, 168, 1, 1090, 94),
                               (18, 483, 1088, 695, 2, 1088, 589)])
    tandai("05-14-peran", [(23, 8, 330, 68, 1, 330, 43),
                           (23, 146, 358, 205, 2, 358, 180)])
    tandai("05-15-tambah-kunci", [(319, 8, 387, 53, 1, 303, 30),
                                  (18, 471, 151, 516, 2, 172, 493),
                                  (30, 527, 195, 572, 3, 218, 549)])
    tandai("05-16-kunci-json", [(58, 214, 222, 286, 1, 222, 250),
                                (694, 428, 796, 478, 2, 694, 453)])


def masuk():
    """Halaman masuk Google, tangkapan layar penulis (31 Desember 2026).

    Nama, foto, dan alamat akun sudah diganti batang abu-abu oleh penulis
    sebelum berkasnya masuk ke folder ini. Koordinat = berkas mentah.
    """
    tandai("05-17-pilih-akun", [(640, 176, 1190, 862, 1, 1190, 520)])
    tandai("05-18-persetujuan", [(924, 1173, 1179, 1231, 1, 1179, 1173)])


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
    konsol()
