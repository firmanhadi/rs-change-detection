"""Tangkapan JupyterLab untuk Bab 5 (Earth Engine), tanpa akun apa pun.

Lingkungannya sengaja belum masuk ke Earth Engine: pesan galat yang tertangkap
adalah pesan yang benar-benar dilihat pembaca sebelum mendaftar.
"""

import json
import os
import shutil

from tangkap_04_lab import buka_dari_panel, lebarkan_panel
from tangkap_jupyter import KERJA, SINI, Lab, matikan

ASAL = os.path.join(SINI, "..", "..", "hasil", "deforestasi-contoh")
UJI = "import earthchange.gee_utils as g\n\ng.initialize_ee()"


def main():
    tujuan = os.path.join(KERJA, "deforestasi-contoh")
    if not os.path.exists(tujuan):
        shutil.copytree(ASAL, tujuan)
    sel = [{"cell_type": "code", "id": "s0", "source": UJI, "metadata": {},
            "outputs": [], "execution_count": None}]
    with open(os.path.join(KERJA, "uji-earth-engine.ipynb"), "w") as f:
        json.dump({"nbformat": 4, "nbformat_minor": 5, "cells": sel,
                   "metadata": {"kernelspec": {
                       "name": "python3", "language": "python",
                       "display_name": "Python 3 (ipykernel)"}}}, f)
    with Lab(port=8894) as lab:
        lab.buka("uji-earth-engine.ipynb")
        lab.hal.locator(".jp-Notebook .cm-content").first.click()
        lab.jalankan()
        lab.tunggu_selesai()
        lab.potret("05-04-belum-masuk")
    with Lab(port=8894) as lab:
        buka_dari_panel(lab.hal, "deforestasi-contoh")
        lebarkan_panel(lab.hal, 240)
        lab.potret("05-07-isi-folder")
    matikan(8894)


if __name__ == "__main__":
    main()
