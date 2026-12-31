"""Sampul cetak UNDIP Press: belakang + punggung + depan dalam satu lembar.

Ukuran buku 15,5 x 23 cm (UNESCO), bleed 3 mm di keempat sisi. Susunannya mengikuti
"TEMPLATE COVER BUKU" UNDIP Press: sampul belakang memuat blok penerbit dan tempat
barcode ISBN, punggung memuat judul, sampul depan memuat judul, subjudul, dan penulis.

Gambar sampul sama dengan versi web: perubahan NDVI Landsat 1990-1992 -> 2023-2025 di
Kalimantan Tengah dari Bab 10 (buku/hasil/deforestasi-kalteng-landsat).

Jalankan dari mana saja (perlu rasterio, matplotlib, Pillow, dan lualatex):

    python buku-undippress/sampul/buat_sampul.py

Hasil di folder ini:
    sampul-penuh-cetak.pdf   lembar utuh untuk percetakan (dengan bleed, tanpa tanda potong)
    sampul-depan.pdf         sampul depan saja, 155 x 230 mm
    sampul-belakang.pdf      sampul belakang saja, 155 x 230 mm
    pratinjau.png            pratinjau dengan garis potong dan garis lipat (bila pymupdf ada)

Yang perlu diganti saat final: HALAMAN (lalu tebal punggung), ISBN, dan barcode.
"""

import glob
import os
import shutil
import subprocess
import tempfile

import numpy as np
import rasterio
from matplotlib import colormaps
from PIL import Image

SINI = os.path.dirname(os.path.abspath(__file__))
BUKU = os.path.join(os.path.dirname(os.path.dirname(SINI)), "buku")

# --- Yang berubah saat final -------------------------------------------------
HALAMAN = 555            # jumlah halaman PDF cetak (xxxiii + 522)
MM_PER_LEMBAR = 0.096    # sama dengan sampul "Quarto untuk Skripsi" (12 mm untuk 249 hlm);
                         # tanyakan ke percetakan, karena bergantung pada kertas isi
PUNGGUNG = round(HALAMAN / 2 * MM_PER_LEMBAR)   # mm
ISBN = "978-623-417-XXX-X"
BARCODE = None           # berkas gambar barcode dari UNDIP Press; None = kotak penanda

# --- Ukuran (mm) -------------------------------------------------------------
LEBAR, TINGGI, BLEED = 155, 230, 3
W = BLEED + LEBAR + PUNGGUNG + LEBAR + BLEED
H = TINGGI + 2 * BLEED
XB = BLEED                      # tepi kiri sampul belakang
XS = BLEED + LEBAR              # tepi kiri punggung
XF = XS + PUNGGUNG              # tepi kiri sampul depan
XR = XF + LEBAR                 # tepi kanan sampul depan
YB, YT = BLEED, BLEED + TINGGI  # tepi bawah dan atas
TEPI = 14                       # jarak teks dari tepi potong
PETA = 90                       # tinggi bidang hijau di sampul depan; peta di atasnya

