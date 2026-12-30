"""Tangkap pop_cells.csv di penampil tabel JupyterLab (Bab 13).

    EC_KERJA=/tmp/ecbook/tema-b/rumah/belajar-earthchange \
        /tmp/ecbook/dasar-a/alat/bin/python tangkap_13_jupyter.py

Folder kerjanya sendiri, supaya tidak muncul di panel berkas bab lain.
"""

import os
import shutil

from tangkap_jupyter import KERJA, SINI, Lab, matikan

HASIL = os.path.join(SINI, "..", "..", "hasil")
PORT = 8913

os.makedirs(KERJA, exist_ok=True)
for f in ("kota-bekasi", "populasi-jawa"):
    shutil.copytree(os.path.join(HASIL, f), os.path.join(KERJA, f), dirs_exist_ok=True)

try:
    with Lab(port=PORT) as lab:
        lab.hal.locator(".jp-DirListing-item[title*='populasi-jawa']").first.dblclick()
        lab.hal.wait_for_timeout(1500)
        lab.hal.locator(".jp-DirListing-item[title*='pop_cells.csv']").first.dblclick()
        lab.hal.wait_for_selector(".jp-CSVViewer", timeout=60000)
        lab.hal.wait_for_timeout(2500)
        lab.potret("13-01-csv")
        print(lab.kotak(".jp-DirListing-item[title*='pop_cells.csv']"),
              lab.kotak(".jp-CSVViewer"))
finally:
    matikan(PORT)
