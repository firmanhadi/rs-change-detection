"""Tangkap tabel petak (CSV) di penampil JupyterLab untuk 15-bukaan-baru.qmd.

    EC_KERJA=/tmp/ecbook/tema-a/lab/belajar-earthchange \
        /tmp/ecbook/dasar-a/alat/bin/python tangkap_15_jupyter.py
"""

import os
import shutil

from anotasi import anotasi
from tangkap_jupyter import KERJA, SINI, Lab, matikan

HASIL = os.path.join(SINI, "..", "..", "hasil")
PORT = 8915

os.makedirs(KERJA, exist_ok=True)
for f in ("bukaan-konawe", "deforestasi-contoh"):
    shutil.copytree(os.path.join(HASIL, f), os.path.join(KERJA, f), dirs_exist_ok=True)

try:
    with Lab(port=PORT, lebar=1200, tinggi=640) as lab:
        lab.hal.locator(".jp-DirListing-item[title*='bukaan-konawe']").first.dblclick()
        lab.hal.wait_for_timeout(1500)
        butir = ".jp-DirListing-item[title*='.csv']"
        lab.hal.locator(butir).first.dblclick()
        lab.hal.wait_for_selector(".jp-CSVViewer", timeout=60000)
        lab.hal.wait_for_timeout(2500)
        lab.potret("15-01-tabel-petak")
        x, y, w, h = lab.kotak(butir)
        print(x, y, w, h, lab.kotak(".jp-CSVViewer"))
finally:
    matikan(PORT)

anotasi(sumber="mentah/15-01-tabel-petak.png", tujuan="15-01-tabel-petak.png",
        kotak=[(x, y, x + w, y + h, 1)], lebar_maks=1600)