TEX = r"""
\documentclass[tikz,border=0pt]{standalone}
\usepackage{fontspec}
\usepackage{enumitem}
\setmainfont{IBMPlexSans}[Extension=.otf, UprightFont=*-Regular, BoldFont=*-Bold,
  ItalicFont=*-Italic, BoldItalicFont=*-BoldItalic]
\newfontfamily\sedang{IBMPlexSans-Medium.otf}
\setmonofont{IBMPlexMono}[Extension=.otf, UprightFont=*-Regular, BoldFont=*-Bold]
\definecolor{hijau}{HTML}{1A5E47}
\definecolor{gelap}{HTML}{134736}
\definecolor{mint}{HTML}{D6EFE4}
\definecolor{aksen}{HTML}{7CCBB0}
\definecolor{abu}{HTML}{5A6B64}
\newcommand{\uk}[2]{\fontsize{#1}{#2}\selectfont}
\begin{document}
\begin{tikzpicture}[x=1mm, y=1mm, every node/.style={inner sep=0, outer sep=0}]
\useasboundingbox (0,0) rectangle (@W@,@H@);
\fill[hijau] (0,0) rectangle (@W@,@H@);

% ================= SAMPUL DEPAN =================
\node[anchor=south west] at (@XF@,@YPETA@)
  {\includegraphics[width=@LPETA@mm,height=@TPETA@mm]{citra.png}};
\fill[aksen] (@XF@,@YPETA1@) rectangle (@W@,@YPETA@);
\fill[gelap] (@XF@,0) rectangle (@W@,@YKAKI@);
\node[anchor=south east, fill=gelap, fill opacity=0.85, text opacity=1, inner sep=1.2mm,
  text=white] at (@XRT@,@YKET@)
  {\uk{5.6}{7}Perubahan NDVI Landsat 1990–1992 → 2023–2025 · Kalimantan Tengah};
\node[anchor=north west, text width=@LTEKS@mm, text=white, align=left,
  font=\uk{25}{29}\bfseries] at (@XFT@,@YJUDUL@)
  {Deteksi Perubahan\\dengan Citra Satelit};
\node[anchor=north west, text width=@LTEKS@mm, text=mint, align=left,
  font=\uk{11}{16}] at (@XFT@,@YSUB@)
  {Panduan praktis earthchange dengan Python\\untuk kasus-kasus Indonesia};
\node[anchor=west, text=white] at (@XFT@,@YNAMA@) {\uk{10.5}{12}\sedang Firman Hadi \,·\, L.M. Sabri \,·\, Y. Wahyuddin};
\node[anchor=east, text=mint] at (@XRT@,@YNAMA@) {\uk{9}{11}\sedang UNDIP Press};

% ================= PUNGGUNG =================
\fill[gelap] (@XS@,0) rectangle (@XF@,@H@);
\node[rotate=-90, anchor=west, text=white] at (@XSM@,@YPT@)
  {\uk{13}{15}\bfseries Deteksi Perubahan dengan Citra Satelit%
   \hspace{7mm}{\uk{9.5}{12}\mdseries\color{mint}Hadi \,·\, Sabri \,·\, Wahyuddin}};
\node[rotate=-90, anchor=east, text=mint] at (@XSM@,@YPB@) {\uk{9}{11}\sedang UNDIP Press};

% ================= SAMPUL BELAKANG =================
\fill[gelap] (0,@YPITA@) rectangle (@XS@,@H@);
\fill[aksen] (0,@YPITA1@) rectangle (@XS@,@YPITA@);
\node[anchor=north west, text width=@LTEKS@mm, text=white, align=left,
  font=\uk{14.5}{19.5}\bfseries] at (@XBT@,@YKEPALA@)
  {Data satelit sudah gratis bertahun-tahun.\\Kemampuan memakainya belum.};
\fill[aksen] (@XBT@,@YGARIS1@) rectangle (@XGARIS@,@YGARIS@);
% minipage: beberapa \color pada tingkat yang sama di dalam node membuat TikZ tersandung
\node[anchor=north west] at (@XBT@,@YISI@) {\begin{minipage}[t]{@LTEKS@mm}%
  \uk{9.6}{14.8}\raggedright\setlength{\parindent}{0pt}%
  \color{mint}Buku praktikum langkah demi langkah ini memandu Anda memakai earthchange, paket
  Python untuk mendeteksi perubahan permukaan bumi dari citra satelit gratis. Anda mulai dari
  nol: menyiapkan lingkungan Python dan JupyterLab, menjalankan analisis pertama tanpa akun
  terlebih dahulu, membuka peta PNG, GeoTIFF di QGIS, dan stats.json, lalu beralih ke Google
  Earth Engine.\par
  \vspace{4.5mm}
  {\uk{7.8}{10}\bfseries\color{aksen}\addfontfeatures{LetterSpace=6}DI DALAM BUKU INI}\par
  \vspace{0.5mm}
  \color{white}
  \begin{itemize}[leftmargin=4.2mm, labelsep=2mm, itemsep=1.6mm, topsep=1mm, parsep=0pt,
    label={\color{aksen}\textbullet}]
  \item Kasus berlanjut di Konawe Utara: dari deteksi deforestasi pertama hingga
        membandingkan backend, parameter, dan bukaan lahan baru.
  \item Praktikum per tema dan studi kasus Indonesia: hutan, tambang, karhutla, asap,
        banjir dan pesisir, pertumbuhan kota, serta pemanasan pulau kecil.
  \item Kejujuran data: batasan citra satelit, pilihan lapisan gambut yang bisa mengubah
        angka empat kali lipat, dan cara kerja yang dapat diulang.
  \item Proyek mini di Bagian V: menerapkan seluruh alur untuk kabupaten Anda.
  \end{itemize}
  \vspace{3.5mm}
  \color{mint}Angka, tabel, dan peta di buku ini berasal dari run sungguhan. Tidak perlu
  mahir memrogram: cukup ikuti tiap langkah, periksa hasilnya, dan biasakan selalu mengutip
  sumber datanya.\par
  \end{minipage}};
\node[anchor=south west, text=mint, align=left, font=\uk{7.8}{11.5}] at (@XBT@,@YLIS@)
  {Teks: CC BY-NC-SA 4.0 \,·\, Kode: MIT\\firmanhadi.github.io/rs-change-detection/buku};
\node[anchor=south east, draw=aksen, line width=0.3mm, rounded corners=1.2mm, inner sep=1.8mm,
  text=white] at (@XBR@,@YLIS@) {\uk{8}{10}\ttfamily pip install earthchange};
% kaki: blok penerbit dan barcode ISBN di atas bidang putih (seperti templat UNDIP Press)
\fill[gelap] (0,0) rectangle (@XS@,@YKAKIB@);
\fill[white, rounded corners=1.5mm] (@XBT@,@YP0@) rectangle (@XBR@,@YP1@);
\node[anchor=west] at (@XLOGO@,@YPM@) {\includegraphics[height=@TLOGO@mm]{blok-penerbit.png}};
@BARCODE@
\end{tikzpicture}
\end{document}
"""

