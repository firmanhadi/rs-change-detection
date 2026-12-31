"""Sampul depan dan belakang (A4, 210 x 297 mm) dari run nyata di buku.

Gambar sampul adalah perubahan NDVI Landsat 1990–1992 -> 2023–2025 di
Kalimantan Tengah dari Bab 10 (buku/hasil/deforestasi-kalteng-landsat).
Jalankan dari folder buku/:

    python gambar/sampul.py
"""

import glob
import os

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
import numpy as np
import rasterio

SINI = os.path.dirname(os.path.abspath(__file__))
BUKU = os.path.dirname(SINI)

# Palet identitas buku
HIJAU = "#1a5e47"
HIJAU_GELAP = "#134736"
MINT = "#d6efe4"
AKSEN = "#7ccbb0"
PUTIH = "#ffffff"

# A4 tepat dalam inci (210 mm x 297 mm)
A4 = (210 / 25.4, 297 / 25.4)


def _siapkan_font():
    """Muat IBM Plex Sans & Mono dari TeX Live bila tersedia, fallback ke DejaVu."""
    pola = "/usr/local/texlive/*/texmf-dist/fonts/opentype/ibm/plex/IBMPlex*.otf"
    ditemukan = False
    for berkas in sorted(glob.glob(pola)):
        try:
            font_manager.fontManager.addfont(berkas)
            ditemukan = True
        except Exception:
            pass
    if ditemukan:
        plt.rcParams["font.family"] = "IBM Plex Sans"
        return "IBM Plex Sans", "IBM Plex Mono"
    return "DejaVu Sans", "DejaVu Sans Mono"


FONT_SANS, FONT_MONO = _siapkan_font()

tif_list = sorted(
    glob.glob(os.path.join(BUKU, "hasil", "deforestasi-kalteng-landsat", "*.tif"))
)
if not tif_list:
    raise FileNotFoundError(
        "GeoTIFF tidak ditemukan di buku/hasil/deforestasi-kalteng-landsat/"
    )

with rasterio.open(tif_list[0]) as src:
    data = src.read(1).astype(float)
    if src.nodata is not None:
        data[data == src.nodata] = np.nan


def _latar(fig, warna=HIJAU):
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.add_patch(Rectangle((0, 0), 1, 1, color=warna, transform=ax.transAxes))
    return ax


# ========================================================================
# SAMPUL DEPAN (A4)
# ========================================================================
fig = plt.figure(figsize=A4)
ax_bg = _latar(fig, HIJAU)

# Bagian atas (61% tinggi): raster nyata perubahan NDVI Kalimantan Tengah
img = fig.add_axes([0, 0.39, 1, 0.61])
h, w = data.shape
side = min(h, int(w * 0.61 * A4[1] / A4[0]))
img.imshow(
    data[:side, :],
    cmap="RdYlGn",
    vmin=-0.4,
    vmax=0.4,
    interpolation="nearest",
    aspect="auto",
)
img.set_axis_off()

# Garis pemisah tipis antara peta dan bidang tipografi hijau
ax_bg.add_patch(Rectangle((0, 0.386), 1, 0.004, color=AKSEN, transform=ax_bg.transAxes))

# Keterangan sumber citra yang ringkas di sudut kanan bawah bidang peta
fig.text(
    0.965,
    0.402,
    "Perubahan NDVI Landsat 1990–1992 → 2023–2025 · Kalimantan Tengah",
    color=PUTIH,
    fontsize=7.2,
    fontfamily=FONT_SANS,
    ha="right",
    va="bottom",
    bbox=dict(facecolor=HIJAU_GELAP, edgecolor="none", alpha=0.82, pad=3.5),
)

# Bidang bawah (38.6% tinggi): judul, subjudul, penulis & afiliasi
t = fig.add_axes([0, 0, 1, 0.386])
t.set_axis_off()

# Strip gelap tipis di kaki halaman untuk jangkar nama penulis
t.add_patch(Rectangle((0, 0), 1, 0.20, color=HIJAU_GELAP, transform=t.transAxes))

t.text(
    0.095,
    0.85,
    "Deteksi Perubahan\ndengan Citra Satelit",
    color=PUTIH,
    fontsize=34,
    fontweight="bold",
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.12,
)

t.text(
    0.095,
    0.455,
    "Panduan praktis earthchange dengan Python\nuntuk kasus-kasus Indonesia",
    color=MINT,
    fontsize=14.5,
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.42,
)

t.text(
    0.095,
    0.095,
    "Firman Hadi  ·  L.M. Sabri  ·  Y. Wahyuddin",
    color=PUTIH,
    fontsize=13,
    fontweight="medium",
    fontfamily=FONT_SANS,
    va="center",
)

