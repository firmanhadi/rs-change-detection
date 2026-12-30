"""Tangkap folder hasil di JupyterLab untuk 10-vegetasi.qmd dan 11-api.qmd.

    EC_KERJA=/tmp/ecbook/tema-a/lab2/belajar-earthchange \
        /tmp/ecbook/dasar-a/alat/bin/python tangkap_10_jupyter.py
"""

import os
import shutil

from anotasi import anotasi
from tangkap_jupyter import KERJA, SINI, Lab, matikan

HASIL = os.path.join(SINI, "..", "..", "hasil")
PORT = 8915
KERJAAN = [  # (folder, gambar yang dibuka, nama, butir yang dibingkai bersama)
    ("riwayat-hutan-kalteng", "forest_loss_map.png", "10-01-folder-riwayat",
     ["forest_loss.tif"]),
    ("riwayat-api-banding", "fire_areas_comparison.png", "11-01-folder-banding",
     ["Jambi", "Riau", "Sumatera_Selatan"]),
]

os.makedirs(KERJA, exist_ok=True)
for f, *_ in KERJAAN:
    shutil.copytree(os.path.join(HASIL, f), os.path.join(KERJA, f), dirs_exist_ok=True)


def butir(nama):
    return f".jp-DirListing-item[title*='Name: {nama}']"


kotak = {}
try:
    for folder, gambar, nama, sorot in KERJAAN:
        with Lab(port=PORT, lebar=1000, tinggi=520) as lab:
            lab.hal.locator(butir(folder)).first.dblclick()
            lab.hal.wait_for_timeout(1500)
            lab.hal.locator(butir(gambar)).first.dblclick()
            lab.hal.wait_for_selector(".jp-ImageViewer img", timeout=60000)
            lab.hal.wait_for_timeout(2500)
            for _ in range(2):              # tombol "-": tiap tekan setengah ukuran
                lab.hal.locator(".jp-ImageViewer").click()
                lab.hal.keyboard.press("-")
            lab.hal.wait_for_timeout(800)
            lab.potret(nama)
            kotak[nama] = [lab.kotak(butir(s)) for s in sorot]
finally:
    matikan(PORT)

for nama, d in kotak.items():
    bingkai = (d[0][0], d[0][1], d[0][0] + d[0][2], d[-1][1] + d[-1][3])
    anotasi(sumber=f"mentah/{nama}.png", tujuan=f"{nama}.png",
            kotak=[bingkai], lebar_maks=1500)