KOTAK_BARCODE = r"""\draw[abu, line width=0.2mm, dash pattern=on 1mm off 0.8mm]
  (@XBC0@,@YBC0@) rectangle (@XBC1@,@YBC1@);
\node[text=abu, align=center, font=\uk{7.2}{10.5}\ttfamily] at (@XBCM@,@YPM@)
  {ISBN @ISBN@\\{[barcode dari UNDIP Press]}};"""

GAMBAR_BARCODE = r"""\node[anchor=east] at (@XBC1@,@YPM@) {\includegraphics[height=@TBC@mm]{barcode}};"""

POTONG = r"""
\documentclass{article}
\usepackage[paperwidth=@LEBAR@mm,paperheight=@TINGGI@mm,margin=0mm]{geometry}
\usepackage{graphicx}
\usepackage{eso-pic}
\pagestyle{empty}
\begin{document}
\AddToShipoutPictureBG*{\put(0,0){\includegraphics[trim=@TRIM@,clip,width=@LEBAR@mm,height=@TINGGI@mm]{sampul.pdf}}}
\null
\end{document}
"""


def isi(templat, nilai):
    for kunci, v in nilai.items():
        templat = templat.replace(f"@{kunci}@", str(v))
    return templat


def citra(tujuan, lebar_mm, tinggi_mm):
    """Peta perubahan NDVI, dipotong ke bentuk bidang gambar, piksel tetap tajam."""
    tif = sorted(glob.glob(os.path.join(BUKU, "hasil", "deforestasi-kalteng-landsat", "*.tif")))
    if not tif:
        raise FileNotFoundError("GeoTIFF tidak ditemukan di buku/hasil/deforestasi-kalteng-landsat/")
    with rasterio.open(tif[0]) as src:
        data = src.read(1).astype(float)
    baris = min(data.shape[0], int(data.shape[1] * tinggi_mm / lebar_mm))
    data = data[:baris, :]
    skala = np.clip((data + 0.4) / 0.8, 0, 1)            # vmin -0,4 dan vmax 0,4
    rgb = (colormaps["RdYlGn"](skala)[..., :3] * 255).astype("uint8")
    gambar = Image.fromarray(rgb)
    # perbesar dengan tetangga terdekat ke 300 dpi, supaya piksel Landsat tidak dikaburkan
    px = (round(lebar_mm / 25.4 * 300), round(tinggi_mm / 25.4 * 300))
    gambar.resize(px, Image.NEAREST).save(tujuan)


def blok_penerbit(tujuan):
    """Blok penerbit dari templat sampul, tanpa tepi putihnya."""
    gambar = Image.open(os.path.join(SINI, "blok-penerbit-templat.png")).convert("RGB")
    larik = np.asarray(gambar).copy()
    isi_ = larik.min(axis=2) < 245
    larik[~isi_] = 255          # latar templat hampir putih: jadikan putih betul
    gambar = Image.fromarray(larik)
    ys, xs = np.where(isi_)
    gambar.crop((xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7)).save(tujuan)


def lualatex(folder, nama):
    hasil = subprocess.run(
        ["lualatex", "-interaction=batchmode", "-halt-on-error", nama + ".tex"],
        cwd=folder, capture_output=True, text=True,
    )
    if hasil.returncode != 0:
        log = open(os.path.join(folder, nama + ".log"), errors="replace").read()
        raise RuntimeError("lualatex gagal:\n" + log[-3000:])


