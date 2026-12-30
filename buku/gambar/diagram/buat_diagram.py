"""Pembuat empat diagram konsep buku "Deteksi Perubahan dengan Citra Satelit".

Menghasilkan masing-masing diagram dalam tiga format sekaligus (.png 300 DPI,
.svg, dan .pdf) agar tajam di HTML maupun PDF A4:

  1. 01-alur-analisis    : Pertanyaan -> skenario -> ec.run(...) -> folder hasil -> periksa -> laporan
  2. 02-komposit-median  : Beberapa citra berawan -> komposit median per piksel -> satu citra bersih
  3. 03-jendela-waktu    : Perbandingan jendela pre/post vs kejadian tunggal (banjir)
  4. 04-peta-buku        : Lima bagian buku & jalur kasus berlanjut Konawe Utara, Sulawesi Tenggara

Jalankan dari mana saja:

    python buku/gambar/diagram/buat_diagram.py
"""

from __future__ import annotations

import glob
import os

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

SINI = os.path.dirname(os.path.abspath(__file__))

# Palet buku yang konsisten & aman untuk cetak/buta warna
HIJAU = "#1a5e47"
HIJAU_MUDA = "#e8f3ee"
HIJAU_SEDANG = "#499c7c"
TEAL = "#0e6b74"
TEAL_MUDA = "#eaf5f6"
TERAKOTA = "#a6461b"
TERAKOTA_MUDA = "#fcf1eb"
NILA = "#493f84"
NILA_MUDA = "#f1effa"
SLATE = "#2f4858"
SLATE_MUDA = "#eff3f5"
AMBER = "#c47314"
AMBER_MUDA = "#fdf5e8"
TINTA = "#1d2420"
REDUP = "#53625b"
GARIS = "#c3cfc9"
PUTIH = "#ffffff"
BG_KARTU = "#f8faf9"


def _siapkan_font() -> tuple[str, str]:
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
        plt.rcParams["svg.fonttype"] = "none"
        return "IBM Plex Sans", "IBM Plex Mono"
    return "DejaVu Sans", "DejaVu Sans Mono"


FONT_SANS, FONT_MONO = _siapkan_font()


def _simpan(fig: plt.Figure, nama: str) -> None:
    for ext in ("png", "svg", "pdf"):
        jalur = os.path.join(SINI, f"{nama}.{ext}")
        kwargs = {"bbox_inches": "tight", "pad_inches": 0.14, "facecolor": PUTIH}
        if ext == "png":
            kwargs["dpi"] = 300
        fig.savefig(jalur, **kwargs)
    plt.close(fig)
    print(f"Tersimpan: {nama}.{{png,svg,pdf}}")