t.text(
    0.905,
    0.095,
    "Universitas Diponegoro",
    color=MINT,
    fontsize=10.5,
    fontfamily=FONT_SANS,
    va="center",
    ha="right",
)

for ext, dpi in (("png", 180), ("pdf", None)):
    fig.savefig(os.path.join(SINI, f"sampul-depan.{ext}"), dpi=dpi)
plt.close(fig)


# ========================================================================
# SAMPUL BELAKANG (A4)
# ========================================================================
fig = plt.figure(figsize=A4)
bg_back = _latar(fig, HIJAU)
# Pita atas & pita kaki yang serasi dengan sampul depan
bg_back.add_patch(Rectangle((0, 0.968), 1, 0.032, color=HIJAU_GELAP, transform=bg_back.transAxes))
bg_back.add_patch(Rectangle((0, 0.964), 1, 0.004, color=AKSEN, transform=bg_back.transAxes))
bg_back.add_patch(Rectangle((0, 0), 1, 0.145, color=HIJAU_GELAP, transform=bg_back.transAxes))

ax = fig.add_axes([0.10, 0.17, 0.80, 0.74])
ax.set_axis_off()

ax.text(
    0,
    0.98,
    "Data satelit sudah gratis bertahun-tahun.\nKemampuan memakainya belum.",
    color=PUTIH,
    fontsize=17,
    fontweight="bold",
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.32,
)

# Garis aksen pendek di bawah kalimat pembuka
ax.add_patch(Rectangle((0, 0.86), 0.16, 0.005, color=AKSEN, transform=ax.transAxes))

paragraf_1 = (
    "Buku praktikum langkah demi langkah ini memandu Anda memakai earthchange,\n"
    "paket Python untuk mendeteksi perubahan permukaan bumi dari citra satelit\n"
    "gratis. Anda mulai dari nol: menyiapkan lingkungan Python dan JupyterLab,\n"
    "menjalankan analisis pertama tanpa akun terlebih dahulu, membuka peta PNG,\n"
    "GeoTIFF di QGIS, dan stats.json, lalu beralih ke Google Earth Engine."
)

ax.text(
    0,
    0.825,
    paragraf_1,
    color=MINT,
    fontsize=11.4,
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.55,
)

ax.text(
    0,
    0.60,
    "DI DALAM BUKU INI",
    color=AKSEN,
    fontsize=9.5,
    fontweight="bold",
    fontfamily=FONT_SANS,
    va="top",
)

butir = (
    "•  Kasus berlanjut di Konawe Utara — dari deteksi deforestasi pertama\n"
    "   hingga membandingkan backend, parameter, dan bukaan lahan baru.\n\n"
    "•  Praktikum per tema dan studi kasus Indonesia — hutan, tambang, karhutla,\n"
    "   asap, banjir dan pesisir, pertumbuhan kota, serta pemanasan pulau kecil.\n\n"
    "•  Kejujuran data — batasan citra satelit, pilihan lapisan gambut yang bisa\n"
    "   mengubah angka empat kali lipat, dan cara kerja yang dapat diulang.\n\n"
    "•  Proyek mini di Bagian V — menerapkan seluruh alur untuk kabupaten Anda."
)

ax.text(
    0,
    0.555,
    butir,
    color=PUTIH,
    fontsize=10.8,
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.42,
)

paragraf_2 = (
    "Angka, tabel, dan peta di buku ini berasal dari run sungguhan. Tidak perlu\n"
    "mahir memrogram: cukup ikuti tiap langkah, periksa hasilnya, dan biasakan\n"
    "selalu mengutip sumber datanya."
)

ax.text(
    0,
    0.16,
    paragraf_2,
    color=MINT,
    fontsize=10.8,
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.52,
)

# Metadata di pita bawah
foot = fig.add_axes([0.10, 0.025, 0.80, 0.10])
foot.set_axis_off()
foot.text(
    0,
    0.72,
    "Teks: CC BY-NC-SA 4.0  ·  Kode: MIT\n"
    "firmanhadi.github.io/rs-change-detection/buku",
    color=MINT,
    fontsize=9.8,
    fontfamily=FONT_SANS,
    va="top",
    linespacing=1.55,
)
foot.text(
    1,
    0.52,
    "pip install earthchange",
    color=PUTIH,
    fontsize=10.5,
    fontfamily=FONT_MONO,
    va="center",
    ha="right",
    bbox=dict(facecolor=HIJAU, edgecolor=AKSEN, linewidth=0.9, boxstyle="round,pad=0.45"),
)

fig.savefig(os.path.join(SINI, "sampul-belakang.pdf"))
plt.close(fig)
print("Selesai: sampul-depan.png, sampul-depan.pdf, sampul-belakang.pdf")
