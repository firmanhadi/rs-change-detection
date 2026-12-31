"""Tangkapan peramban untuk Bab 2: halaman unduh Miniforge dan JupyterLab."""

import os
import sys

from playwright.sync_api import sync_playwright

from tangkap_jupyter import MENTAH, Lab, buka_peramban


def unduh():
    with sync_playwright() as p:
        br = buka_peramban(p)
        g = br.new_context(viewport={"width": 1000, "height": 860},
                           device_scale_factor=2, color_scheme="light",
                           locale="en-US").new_page()
        g.goto("https://conda-forge.org/download/", wait_until="networkidle")
        g.wait_for_timeout(1500)
        for a in g.locator("h2, main a:has(code)").all():
            k = a.bounding_box()
            print((a.inner_text() or "")[:30].replace("\n", " "),
                  [round(k[x] * 2) for x in ("x", "y", "width", "height")])
        g.screenshot(path=os.path.join(MENTAH, "02-02-unduh-miniforge.png"),
                     full_page=True)
        br.close()


def lab():
    with Lab(8898) as x:
        h = x.hal
        h.wait_for_timeout(7000)            # tunggu pemberitahuan hilang
        x.potret("02-12-launcher")
        for s in ("#jp-menu-panel", ".jp-FileBrowser", ".jp-Launcher",
                  ".jp-LauncherCard[data-category='Notebook']"):
            print(s, x.kotak(s))
        h.locator(".jp-LauncherCard[data-category='Notebook']").first.click()
        h.wait_for_selector(".jp-Notebook")
        h.wait_for_timeout(5000)
        x.ketik_sel('print("halo")')
        x.jalankan()
        x.tunggu_selesai()
        h.wait_for_timeout(1500)
        x.potret("02-13-notebook")
        for s in (".jp-FileBrowser", ".jp-NotebookPanel-toolbar", ".jp-CodeCell",
                  ".jp-OutputArea-child", ".jp-Notebook-ExecutionIndicator"):
            print(s, x.kotak(s))


if __name__ == "__main__":
    {"unduh": unduh, "lab": lab}[sys.argv[1]]()
