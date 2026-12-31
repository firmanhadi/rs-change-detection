"""Gambar akhir untuk bab "Membaca hasil": mentah/04-*.png -> 04-*.png."""

from buat_02 import tandai

KIRI = (66, 56, 1044, 560)       # panel berkas yang dilebarkan
KANAN = (566, 56, 1936, 1232)    # area kerja

if __name__ == "__main__":
    tandai("04-01-folder-hasil",
           [(4, 72, 60, 142, 1, 78, 142), (72, 258, 562, 302, 2, 400, 280)],
           potong=(0, 56, 1060, 470))
    tandai("04-02-isi-folder",
           [(92, 154, 130, 192, 1, 356, 172), (90, 258, 1030, 544, 2, 800, 400)],
           potong=KIRI)
    tandai("04-03-png-perubahan", [], potong=(0, 56, 1936, 1100))
    tandai("04-04-stats-json", [(620, 380, 1180, 806, 1, 1180, 380)],
           potong=(566, 56, 1936, 830))
    tandai("04-05-cetak-stats", [], potong=(566, 56, 1936, 1140))
