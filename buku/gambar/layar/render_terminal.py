"""Ubah rekaman terminal (mentah/*.ansi) menjadi gambar dengan rupa seragam.

Teksnya persis teks sesi yang direkam tangkap_terminal.py. Yang boleh
dilakukan di sini hanya memotong baris panjang; setiap potongan ditandai
"⋮ (N baris dipotong)". Tidak ada baris yang ditulis ulang.
"""

import html
import os

import pyte
from playwright.sync_api import sync_playwright

from tangkap_jupyter import buka_peramban

SINI = os.path.dirname(os.path.abspath(__file__))
MENTAH = os.path.join(SINI, "mentah")

WARNA = {"red": "#b3261e", "green": "#1a7f37", "brown": "#8a6100",
         "blue": "#0b57d0", "magenta": "#8e24aa", "cyan": "#00707f",
         "brightblack": "#6b6b6b", "brightred": "#b3261e",
         "brightgreen": "#1a7f37", "brightyellow": "#8a6100",
         "brightblue": "#0b57d0", "brightmagenta": "#8e24aa",
         "brightcyan": "#00707f"}

HALAMAN = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:18px;background:#fff;width:max-content}
.t{border:1px solid #c9ced3;border-radius:9px;overflow:hidden;width:%(lebar)dpx}
.b{background:#e9ecef;height:32px;display:flex;align-items:center;gap:8px;
   padding:0 13px;font:13px -apple-system,Helvetica,sans-serif;color:#444}
.b i{width:12px;height:12px;border-radius:50%%;background:#b9bfc5}
.b span{margin:auto;padding-right:60px}
pre{margin:0;padding:13px 16px 15px;background:#fbfbfa;color:#1d1d1f;
    font:16px/1.42 Menlo,Monaco,monospace;white-space:pre}
.p{color:#6b6b6b;font-style:italic}</style>
<div class="t"><div class="b"><i></i><i></i><i></i><span>Terminal</span></div>
<pre>%(isi)s</pre></div>"""


def layar(adegan, kolom=88):
    """Baris-baris layar (HTML, teks polos) setelah semua kode kendali diolah."""
    s = pyte.Screen(kolom, 4000)
    with open(os.path.join(MENTAH, adegan + ".ansi"), "rb") as f:
        pyte.ByteStream(s).feed(f.read())
    hasil = []
    for y in range(s.cursor.y + 1):
        baris, polos = "", ""
        for x in range(kolom):
            c = s.buffer[y][x]
            gaya = f"color:{WARNA[c.fg]};" if c.fg in WARNA else ""
            gaya += "font-weight:bold;" if c.bold else ""
            t = html.escape(c.data)
            baris += f'<span style="{gaya}">{t}</span>' if gaya else t
            polos += c.data
        hasil.append((baris, polos.rstrip()))
    return hasil


def cari(baris, teks, mulai=0):
    for i in range(mulai, len(baris)):
        if teks in baris[i][1]:
            return i
    raise ValueError(f"tidak ada baris berisi {teks!r}")


def gambar(adegan, keluar, potongan, lebar=900):
    """potongan: daftar (awal, akhir) indeks baris, akhir tidak termasuk."""
    b = layar(adegan)
    isi, sebelum = [], None
    for a, z in potongan:
        if sebelum is not None and a > sebelum:
            isi.append(f'<span class="p">⋮ ({a - sebelum} baris dipotong)</span>')
        isi += [x[0].rstrip() for x in b[a:z]]
        sebelum = z
    if len(b) - sebelum > 1:        # lebih dari sekadar prompt penutup
        isi.append(f'<span class="p">⋮ ({len(b) - sebelum} baris dipotong)</span>')
    with sync_playwright() as p:
        br = buka_peramban(p)
        g = br.new_context(device_scale_factor=2, color_scheme="light").new_page()
        g.set_content(HALAMAN % {"lebar": lebar, "isi": "\n".join(isi)})
        g.locator(".t").screenshot(path=keluar)
        br.close()
    print(os.path.basename(keluar), len(isi), "baris")