def _kotak(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str = PUTIH,
    ec: str = HIJAU,
    lw: float = 1.4,
    r: float = 0.12,
    ls: str = "-",
    zorder: int = 2,
):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _panah(ax, p1, p2, *, color=REDUP, lw=1.6, rad=0.0, ls="-", zorder=4):
    arr = FancyArrowPatch(
        p1,
        p2,
        arrowstyle="-|>,head_length=6.5,head_width=4",
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


# ========================================================================
# DIAGRAM 1: Alur satu analisis
# ========================================================================
def buat_01_alur_analisis() -> None:
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    ax.set_xlim(0, 14.4)
    ax.set_ylim(0, 7.25)
    ax.axis("off")

    ax.text(
        0.15,
        6.90,
        "Alur satu analisis di earthchange",
        fontsize=12.5,
        fontweight="bold",
        color=TINTA,
        va="center",
    )
    ax.text(
        0.15,
        6.45,
        "Dari pertanyaan spasial hingga laporan yang dapat diperiksa ulang",
        fontsize=9.2,
        color=REDUP,
        va="center",
    )

    # Baris atas: 1 -> 2 -> 3
    langkah_atas = [
        (0.25, 4.10, 3.85, 1.85, "1", "Pertanyaan",
         "Apa yang berubah,\ndi mana, dan kapan?", HIJAU, HIJAU_MUDA, FONT_SANS),
        (5.25, 4.10, 3.85, 1.85, "2", "Skenario",
         "Pilih skenario yang cocok\n(mis. deforestation)", TEAL, TEAL_MUDA, FONT_SANS),
        (10.25, 4.10, 3.90, 1.85, "3", "ec.run(...)",
         "Ambil citra & hitung perubahan\n(MPC atau Earth Engine)", HIJAU, HIJAU_MUDA, FONT_MONO),
    ]

    for x, y, w, h, no, judul, sub, warna, bg, fjudul in langkah_atas:
        _kotak(ax, x, y, w, h, fc=bg, ec=warna, lw=1.6, r=0.18)
        ax.add_patch(Circle((x + 0.42, y + h - 0.42), 0.24, facecolor=warna, edgecolor="none", zorder=4))
        ax.text(x + 0.42, y + h - 0.42, no, color=PUTIH, fontsize=9.5, fontweight="bold",
                ha="center", va="center", zorder=5)
        ax.text(x + 0.80, y + h - 0.42, judul, color=warna, fontsize=11, fontweight="bold",
                fontfamily=fjudul, va="center", zorder=5)
        ax.text(x + 0.30, y + 0.65, sub, color=TINTA, fontsize=8.8, va="center", linespacing=1.4, zorder=5)

    _panah(ax, (4.16, 5.02), (5.17, 5.02), color=HIJAU, lw=1.8)
    _panah(ax, (9.16, 5.02), (10.17, 5.02), color=HIJAU, lw=1.8)

    # Jalur bersih dari langkah 3 (kanan atas) turun ke langkah 4 (kiri bawah)
    ax.plot([12.20, 12.20, 2.65, 2.65], [4.10, 3.42, 3.42, 2.94],
            color=HIJAU, lw=1.6, solid_capstyle="round", zorder=3)
    _panah(ax, (2.65, 3.10), (2.65, 2.82), color=HIJAU, lw=1.8)

    # Langkah 4: Folder hasil (3 kartu berkas proporsional, tidak meluap)
    _kotak(ax, 0.25, 0.65, 5.05, 2.12, fc=SLATE_MUDA, ec=SLATE, lw=1.6, r=0.18)
    ax.add_patch(Circle((0.67, 2.36), 0.24, facecolor=SLATE, edgecolor="none", zorder=4))
    ax.text(0.67, 2.36, "4", color=PUTIH, fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=5)
    ax.text(1.03, 2.36, "Folder hasil", color=SLATE, fontsize=11, fontweight="bold", va="center", zorder=5)

    berkas_kartu = [
        (0.45, 0.85, 1.32, "PNG", "Peta &\npratinjau"),
        (1.92, 0.85, 1.48, "GeoTIFF", "Buka di\nQGIS"),
        (3.55, 0.85, 1.56, "stats.json", "Angka &\nsumber"),
    ]
    for bx, by, bw, bjudul, bsub in berkas_kartu:
        _kotak(ax, bx, by, bw, 1.12, fc=PUTIH, ec=GARIS, lw=1.1, r=0.10, zorder=4)
        ax.text(bx + bw / 2, by + 0.83, bjudul, color=HIJAU, fontsize=7.9, fontweight="bold",
                fontfamily=FONT_MONO, ha="center", va="center", zorder=5)
        ax.text(bx + bw / 2, by + 0.36, bsub, color=REDUP, fontsize=7.6,
                ha="center", va="center", linespacing=1.25, zorder=5)

    # Langkah 5: Periksa
    _kotak(ax, 6.00, 0.65, 3.65, 2.12, fc=TERAKOTA_MUDA, ec=TERAKOTA, lw=1.6, r=0.18)
    ax.add_patch(Circle((6.42, 2.36), 0.24, facecolor=TERAKOTA, edgecolor="none", zorder=4))
    ax.text(6.42, 2.36, "5", color=PUTIH, fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=5)
    ax.text(6.78, 2.36, "Periksa", color=TERAKOTA, fontsize=11, fontweight="bold", va="center", zorder=5)
    ax.text(
        6.28,
        1.40,
        "Cek tutupan awan, jumlah\ncitra, ambang, dan batasan\ndata sebelum percaya angka",
        color=TINTA,
        fontsize=8.6,
        va="center",
        linespacing=1.38,
        zorder=5,
    )

    # Langkah 6: Laporan
    _kotak(ax, 10.35, 0.65, 3.80, 2.12, fc=NILA_MUDA, ec=NILA, lw=1.6, r=0.18)
    ax.add_patch(Circle((10.77, 2.36), 0.24, facecolor=NILA, edgecolor="none", zorder=4))
    ax.text(10.77, 2.36, "6", color=PUTIH, fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=5)
    ax.text(11.13, 2.36, "Laporan", color=NILA, fontsize=11, fontweight="bold", va="center", zorder=5)
    ax.text(
        10.63,
        1.40,
        "Sajikan peta & angka\nbersama periode, sensor,\ndan catatan keterbatasan",
        color=TINTA,
        fontsize=8.6,
        va="center",
        linespacing=1.38,
        zorder=5,
    )

    _panah(ax, (5.36, 1.71), (5.92, 1.71), color=SLATE, lw=1.8)
    _panah(ax, (9.71, 1.71), (10.27, 1.71), color=NILA, lw=1.8)

    # Panah umpan balik putus-putus dari Periksa kembali ke Skenario (dengan jembatan putih bersih)
    ax.plot([7.25, 7.25], [3.34, 3.50], color=PUTIH, lw=5.5, zorder=4)
    _panah(ax, (7.25, 2.82), (7.25, 4.04), color=TERAKOTA, lw=1.5, ls="--", zorder=5)
    ax.text(
        7.50,
        3.74,
        "Ubah parameter bila perlu",
        color=TERAKOTA,
        fontsize=7.9,
        fontstyle="italic",
        va="center",
        bbox=dict(facecolor=PUTIH, edgecolor="none", pad=1.8),
        zorder=6,
    )

    _simpan(fig, "01-alur-analisis")


# ========================================================================
# DIAGRAM 2: Komposit median (beberapa citra berawan -> satu citra bersih)
# ========================================================================
def buat_02_komposit_median() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 4.5))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    ax.text(0.15, 6.28, "Cara kerja komposit median (per piksel)",
            fontsize=12.5, fontweight="bold", color=TINTA, va="center")
    ax.text(0.15, 5.82, "Beberapa citra berawan di lokasi yang sama digabung menjadi satu citra bersih",
            fontsize=9.2, color=REDUP, va="center")

    # Warna skematis tutupan lahan (tanpa angka rekaan)
    HUTAN = "#2d7d5a"
    TERBUKA = "#c98b5b"
    AWAN = "#eef3f5"
    AWAN_TIPIS = "#c7d8dc"
    SOROT = "#c93b2b"

    # Pola grid 4x4: kiri-atas dan kanan hutan, tengah-bawah bukaan lahan
    dasar = [
        [HUTAN, HUTAN, HUTAN, HUTAN],
        [HUTAN, HUTAN, TERBUKA, HUTAN],
        [HUTAN, TERBUKA, TERBUKA, HUTAN],
        [HUTAN, HUTAN, TERBUKA, HUTAN],
    ]

    # 5 citra dengan posisi awan berbeda; piksel sorotan di (baris=1, kolom=2) = TERBUKA
    pola_awan = [
        {(0, 0), (0, 1), (1, 1), (1, 2)},          # Citra 1: piksel sorotan tertutup awan
        {(2, 0), (3, 0), (3, 1)},                  # Citra 2: piksel sorotan bersih
        {(0, 2), (0, 3), (1, 3)},                  # Citra 3: piksel sorotan bersih
        {(1, 2), (2, 2), (2, 3)},                  # Citra 4: piksel sorotan awan tipis
        {(3, 2), (3, 3), (0, 0)},                  # Citra 5: piksel sorotan bersih
    ]
    status_sorotan = ["Awan tebal", "Lahan terbuka", "Lahan terbuka", "Awan tipis", "Lahan terbuka"]
    warna_status = [AWAN, TERBUKA, TERBUKA, AWAN_TIPIS, TERBUKA]

    def gambar_grid(ox, oy, ukuran_sel, awan_set, tipiskan=False, sorot=True, label=None):
        s = ukuran_sel
        for r in range(4):
            for c in range(4):
                warna_sel = dasar[r][c]
                if (r, c) in awan_set:
                    warna_sel = AWAN_TIPIS if tipiskan else AWAN
                rect = Rectangle(
                    (ox + c * s, oy + (3 - r) * s),
                    s,
                    s,
                    facecolor=warna_sel,
                    edgecolor=PUTIH,
                    linewidth=0.7,
                    zorder=3,
                )
                ax.add_patch(rect)
        ax.add_patch(Rectangle((ox, oy), 4 * s, 4 * s, fill=False, edgecolor=SLATE, linewidth=1.1, zorder=4))
        if sorot:
            ax.add_patch(
                Rectangle(
                    (ox + 2 * s, oy + 2 * s),
                    s,
                    s,
                    fill=False,
                    edgecolor=SOROT,
                    linewidth=1.8,
                    zorder=6,
                )
            )
        if label:
            ax.text(ox + 2 * s, oy - 0.22, label, fontsize=7.9, color=REDUP, ha="center", va="top")

    # Kiri: 5 citra dari satu periode
    _kotak(ax, 0.15, 0.50, 4.55, 4.95, fc=BG_KARTU, ec=GARIS, lw=1.2, r=0.16)
    ax.text(2.42, 5.15, "Kumpulan citra dalam satu periode", fontsize=9.1, fontweight="bold",
            color=SLATE, ha="center", va="center")

    posisi_citra = [
        (0.42, 3.40, "Citra 1", False),
        (1.88, 3.40, "Citra 2", False),
        (3.34, 3.40, "Citra 3", False),
        (1.12, 1.32, "Citra 4", True),
        (2.62, 1.32, "Citra 5", False),
    ]
    for i, (cx, cy, lbl, tipis) in enumerate(posisi_citra):
        gambar_grid(cx, cy, 0.275, pola_awan[i], tipiskan=tipis, sorot=True, label=lbl)

    # Tengah: tumpukan pengamatan untuk 1 piksel yang sama (lebar lega, bebas tumpuk)
    _kotak(ax, 5.15, 0.50, 4.65, 4.95, fc=HIJAU_MUDA, ec=HIJAU, lw=1.4, r=0.16)
    ax.text(7.48, 5.15, "Satu piksel (kotak merah)", fontsize=9.3, fontweight="bold",
            color=HIJAU, ha="center", va="center")
    ax.text(7.48, 4.72, "Awan ditapis, lalu diambil nilai tengah (median)", fontsize=7.4,
            color=REDUP, ha="center", va="center")

    for idx, (st, wr) in enumerate(zip(status_sorotan, warna_status)):
        yy = 3.92 - idx * 0.62
        tercoret = "Awan" in st
        _kotak(
            ax,
            5.38,
            yy,
            4.20,
            0.46,
            fc=PUTIH,
            ec=GARIS if tercoret else HIJAU_SEDANG,
            lw=1.0,
            ls="--" if tercoret else "-",
            r=0.08,
            zorder=3,
        )
        ax.add_patch(Rectangle((5.52, yy + 0.11), 0.26, 0.24, facecolor=wr, edgecolor=SLATE, lw=0.7, zorder=4))
        ax.text(5.90, yy + 0.23, f"Citra {idx + 1} · {st}", fontsize=8.0,
                color=REDUP if tercoret else TINTA,
                fontweight="normal" if tercoret else "medium",
                va="center", zorder=5)
        ket = "dibuang" if tercoret else "dipakai"
        ax.text(
            9.44,
            yy + 0.23,
            ket,
            fontsize=7.3,
            color=TERAKOTA if tercoret else HIJAU,
            fontweight="bold",
            ha="right",
            va="center",
            bbox=dict(
                facecolor=TERAKOTA_MUDA if tercoret else HIJAU_MUDA,
                edgecolor="none",
                boxstyle="round,pad=0.18",
            ),
            zorder=5,
        )

    ax.text(
        7.48,
        0.84,
        "Nilai tengah tahan terhadap\nsisa awan atau bayangan ekstrem",
        fontsize=7.9,
        color=HIJAU,
        fontweight="medium",
        ha="center",
        va="center",
        linespacing=1.32,
    )

    # Kanan: 1 komposit median bersih
    _kotak(ax, 10.25, 0.50, 3.60, 4.95, fc=BG_KARTU, ec=HIJAU, lw=1.6, r=0.16)
    ax.text(12.05, 5.15, "Komposit median", fontsize=9.6, fontweight="bold",
            color=HIJAU, ha="center", va="center")
    ax.text(12.05, 4.66, "Satu citra bersih\nmewakili seluruh periode", fontsize=8.0,
            color=REDUP, ha="center", va="center", linespacing=1.3)

    gambar_grid(11.01, 1.92, 0.52, set(), sorot=True)

    # Legenda kecil di bawah komposit
    leg_y = 1.24
    for lx, wr, teks in (
        (10.42, HUTAN, "Vegetasi"),
        (11.62, TERBUKA, "Terbuka"),
        (12.78, AWAN, "Awan"),
    ):
        ax.add_patch(Rectangle((lx, leg_y), 0.20, 0.20, facecolor=wr, edgecolor=SLATE, lw=0.6, zorder=4))
        ax.text(lx + 0.26, leg_y + 0.10, teks, fontsize=7.5, color=TINTA, va="center")

    ax.text(
        12.05,
        0.82,
        "Diulang otomatis untuk setiap piksel",
        fontsize=7.6,
        color=REDUP,
        style="italic",
        ha="center",
        va="center",
    )

    _panah(ax, (4.74, 2.95), (5.11, 2.95), color=HIJAU, lw=1.8)
    _panah(ax, (9.84, 2.95), (10.21, 2.95), color=HIJAU, lw=1.8)

    _simpan(fig, "02-komposit-median")


