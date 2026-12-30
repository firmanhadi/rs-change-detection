"""Tangkapan JupyterLab untuk Bab 4 (membaca hasil).

Butuh folder kerja netral berisi `konawe-mpc/` (salinan buku/hasil/konawe-mpc)
dan lingkungan dengan jupyterlab, playwright, earthchange[mpc,maps]:

    EC_ENV=... EC_RUMAH=... python tangkap_04_lab.py
"""

import json
import os
import shutil

from tangkap_jupyter import KERJA, SINI, Lab, matikan

ASAL = os.path.join(SINI, "..", "..", "hasil", "konawe-mpc")
SEL = [
    'import earthchange as ec\n\nrun = ec.Run("konawe-mpc", [])\n'
    "for nama in run.files:\n    print(nama)",
    'r = run.stats["results"]\nfor kunci, nilai in r.items():\n'
    '    print(f"{kunci:<14} {nilai}")',
]
PNG = "deforestation_dndvi_m3p333_122p25.png"


def siapkan():
    tujuan = os.path.join(KERJA, "konawe-mpc")
    if not os.path.exists(tujuan):
        shutil.copytree(ASAL, tujuan)
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"name": "python3", "language": "python",
                                      "display_name": "Python 3 (ipykernel)"}},
          "cells": [{"cell_type": "code", "id": f"s{i}", "source": s, "metadata": {},
                     "outputs": [], "execution_count": None}
                    for i, s in enumerate(SEL)]}
    with open(os.path.join(KERJA, "analisis-pertama.ipynb"), "w") as f:
        json.dump(nb, f)


def buka_dari_panel(hal, nama):
    hal.locator(f".jp-DirListing-item[title^='Name: {nama}']").first.dblclick()
    hal.wait_for_timeout(2500)


def lebarkan_panel(hal, titik):
    b = hal.locator(".lm-SplitPanel-handle:visible").first.bounding_box()
    hal.mouse.move(b["x"] + 1, b["y"] + 300)
    hal.mouse.down()
    hal.mouse.move(b["x"] + titik, b["y"] + 300, steps=8)
    hal.mouse.up()
    hal.wait_for_timeout(800)


def main():
    siapkan()
    with Lab(port=8894) as lab:
        h = lab.hal
        lab.potret("04-01-folder-hasil")
        # Notebook lebih dulu: JupyterLab baru membuat .ipynb_checkpoints di
        # folder hasil setelah berkas di dalamnya dibuka.
        lab.buka("analisis-pertama.ipynb")
        h.locator(".jp-Notebook .jp-CodeCell .cm-content").first.click()
        for _ in SEL:
            lab.jalankan()
            lab.tunggu_selesai()
        lab.potret("04-05-cetak-stats")
    with Lab(port=8894) as lab:
        h = lab.hal
        buka_dari_panel(h, "konawe-mpc")
        lebarkan_panel(h, 240)
        lab.potret("04-02-isi-folder")
        lebarkan_panel(h, -240)
        buka_dari_panel(h, PNG)
        h.locator(".jp-ImageViewer img").first.click()
        h.keyboard.press("-")
        h.wait_for_timeout(500)
        lab.potret("04-03-png-perubahan")
        buka_dari_panel(h, "stats.json")
        h.locator(".jp-RenderedJSON").get_by_text("results").first.click()
        h.wait_for_timeout(600)
        lab.potret("04-04-stats-json")
    matikan(8894)


if __name__ == "__main__":
    main()
