"""Tangkapan JupyterLab untuk Bab 6 dan 7.

    python tangkap_06_jupyter.py salah        # argumen salah ketik (tanpa unduhan)
    python tangkap_06_jupyter.py folder       # panel berkas berisi folder percobaan
    python tangkap_06_jupyter.py ringkasan    # RINGKASAN.md sebagai Markdown Preview

`folder` dan `ringkasan` menampilkan hasil run sungguhan yang disalin dari
buku/hasil/. Server Jupyter mati bersama skrip ini.
"""

import os
import shutil
import sys

from tangkap_jupyter import KERJA, Lab

PORT = 8906
SINI = os.path.dirname(os.path.abspath(__file__))
HASIL = os.path.join(SINI, "..", "..", "hasil")
FOLDER = ["konawe-mpc", "deforestasi-contoh", "konsep-bbox", "neraca-konawe-utara",
          "konsep-sebulan", "konsep-landsat",
          "citra-2023", "citra-2025"]
SALAH = '''ec.run("deforestation", out_dir="salah-ketik",
       lat=-3.333, lon=122.25, radus=5)'''


def salah():
    with Lab(PORT, tinggi=700) as lab:
        h = lab.hal
        h.locator(".jp-LauncherCard[data-category='Notebook']").first.click()
        h.wait_for_selector(".jp-Notebook")
        h.wait_for_timeout(5000)
        h.keyboard.press("ControlOrMeta+b")          # sembunyikan panel kiri
        lab.ketik_sel("import earthchange as ec")
        lab.jalankan()
        lab.tunggu_selesai()
        lab.ketik_sel(SALAH)
        lab.jalankan()
        lab.tunggu_selesai()
        lab.potret("06-01a-salah-atas")
        teks = h.locator(".jp-OutputArea-output pre")
        for i in range(teks.count()):
            print(i, repr(teks.nth(i).inner_text()[-160:]))
        h.evaluate("""() => {
            const n = [...document.querySelectorAll('.jp-OutputArea-output pre')]
                .find(e => e.textContent.includes('earthchange: error:'));
            n.scrollIntoView({block: 'end'}); }""")
        h.wait_for_timeout(500)
        lab.potret("06-01b-salah-galat")


def folder():
    for f in FOLDER:
        shutil.copytree(os.path.join(HASIL, f), os.path.join(KERJA, f),
                        dirs_exist_ok=True)
    kosong = os.path.join(KERJA, "Untitled.ipynb")      # sisa adegan `salah`
    if os.path.exists(kosong):
        os.rename(kosong, os.path.join(KERJA, "bab06-pola.ipynb"))
    with Lab(PORT, tinggi=640) as lab:
        m = lab.hal.mouse                   # lebarkan panel agar nama terbaca
        m.move(286, 400); m.down(); m.move(430, 400, steps=8); m.up()
        lab.hal.wait_for_timeout(1500)
        lab.potret("06-03-folder")
        print("panel", lab.kotak(".jp-FileBrowser"))


def ringkasan():
    with Lab(PORT, tinggi=700) as lab:
        h = lab.hal
        h.locator(".jp-DirListing-item[title*='kota-tembalang']").first.dblclick()
        h.wait_for_timeout(1500)
        h.locator(".jp-DirListing-item[title*='RINGKASAN.md']").first.click(button="right")
        h.wait_for_timeout(500)
        h.locator(".lm-Menu-item:has-text('Open With')").first.hover()
        h.wait_for_timeout(800)
        lab.potret("07-04a-menu")
        h.locator(".lm-Menu-item:has-text('Markdown Preview')").first.click()
        h.wait_for_timeout(2500)
        lab.potret("07-04b-pratinjau")


if __name__ == "__main__":
    for nama in sys.argv[1:]:
        globals()[nama]()