# ========================================================================
# DIAGRAM 3: Jendela pre & post vs perbandingan kejadian tunggal (banjir)
# ========================================================================
def buat_03_jendela_waktu() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.3)
    ax.axis("off")

    ax.text(0.15, 6.98, "Dua cara membandingkan waktu di earthchange",
            fontsize=12.5, fontweight="bold", color=TINTA, va="center")
    ax.text(0.15, 6.52, "Pilihan jendela waktu bergantung pada seberapa cepat perubahan terjadi di lapangan",
            fontsize=9.2, color=REDUP, va="center")

    # ---- PANEL A: Jendela pre & post (deforestasi, tambang, tutupan lahan)
    _kotak(ax, 0.2, 3.60, 13.6, 2.55, fc=HIJAU_MUDA, ec=HIJAU, lw=1.5, r=0.18)
    ax.text(0.50, 5.82, "A. Perbandingan dua jendela periode (pre vs post)",
            fontsize=10.3, fontweight="bold", color=HIJAU, va="center")
    ax.text(13.50, 5.82, "Deforestasi · Tambang · Tutupan lahan",
            fontsize=8.3, color=HIJAU, fontweight="medium", ha="right", va="center",
            bbox=dict(facecolor=PUTIH, edgecolor=HIJAU_SEDANG, boxstyle="round,pad=0.25", lw=0.9))

    # Garis waktu A
    _panah(ax, (0.55, 4.72), (9.55, 4.72), color=SLATE, lw=1.4)
    ax.text(9.65, 4.72, "waktu", fontsize=8.0, color=REDUP, va="center", style="italic")

    # Jendela pre
    _kotak(ax, 0.90, 4.35, 3.20, 0.74, fc=PUTIH, ec=HIJAU, lw=1.4, r=0.10, zorder=3)
    ax.text(2.50, 5.28, "Jendela pre (beberapa bulan–tahun)", fontsize=8.3, fontweight="bold",
            color=HIJAU, ha="center", va="center")
    for cx in (1.28, 1.88, 2.48, 3.08, 3.68):
        ax.add_patch(Circle((cx, 4.72), 0.11, facecolor=HIJAU_SEDANG, edgecolor=HIJAU, lw=0.9, zorder=4))
    ax.text(2.50, 4.02, "Banyak citra → komposit median pre", fontsize=7.9, color=TINTA, ha="center", va="center")

    # Jendela post
    _kotak(ax, 5.55, 4.35, 3.20, 0.74, fc=PUTIH, ec=TEAL, lw=1.4, r=0.10, zorder=3)
    ax.text(7.15, 5.28, "Jendela post (periode pembanding)", fontsize=8.3, fontweight="bold",
            color=TEAL, ha="center", va="center")
    for cx in (5.93, 6.53, 7.13, 7.73, 8.33):
        ax.add_patch(Circle((cx, 4.72), 0.11, facecolor="#56aeb7", edgecolor=TEAL, lw=0.9, zorder=4))
    ax.text(7.15, 4.02, "Banyak citra → komposit median post", fontsize=7.9, color=TINTA, ha="center", va="center")

    # Panah ke hasil A
    _panah(ax, (10.35, 4.72), (10.95, 4.72), color=HIJAU, lw=1.8)
    _kotak(ax, 11.02, 3.92, 2.52, 1.48, fc=PUTIH, ec=HIJAU, lw=1.5, r=0.12, zorder=3)
    ax.text(12.28, 5.02, "Peta perubahan", fontsize=9.2, fontweight="bold", color=HIJAU, ha="center", va="center", zorder=4)
    ax.text(12.28, 4.44, "post − pre\nMeratakan awan &\nvariasi musiman",
            fontsize=8.0, color=TINTA, ha="center", va="center", linespacing=1.32, zorder=4)

    # ---- PANEL B: Perbandingan berbasis kejadian (banjir)
    _kotak(ax, 0.2, 0.35, 13.6, 2.90, fc=TEAL_MUDA, ec=TEAL, lw=1.5, r=0.18)
    ax.text(0.50, 2.95, "B. Perbandingan berbasis kejadian (citra tunggal / jendela sempit)",
            fontsize=10.3, fontweight="bold", color=TEAL, va="center")
    ax.text(13.50, 2.95, "Banjir · Kejadian cepat",
            fontsize=8.3, color=TEAL, fontweight="medium", ha="right", va="center",
            bbox=dict(facecolor=PUTIH, edgecolor=TEAL, boxstyle="round,pad=0.25", lw=0.9))

    # Garis waktu B
    _panah(ax, (0.55, 1.60), (9.55, 1.60), color=SLATE, lw=1.4)
    ax.text(9.65, 1.60, "waktu", fontsize=8.0, color=REDUP, va="center", style="italic")

    # Sebelum kejadian (acuan normal)
    _kotak(ax, 1.55, 1.24, 2.05, 0.72, fc=PUTIH, ec=SLATE, lw=1.3, r=0.10, zorder=3)
    ax.text(2.58, 2.22, "Sebelum kejadian", fontsize=8.3, fontweight="bold", color=SLATE, ha="center", va="center")
    for cx in (2.02, 2.58, 3.14):
        ax.add_patch(Circle((cx, 1.60), 0.11, facecolor=SLATE, edgecolor=PUTIH, lw=0.8, zorder=4))
    ax.text(2.58, 0.84, "Kondisi air normal\n(jendela singkat sebelum hujan)",
            fontsize=7.7, color=TINTA, ha="center", va="center", linespacing=1.25)

    # Garis vertikal kejadian banjir (diberi jarak lega dari judul panel)
    ax.plot([5.15, 5.15], [1.02, 2.22], color=TERAKOTA, lw=1.8, ls=":", zorder=4)
    ax.text(5.15, 2.34, "Kejadian banjir", fontsize=8.1, fontweight="bold",
            color=TERAKOTA, ha="center", va="bottom")

    # Citra tunggal saat/sesudah kejadian
    _kotak(ax, 6.45, 1.24, 1.50, 0.72, fc=TERAKOTA_MUDA, ec=TERAKOTA, lw=1.5, r=0.10, zorder=3)
    ax.add_patch(Circle((7.20, 1.60), 0.14, facecolor=TERAKOTA, edgecolor=PUTIH, lw=1.0, zorder=5))
    ax.text(7.20, 2.22, "Saat / tepat sesudah", fontsize=8.3, fontweight="bold", color=TERAKOTA, ha="center", va="center")
    ax.text(7.20, 0.84, "1 citra (sering radar\nSentinel-1 tembus awan)",
            fontsize=7.7, color=TINTA, ha="center", va="center", linespacing=1.25)

    # Panah ke hasil B
    _panah(ax, (10.35, 1.60), (10.95, 1.60), color=TEAL, lw=1.8)
    _kotak(ax, 11.02, 0.78, 2.52, 1.62, fc=PUTIH, ec=TEAL, lw=1.5, r=0.12, zorder=3)
    ax.text(12.28, 2.02, "Peta genangan", fontsize=9.2, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
    ax.text(12.28, 1.36, "Air cepat surut;\njendela panjang justru\nmenghapus jejak banjir",
            fontsize=7.9, color=TINTA, ha="center", va="center", linespacing=1.30, zorder=4)

    _simpan(fig, "03-jendela-waktu")


# ========================================================================
# DIAGRAM 4: Peta buku — lima bagian & alur kasus Konawe Utara
# ========================================================================
def buat_04_peta_buku() -> None:
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    ax.text(0.15, 6.86, "Peta buku: lima bagian dan kasus berlanjut",
            fontsize=12.5, fontweight="bold", color=TINTA, va="center")
    ax.text(0.15, 6.40, "Satu lokasi (Konawe Utara, Sulawesi Tenggara) dipakai berulang agar pola kerjanya melekat sebelum Anda memilih wilayah sendiri",
            fontsize=8.6, color=REDUP, va="center")

    bagian = [
        ("I", "Mulai dari Nol", "Bab 1–7",
         "Instalasi, run pertama\n(MPC tanpa akun),\nbaca hasil & QGIS,\nEarth Engine, pola API",
         HIJAU, HIJAU_MUDA),
        ("II", "Praktikum Tema", "Bab 8–13",
         "Vegetasi, tambang &\nbukaan baru, api,\nair & pesisir, kota,\niklim & panas",
         TEAL, TEAL_MUDA),
        ("III", "Studi Kasus", "Bab 14–17",
         "Karhutla provinsi,\nasap Palangka Raya,\npopulasi Jawa,\npulau kecil",
         SLATE, SLATE_MUDA),
        ("IV", "Kejujuran Data", "Bab 18–20",
         "Keterbatasan citra,\nlapisan gambut,\nreproduksibilitas\nhasil & laporan",
         TERAKOTA, TERAKOTA_MUDA),
        ("V", "Giliran Anda", "Bab 21",
         "Proyek mini lengkap\ndi kabupaten pilihan\nAnda sendiri\ndari awal ke akhir",
         NILA, NILA_MUDA),
    ]

    lebar = 2.60
    jarak = 0.37
    x0 = 0.25
    pusat_x = []

    for i, (rom, judul, bab, isi, warna, bg) in enumerate(bagian):
        x = x0 + i * (lebar + jarak)
        pusat_x.append(x + lebar / 2)
        _kotak(ax, x, 2.82, lebar, 3.10, fc=bg, ec=warna, lw=1.5, r=0.16)
        _kotak(ax, x, 5.18, lebar, 0.74, fc=warna, ec=warna, lw=1.0, r=0.14, zorder=3)
        ax.text(x + 0.14, 5.66, f"BAGIAN {rom}", color="#dff5eb", fontsize=7.5, fontweight="bold",
                va="center", zorder=4)
        ax.text(x + lebar - 0.14, 5.66, bab, color="#dff5eb", fontsize=7.3,
                ha="right", va="center", zorder=4)
        ax.text(x + 0.14, 5.36, judul, color=PUTIH, fontsize=9.2, fontweight="bold",
                va="center", zorder=4)
        ax.text(x + 0.16, 4.02, isi, color=TINTA, fontsize=8.0,
                va="center", linespacing=1.42, zorder=4)
        if i < len(bagian) - 1:
            _panah(ax, (x + lebar + 0.05, 4.38), (x + lebar + jarak - 0.05, 4.38), color=REDUP, lw=1.4)

    # Pita bawah: Kasus berlanjut Konawe Utara, Sulawesi Tenggara
    _kotak(ax, 0.25, 0.35, 14.50, 1.92, fc=AMBER_MUDA, ec=AMBER, lw=1.5, r=0.16)
    ax.text(
        0.52,
        1.98,
        "KASUS BERLANJUT · KONAWE UTARA, SULAWESI TENGGARA",
        fontsize=8.5,
        fontweight="bold",
        color=TERAKOTA,
        va="center",
    )

    simpul = [
        (pusat_x[0] + 0.24, pusat_x[0], 2.82, "Bab 3–6",
         "deforestation (MPC → EE),\nbaca hasil & ubah parameter", HIJAU),
        (pusat_x[1] + 0.45, pusat_x[1], 2.82, "Bab 9",
         "mining & new-openings\ndi lokasi Konawe Utara", TEAL),
        (pusat_x[4] - 0.24, pusat_x[4], 2.82, "Bab 21",
         "Ulangi alur penuh di\nkabupaten pilihan Anda", NILA),
    ]

    ax.plot([simpul[0][0], simpul[2][0]], [1.10, 1.10], color=AMBER, lw=2.0, ls="--", zorder=2)

    for cx, panah_x, cw, lbl, ket, warna in simpul:
        _panah(ax, (panah_x, 2.28), (panah_x, 2.76), color=warna, lw=1.5)
        _kotak(ax, cx - cw / 2, 0.54, cw, 1.12, fc=PUTIH, ec=warna, lw=1.3, r=0.12, zorder=4)
        ax.text(cx, 1.40, lbl, fontsize=8.3, fontweight="bold", color=warna, ha="center", va="center", zorder=5)
        ax.text(cx, 0.92, ket, fontsize=7.0, color=TINTA, ha="center", va="center", linespacing=1.32, zorder=5)

    ax.text(
        (simpul[1][0] + simpul[2][0]) / 2,
        1.10,
        "Diperluas ke studi kasus Indonesia (III)\ndan uji kejujuran data (IV)",
        fontsize=7.6,
        color=REDUP,
        style="italic",
        ha="center",
        va="center",
        linespacing=1.35,
        bbox=dict(facecolor=AMBER_MUDA, edgecolor="none", pad=3.5),
        zorder=5,
    )

    _simpan(fig, "04-peta-buku")


def main() -> None:
    buat_01_alur_analisis()
    buat_02_komposit_median()
    buat_03_jendela_waktu()
    buat_04_peta_buku()


if __name__ == "__main__":
    main()
