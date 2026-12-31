"""Tangkap layar JupyterLab sungguhan dengan peramban tanpa jendela.

Dipakai ulang oleh bab lain:

    from tangkap_jupyter import Lab
    with Lab() as lab:
        lab.buka("analisis-pertama.ipynb")
        lab.potret("04-01-tabel")          # -> mentah/04-01-tabel.png

Server JupyterLab menyala saat `Lab` pertama dibuka dan mati sendiri saat skrip
berakhir, juga bila skripnya gagal. Tidak ada server yang ditinggal menyala.
Lihat README.md untuk lingkungan netral dan cara menjalankan tangkapan panjang.
"""

import atexit
import glob
import os
import signal
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

SINI = os.path.dirname(os.path.abspath(__file__))
MENTAH = os.path.join(SINI, "mentah")
LINGKUNGAN = os.environ.get("EC_ENV", "/tmp/ecbook/env")
RUMAH = os.path.realpath(os.environ.get("EC_RUMAH", "/tmp/ecbook/rumah"))
KERJA = os.environ.get("EC_KERJA", os.path.join(RUMAH, "belajar-earthchange"))
TOKEN = "belajar"


def buka_peramban(p):
    """Chromium dari Playwright; bila versinya tidak ada, pakai yang tersimpan."""
    try:
        return p.chromium.launch()
    except Exception:
        ada = sorted(glob.glob(os.path.expanduser(
            "~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/"
            "chrome-headless-shell")))
        if not ada:
            raise
        return p.chromium.launch(executable_path=ada[-1])


def env_netral():
    """Lingkungan proses tanpa nama pengguna, folder rumah, atau kunci."""
    return {"HOME": RUMAH, "USER": "nama", "LOGNAME": "nama",
            "LANG": "en_US.UTF-8", "TERM": "xterm-256color",
            "PATH": f"{LINGKUNGAN}/bin:/usr/bin:/bin:/usr/sbin:/sbin"}


def _hidup(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/api?token={TOKEN}", timeout=2)
        return True
    except OSError:
        return False


_SERVER = {}            # port -> proses yang dinyalakan skrip ini


def _nyalakan(port):
    """Nyalakan JupyterLab sebagai anak skrip ini; mati bersama skripnya."""
    if port in _SERVER and _SERVER[port].poll() is None:
        return          # Lab kedua dalam skrip yang sama: kernelnya dipakai lagi
    if _hidup(port):
        raise RuntimeError(f"Port {port} dipakai server lain; pilih port lain.")
    _SERVER[port] = subprocess.Popen(
        [f"{LINGKUNGAN}/bin/python", "-m", "jupyterlab", "--no-browser",
         f"--port={port}", "--ServerApp.port_retries=0",
         f"--IdentityProvider.token={TOKEN}"],
        cwd=KERJA, env=env_netral(), stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        if _hidup(port):
            return
        time.sleep(1)
    raise RuntimeError("JupyterLab tidak menyala")


def matikan(port):
    """Matikan server skrip ini lebih awal. Aman dipanggil berulang kali."""
    p = _SERVER.pop(port, None)
    if p is None or p.poll() is not None:
        return
    p.terminate()       # server ikut menutup kernelnya
    try:
        p.wait(20)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()


@atexit.register
def _matikan_semua():
    for port in list(_SERVER):
        matikan(port)


# Tanpa ini, SIGTERM menghentikan Python tanpa menjalankan atexit.
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))


class Lab:
    """JupyterLab dari LINGKUNGAN di folder KERJA + satu halaman peramban."""

    def __init__(self, port=8899, lebar=1000, tinggi=640):
        self.port = port
        self.ukuran = {"width": lebar, "height": tinggi}

    def __enter__(self):
        self.alamat = f"http://127.0.0.1:{self.port}"
        _nyalakan(self.port)
        self.pw = sync_playwright().start()
        self.br = buka_peramban(self.pw)
        self.hal = self.br.new_context(
            viewport=self.ukuran, device_scale_factor=2,
            color_scheme="light", locale="en-US",
            permissions=["clipboard-read", "clipboard-write"]).new_page()
        self.hal.goto(f"{self.alamat}/lab?token={TOKEN}&reset")
        self.hal.wait_for_selector(".jp-Launcher, .jp-Notebook", timeout=90000)
        self.hal.wait_for_timeout(2500)
        self.tutup_pemberitahuan()
        return self

    def __exit__(self, *_):
        self.br.close()
        self.pw.stop()          # servernya mati saat skrip berakhir

    def tutup_pemberitahuan(self):
        """Tolak tawaran berita Jupyter ("Would you like to get notified...")."""
        for t in self.hal.locator(".Toastify__toast button:has-text('No')").all():
            t.click()
        self.hal.wait_for_timeout(500)

    def buka(self, berkas):
        self.hal.goto(f"{self.alamat}/lab/tree/{berkas}?reset")
        self.hal.wait_for_selector(".jp-Notebook, .jp-Document", timeout=60000)
        self.hal.wait_for_timeout(2500)
        self.tutup_pemberitahuan()

    def potret(self, nama, elemen=None):
        os.makedirs(MENTAH, exist_ok=True)
        berkas = os.path.join(MENTAH, nama + ".png")
        (self.hal.locator(elemen).first if elemen else self.hal).screenshot(path=berkas)
        print("potret", nama, flush=True)
        return berkas

    # --- menulis dan menjalankan sel ------------------------------------
    def ketik_sel(self, kode, ke=-1):
        """Isi sel ke-`ke` (bawaan: sel terakhir) dengan `kode`."""
        sel = self.hal.locator(".jp-Notebook .jp-CodeCell")
        sel = sel.last if ke == -1 else sel.nth(ke)
        sel.locator(".cm-content").click()
        self.hal.keyboard.press("ControlOrMeta+a")
        self.hal.evaluate("t => navigator.clipboard.writeText(t)", kode)
        self.hal.keyboard.press("ControlOrMeta+v")
        self.hal.wait_for_timeout(500)

    def jalankan(self):
        """Shift-Enter pada sel yang aktif."""
        self.hal.keyboard.press("Shift+Enter")

    def tunggu_selesai(self, detik=900):
        """Sampai tidak ada lagi sel bertanda [*]."""
        self.hal.wait_for_timeout(800)
        self.hal.wait_for_function(
            "() => ![...document.querySelectorAll('.jp-InputPrompt')]"
            ".some(e => e.textContent.includes('*'))", timeout=detik * 1000)
        self.hal.wait_for_timeout(1200)

    def kotak(self, elemen, ke=0):
        """Kotak elemen dalam piksel gambar (skala 2): x, y, lebar, tinggi."""
        b = self.hal.locator(elemen).nth(ke).bounding_box()
        return [round(b[k] * 2) for k in ("x", "y", "width", "height")]