def main():
    kerja = tempfile.mkdtemp(prefix="sampul-")
    lpeta, tpeta = LEBAR + BLEED, TINGGI - PETA + BLEED
    citra(os.path.join(kerja, "citra.png"), lpeta, tpeta)
    blok_penerbit(os.path.join(kerja, "blok-penerbit.png"))

    # bidang putih di kaki sampul belakang
    yp0, yp1 = YB + 9, YB + 41
    xbr = XS - TEPI
    nilai = {
        "W": W, "H": H, "XS": XS, "XF": XF,
        "XFT": XF + TEPI, "XRT": XR - TEPI, "XBT": XB + TEPI, "XBR": xbr,
        "LTEKS": LEBAR - 2 * TEPI,
        "YPETA": YB + PETA, "YPETA1": YB + PETA - 1, "LPETA": lpeta, "TPETA": tpeta,
        "YKAKI": YB + 18, "YKET": YB + PETA + 2.5,
        "YJUDUL": YB + 77, "YSUB": YB + 50, "YNAMA": YB + 9,
        "XSM": XS + PUNGGUNG / 2, "YPT": YT - 16, "YPB": YB + 16,
        "YPITA": YT - 7, "YPITA1": YT - 8,
        "YKEPALA": YT - 24, "YGARIS": YT - 44, "YGARIS1": YT - 44.8, "XGARIS": XB + TEPI + 20,
        "YISI": YT - 52, "YLIS": YB + 60,
        "YKAKIB": YB + 50, "YP0": yp0, "YP1": yp1, "YPM": (yp0 + yp1) / 2,
        "XLOGO": XB + TEPI + 4, "TLOGO": 26,
        "XBC0": xbr - 4 - 42, "XBC1": xbr - 4, "XBCM": xbr - 4 - 21,
        "YBC0": yp0 + 3, "YBC1": yp1 - 3, "TBC": 24, "ISBN": ISBN,
    }
    if BARCODE:
        shutil.copy(BARCODE, os.path.join(kerja, "barcode" + os.path.splitext(BARCODE)[1]))
        nilai["BARCODE"] = isi(GAMBAR_BARCODE, nilai)
    else:
        nilai["BARCODE"] = isi(KOTAK_BARCODE, nilai)

    with open(os.path.join(kerja, "sampul.tex"), "w", encoding="utf8") as f:
        f.write(isi(TEX, nilai))
    lualatex(kerja, "sampul")
    shutil.copy(os.path.join(kerja, "sampul.pdf"), os.path.join(SINI, "sampul-penuh-cetak.pdf"))

    # sampul depan dan belakang saja (trim = kiri bawah kanan atas)
    for nama, trim in (
        ("depan", f"{XF}mm {BLEED}mm {BLEED}mm {BLEED}mm"),
        ("belakang", f"{BLEED}mm {BLEED}mm {W - XS}mm {BLEED}mm"),
    ):
        with open(os.path.join(kerja, nama + ".tex"), "w", encoding="utf8") as f:
            f.write(isi(POTONG, {"LEBAR": LEBAR, "TINGGI": TINGGI, "TRIM": trim}))
        lualatex(kerja, nama)
        shutil.copy(os.path.join(kerja, nama + ".pdf"), os.path.join(SINI, f"sampul-{nama}.pdf"))

    pratinjau()
    shutil.rmtree(kerja)
    print(f"Lembar sampul {W} x {H} mm: bleed {BLEED} mm, punggung {PUNGGUNG} mm ({HALAMAN} hlm)")


def pratinjau():
    """PNG dengan garis potong (merah) dan garis lipat (biru), hanya untuk memeriksa."""
    try:
        import pymupdf
    except ImportError:
        return
    doc = pymupdf.open(os.path.join(SINI, "sampul-penuh-cetak.pdf"))
    hal = doc[0]
    mm = 72 / 25.4
    tinggi = hal.rect.height
    hal.draw_rect(pymupdf.Rect(XB * mm, tinggi - YT * mm, XR * mm, tinggi - YB * mm),
                  color=(1, 0, 0), width=0.5)
    for x in (XS, XF):
        hal.draw_line((x * mm, 0), (x * mm, tinggi), color=(0, 0.4, 1), width=0.5)
    hal.get_pixmap(dpi=110).save(os.path.join(SINI, "pratinjau.png"))


if __name__ == "__main__":
    main()
