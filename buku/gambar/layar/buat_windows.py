"""Gambar akhir dari Windows 11: Bab 2, Bab 4, dan Bab "Kalau ada masalah".

    python buat_windows.py

Berkas mentahnya tangkapan layar asli dari mesin uji Windows 11 (Desember 2026),
akun lokal biasa bernama `sari`, sudah dipotong ke jendela yang perlu saja.
Koordinat = piksel berkas mentah.
"""

from buat_02 import tandai


def bab02():
    tandai("02-16-win-cmd", [(39, 236, 484, 313, 1, 484, 275)])
    tandai("02-17-win-unduhan", [(253, 294, 1159, 329, 1, 600, 294)])
    tandai("02-18-win-just-me", [(28, 244, 245, 280, 1, 245, 262),
                                 (488, 529, 595, 559, 2, 597, 524)])
    tandai("02-19-win-opsi", [(26, 143, 410, 177, 1, 410, 160),
                              (26, 179, 450, 203, 2, 450, 191),
                              (486, 529, 593, 559, 3, 595, 524)])
    tandai("02-20-win-start-miniforge", [(40, 238, 488, 316, 1, 488, 277)])
    tandai("02-21-win-conda-versi", [])
    tandai("02-22-win-pasang-paket", [])
    tandai("02-23-win-berhenti", [])


def bab04():
    tandai("04-14-win-explorer", [(303, 77, 903, 125, 1, 303, 101),
                                  (259, 256, 1169, 510, 2, 1169, 383)])


def masalah():
    tandai("89-01-win-diblokir", [(140, 250, 1285, 288, None, 0, 0)])
    tandai("89-02-win-sac", [(120, 540, 230, 600, 1, 230, 570)])


if __name__ == "__main__":
    bab02()
    bab04()
    masalah()
