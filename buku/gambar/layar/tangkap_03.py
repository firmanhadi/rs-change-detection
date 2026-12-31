"""Tangkapan JupyterLab untuk Bab 3. Run satelitnya sungguhan dan sekali saja.

    python tangkap_03.py

Folder kerja (EC_KERJA) harus kosong. Lamanya sekitar tiga menit, jadi jalankan
sebagai pekerjaan latar: lihat README.md.
"""

import sys

from tangkap_jupyter import Lab

PORT = 8899
BUKU = "analisis-pertama.ipynb"
RUN = '''run = ec.run("deforestation", out_dir="konawe-mpc",
             lat=-3.333, lon=122.25, radius=5,
             backend="mpc", map=True)'''


def awal(lab):
    h = lab.hal
    h.wait_for_timeout(6000)
    lab.potret("03-01-launcher")
    print("kartu", lab.kotak(".jp-LauncherCard[data-category='Notebook']"))
    h.locator(".jp-LauncherCard[data-category='Notebook']").first.click()
    h.wait_for_selector(".jp-Notebook")
    h.wait_for_timeout(5000)
    lab.potret("03-02-notebook-kosong")
    print("sel", lab.kotak(".jp-CodeCell"), "tab", lab.kotak(".lm-TabBar-tab.lm-mod-current", 0))
    h.locator("#jp-main-dock-panel .lm-TabBar-tab").first.click(button="right")
    h.wait_for_timeout(600)
    lab.potret("03-03-menu-ganti-nama")
    print("menu", lab.kotak(".lm-Menu-item[data-command='docmanager:rename']"))
    h.locator(".lm-Menu-item[data-command='docmanager:rename']").click()
    h.wait_for_selector(".jp-Dialog input")
    h.locator(".jp-Dialog input").fill(BUKU)
    h.wait_for_timeout(300)
    lab.potret("03-04-ganti-nama")
    print("dialog", lab.kotak(".jp-Dialog-content"))
    h.locator(".jp-Dialog .jp-mod-accept").click()
    h.wait_for_timeout(1500)
    lab.ketik_sel("import earthchange as ec")
    lab.potret("03-05-sel-pertama")
    lab.jalankan()
    lab.tunggu_selesai()
    lab.potret("03-06-sel-selesai")
    lab.ketik_sel(RUN)
    lab.potret("03-07-sel-run")
    lab.jalankan()
    h.wait_for_timeout(9000)
    lab.potret("03-08-sibuk")
    print("prompt", lab.kotak(".jp-InputPrompt", 1),
          "kernel", lab.kotak(".jp-Notebook-ExecutionIndicator"))
    h.keyboard.press("ControlOrMeta+s")
    h.wait_for_timeout(1500)


def lihat(lab, ke):
    """Gulir supaya sel ke-`ke` (0 = pertama) berada di atas layar."""
    lab.hal.evaluate("""k => document.querySelectorAll('.jp-Notebook .jp-CodeCell')[k]
                        .scrollIntoView({block: 'start'})""", ke)
    lab.hal.wait_for_timeout(1200)


def akhir(lab):
    h = lab.hal
    lab.tunggu_selesai()
    h.evaluate("""() => document.querySelectorAll('.jp-Notebook .jp-CodeCell')[1]
                  .scrollIntoView({block: 'end'})""")
    h.wait_for_timeout(1200)
    lab.potret("03-09-selesai")
    sel = [("run.files", "03-10-berkas"),
           ('from IPython.display import Image\n'
            'Image(run.find("*_map.png"))', "03-11-peta"),
           ('hasil = run.stats["results"]\n'
            'print("Terdampak  :", round(hasil["pct_affected"], 1), "%")\n'
            'print("Parah      :", round(hasil["pct_severe"], 1), "%")\n'
            'print("Citra 2023 :", hasil["scenes_pre"])\n'
            'print("Citra 2025 :", hasil["scenes_post"])', "03-12-angka"),
           ("print(run.command)", "03-13-perintah")]
    for i, (kode, nama) in enumerate(sel, 2):
        lab.ketik_sel(kode)
        lab.jalankan()
        lab.tunggu_selesai()
        h.wait_for_timeout(1500)
        lihat(lab, i)
        lab.potret(nama)
    h.keyboard.press("ControlOrMeta+s")
    h.wait_for_timeout(1500)
    h.locator(".jp-DirListing-item", has_text="konawe-mpc").first.dblclick()
    h.wait_for_timeout(1500)
    lab.potret("03-14-folder")


def semua():
    # Satu sesi peramban dari awal sampai akhir: keluaran yang tercetak saat
    # tidak ada peramban yang tersambung bisa hilang dari notebook.
    with Lab(PORT) as lab:
        awal(lab)
        akhir(lab)


if __name__ == "__main__":
    semua()
