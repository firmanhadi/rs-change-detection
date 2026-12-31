"""Tangkapan layar JupyterLab untuk 40-proyek-mini.qmd: python tangkap_40.py

Folder `proyek-temayang` disalin dari buku/hasil/ ke folder kerja netral.
"""

import os
import shutil

SINI = os.path.dirname(os.path.abspath(__file__))
RUMAH = "/tmp/ecbook/kasus/rumah"
KERJA = os.path.join(RUMAH, "belajar-earthchange")
SUMBER = os.path.join(SINI, "..", "..", "hasil", "proyek-temayang")

os.makedirs(KERJA, exist_ok=True)
shutil.copytree(SUMBER, os.path.join(KERJA, "proyek-temayang"), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("LAPORAN.md"))


def jupyter():
    os.environ["EC_RUMAH"], os.environ["EC_KERJA"] = RUMAH, KERJA
    from tangkap_jupyter import Lab, matikan
    with Lab(port=8940) as lab:
        h = lab.hal
        h.locator(".jp-DirListing-item", has_text="proyek-temayang").dblclick()
        h.wait_for_timeout(1500)
        h.locator(".jp-DirListing-item", has_text="RINGKASAN.md").click(button="right")
        h.wait_for_timeout(600)
        h.locator(".lm-Menu-itemLabel", has_text="Open With").hover()
        h.wait_for_timeout(900)
        h.locator(".lm-Menu-itemLabel", has_text="Markdown Preview").click()
        h.wait_for_selector(".jp-MarkdownViewer h2", timeout=20000)
        h.wait_for_timeout(1500)
        lab.potret("40-01-ringkasan")
        print("daftar", lab.kotak(".jp-DirListing"))
        for i, t in enumerate(h.locator(".jp-MarkdownViewer h2").all_inner_texts()):
            print(t, lab.kotak(".jp-MarkdownViewer h2", i))
    matikan(8940)


if __name__ == "__main__":
    jupyter()
