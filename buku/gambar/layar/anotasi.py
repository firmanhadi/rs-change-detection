"""Pembantu anotasi tangkapan layar berbasis Pillow untuk buku earthchange.

Hanya menganotasi berkas tangkapan layar sungguhan (tidak menggambar UI tiruan).
Gaya penanda seragam: lingkaran bernomor berwarna merah vermilion (#c93b2b) dengan
cincin putih tipis, kotak sorotan sudut membulat, panah dengan pinggiran putih,
bingkai halus, kontrol ukuran keluaran, dan optimasi PNG agar ringan (< 400 KB).

Contoh pemakaian sebagai modul Python::

    from anotasi import anotasi

    anotasi(
        sumber="mentah/02-03-launcher.png",
        tujuan="02-03-jupyterlab-launcher.png",
        potong=(0, 0, 1800, 1100),
        kotak=[(420, 260, 680, 440, 1)],      # (x1, y1, x2, y2, nomor_opsional)
        nomor=[(2, 160, 95)],                  # (nomor, x, y)
        panah=[(860, 350, 695, 350)],          # (x_awal, y_awal, x_ujung, y_ujung)
        lebar_maks=1600,
    )

Atau dengan gaya berantai (fluent)::

    from anotasi import Anotator

    (
        Anotator("mentah/02-03-launcher.png")
        .potong(0, 0, 1800, 1100)
        .kotak(420, 260, 680, 440, nomor=1)
        .panah(860, 350, 695, 350)
        .simpan("02-03-jupyterlab-launcher.png", lebar_maks=1600)
    )

Contoh pemakaian dari terminal (CLI)::

    python anotasi.py mentah/02-03-launcher.png 02-03-jupyterlab-launcher.png \\
        --potong 0,0,1800,1100 \\
        --kotak 420,260,680,440:1 \\
        --nomor 2:160,95 \\
        --panah 860,350,695,350 \\
        --lebar-maks 1600
"""

from __future__ import annotations

import argparse
import glob
import io
import math
import os
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFont

# Palet anotasi selaras buku; default "merah" kontras tinggi di layar & cetak abu-abu
WARNA: dict[str, tuple[int, int, int]] = {
    "merah": (201, 59, 43),    # #c93b2b — warna penanda utama buku
    "hijau": (26, 94, 71),     # #1a5e47 — warna primer buku
    "biru": (14, 107, 116),    # #0e6b74 — aksen teal
    "oranye": (196, 98, 20),   # #c46214 — aksen hangat
}

WARNA_BINGKAI = (205, 214, 209)  # #cdd6d1
WARNA_PUTIH = (255, 255, 255)


def _parse_warna(warna: str | tuple[int, int, int]) -> tuple[int, int, int]:
    if isinstance(warna, tuple):
        return warna[:3]
    kunci = warna.strip().lower()
    if kunci in WARNA:
        return WARNA[kunci]
    if kunci.startswith("#") and len(kunci) == 7:
        return (int(kunci[1:3], 16), int(kunci[3:5], 16), int(kunci[5:7], 16))
    raise ValueError(f"Warna tidak dikenal: {warna!r}. Pakai {list(WARNA)} atau #RRGGBB.")


def _muat_font(ukuran: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    kandidat = [
        *sorted(
            glob.glob(
                "/usr/local/texlive/*/texmf-dist/fonts/opentype/ibm/plex/IBMPlexSans-Bold.otf"
            ),
            reverse=True,
        ),
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for jalur in kandidat:
        if os.path.exists(jalur):
            try:
                return ImageFont.truetype(jalur, ukuran)
            except OSError:
                continue
    return ImageFont.load_default()


def _skala_otomatis(lebar: int) -> float:
    """Faktor skala visual relatif terhadap lebar acuan 1200 px."""
    return max(0.75, min(2.4, lebar / 1200.0))


class Anotator:
    """Pembungkus berantai untuk memotong, menganotasi, dan menyimpan tangkapan layar."""

    def __init__(self, sumber: str | os.PathLike[str], skala: float | None = None):
        jalur = Path(sumber)
        if not jalur.is_file():
            raise FileNotFoundError(f"Berkas tangkapan layar tidak ditemukan: {jalur}")
        self._img: Image.Image = Image.open(jalur).convert("RGBA")
        self._skala_tetap = skala

    @property
    def ukuran(self) -> tuple[int, int]:
        return self._img.size

    @property
    def skala(self) -> float:
        return self._skala_tetap if self._skala_tetap is not None else _skala_otomatis(self._img.width)

    def potong(self, x1: int, y1: int, x2: int, y2: int) -> "Anotator":
        """Potong gambar ke kotak piksel (x1, y1, x2, y2)."""
        w, h = self._img.size
        box = (
            max(0, min(w, int(round(x1)))),
            max(0, min(h, int(round(y1)))),
            max(0, min(w, int(round(x2)))),
            max(0, min(h, int(round(y2)))),
        )
        if box[2] <= box[0] or box[3] <= box[1]:
            raise ValueError(f"Koordinat potong tidak valid: {box} untuk ukuran {(w, h)}")
        self._img = self._img.crop(box)
        return self

    def potong_rasio(self, fx1: float, fy1: float, fx2: float, fy2: float) -> "Anotator":
        """Potong gambar memakai rasio 0.0–1.0 terhadap lebar dan tinggi saat ini."""
        w, h = self._img.size
        return self.potong(int(w * fx1), int(h * fy1), int(w * fx2), int(h * fy2))

    def kotak(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        *,
        warna: str | tuple[int, int, int] = "merah",
        nomor: int | str | None = None,
        tebal: int | None = None,
        isi_transparan: bool = True,
        posisi_nomor: str = "kiri-atas",
    ) -> "Anotator":
        """Gambar kotak sorotan membulat, opsional dengan lencana nomor di sudutnya."""
        rgb = _parse_warna(warna)
        s = self.skala
        lebar_garis = tebal if tebal is not None else max(2, int(round(3.2 * s)))
        radius = max(4, int(round(7 * s)))

        overlay = Image.new("RGBA", self._img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        if isi_transparan:
            d.rounded_rectangle(
                [x1, y1, x2, y2],
                radius=radius,
                fill=(*rgb, 26),
            )
        # Halo putih tipis agar garis terbaca di atas latar gelap maupun terang
        d.rounded_rectangle(
            [x1 - 1, y1 - 1, x2 + 1, y2 + 1],
            radius=radius + 1,
            outline=(*WARNA_PUTIH, 210),
            width=lebar_garis + 2,
        )
        d.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=radius,
            outline=(*rgb, 255),
            width=lebar_garis,
        )
        self._img = Image.alpha_composite(self._img, overlay)

        if nomor is not None:
            if posisi_nomor == "kanan-atas":
                nx, ny = x2, y1
            elif posisi_nomor == "kiri-bawah":
                nx, ny = x1, y2
            elif posisi_nomor == "kanan-bawah":
                nx, ny = x2, y2
            else:
                nx, ny = x1, y1
            self.nomor(nomor, nx, ny, warna=warna)
        return self

    def nomor(
        self,
        n: int | str,
        x: int,
        y: int,
        *,
        warna: str | tuple[int, int, int] = "merah",
        radius: int | None = None,
    ) -> "Anotator":
        """Letakkan penanda lingkaran bernomor berpusat di (x, y)."""
        rgb = _parse_warna(warna)
        s = self.skala
        r = radius if radius is not None else max(13, int(round(17 * s)))
        halo = max(2, int(round(2.8 * s)))

        # Pastikan lingkaran tidak terpotong di tepi kanvas
        cx = max(r + halo, min(self._img.width - r - halo, int(round(x))))
        cy = max(r + halo, min(self._img.height - r - halo, int(round(y))))

        overlay = Image.new("RGBA", self._img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        # Bayangan lembut + cincin putih + lingkaran isi
        d.ellipse(
            [cx - r - halo, cy - r - halo + 2, cx + r + halo, cy + r + halo + 2],
            fill=(0, 0, 0, 48),
        )
        d.ellipse(
            [cx - r - halo, cy - r - halo, cx + r + halo, cy + r + halo],
            fill=(*WARNA_PUTIH, 255),
        )
        d.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            fill=(*rgb, 255),
        )

        teks = str(n)
        ukuran_font = int(round(r * (1.28 if len(teks) == 1 else 1.0)))
        font = _muat_font(max(11, ukuran_font))
        bbox = d.textbbox((0, 0), teks, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = cx - tw / 2 - bbox[0]
        ty = cy - th / 2 - bbox[1]
        d.text((tx, ty), teks, font=font, fill=(*WARNA_PUTIH, 255))

        self._img = Image.alpha_composite(self._img, overlay)
        return self

    def panah(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        *,
        warna: str | tuple[int, int, int] = "merah",
        tebal: int | None = None,
    ) -> "Anotator":
        """Gambar panah penunjuk dari (x1, y1) menuju ujung (x2, y2)."""
        rgb = _parse_warna(warna)
        s = self.skala
        lebar = tebal if tebal is not None else max(3, int(round(3.6 * s)))
        panjang_kepala = max(12, int(round(16 * s)))
        lebar_kepala = max(8, int(round(11 * s)))

        dx, dy = x2 - x1, y2 - y1
        jarak = math.hypot(dx, dy)
        if jarak < 1:
            return self
        ux, uy = dx / jarak, dy / jarak
        px, py = -uy, ux

        # Titik pangkal kepala panah
        bx = x2 - ux * panjang_kepala
        by = y2 - uy * panjang_kepala
        kepala = [
            (x2, y2),
            (bx + px * lebar_kepala * 0.55, by + py * lebar_kepala * 0.55),
            (bx - px * lebar_kepala * 0.55, by - py * lebar_kepala * 0.55),
        ]
        # Halo kepala sedikit lebih besar
        halo_off = max(2, int(round(2.5 * s)))
        kepala_halo = [
            (x2 + ux * halo_off, y2 + uy * halo_off),
            (bx - ux * halo_off * 0.6 + px * (lebar_kepala * 0.55 + halo_off),
             by - uy * halo_off * 0.6 + py * (lebar_kepala * 0.55 + halo_off)),
            (bx - ux * halo_off * 0.6 - px * (lebar_kepala * 0.55 + halo_off),
             by - uy * halo_off * 0.6 - py * (lebar_kepala * 0.55 + halo_off)),
        ]

        overlay = Image.new("RGBA", self._img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        # Halo putih
        d.line([(x1, y1), (bx, by)], fill=(*WARNA_PUTIH, 235), width=lebar + halo_off * 2)
        d.polygon(kepala_halo, fill=(*WARNA_PUTIH, 235))
        # Batang & kepala panah utama
        d.line([(x1, y1), (bx + ux * 2, by + uy * 2)], fill=(*rgb, 255), width=lebar)
        d.polygon(kepala, fill=(*rgb, 255))

        self._img = Image.alpha_composite(self._img, overlay)
        return self

    def simpan(
        self,
        tujuan: str | os.PathLike[str],
        *,
        lebar_maks: int = 1600,
        bingkai: bool = True,
        padding: int = 0,
        kompresi: bool = True,
        target_kb: int = 380,
    ) -> Path:
        """Ubah ukuran (tanpa memperbesar), beri bingkai opsional, dan simpan PNG teroptimasi."""
        out = self._img.convert("RGB")

        if lebar_maks and out.width > lebar_maks:
            rasio = lebar_maks / out.width
            tinggi_baru = max(1, int(round(out.height * rasio)))
            out = out.resize((lebar_maks, tinggi_baru), Image.Resampling.LANCZOS)

        if padding > 0:
            kanvas = Image.new("RGB", (out.width + 2 * padding, out.height + 2 * padding), WARNA_PUTIH)
            kanvas.paste(out, (padding, padding))
            out = kanvas

        if bingkai:
            tebal_b = 1 if out.width <= 1200 else 2
            kanvas = Image.new("RGB", (out.width + 2 * tebal_b, out.height + 2 * tebal_b), WARNA_BINGKAI)
            kanvas.paste(out, (tebal_b, tebal_b))
            out = kanvas

        jalur_tujuan = Path(tujuan)
        jalur_tujuan.parent.mkdir(parents=True, exist_ok=True)

        buf = io.BytesIO()
        out.save(buf, format="PNG", optimize=True, compress_level=9)
        data = buf.getvalue()

        # Jika melampaui batas ukuran target, kuantisasi palet 256 warna adaptif
        # (sangat efektif & tetap tajam untuk antarmuka grafis/terminal)
        if kompresi and len(data) > target_kb * 1024:
            buf_q = io.BytesIO()
            q = out.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
            q.save(buf_q, format="PNG", optimize=True, compress_level=9)
            if len(buf_q.getvalue()) < len(data):
                data = buf_q.getvalue()

        jalur_tujuan.write_bytes(data)
        return jalur_tujuan


def anotasi(
    sumber: str | os.PathLike[str],
    tujuan: str | os.PathLike[str],
    *,
    potong: Sequence[int] | None = None,
    potong_rasio: Sequence[float] | None = None,
    kotak: Iterable[Sequence | dict] | None = None,
    nomor: Iterable[Sequence | dict] | None = None,
    panah: Iterable[Sequence | dict] | None = None,
    lebar_maks: int = 1600,
    bingkai: bool = True,
    padding: int = 0,
    kompresi: bool = True,
    target_kb: int = 380,
    skala: float | None = None,
) -> Path:
    """Satu fungsi ringkas untuk memotong, memberi anotasi, dan menyimpan tangkapan layar.

    Parameter:
      sumber       : jalur berkas gambar mentah (PNG/JPG).
      tujuan       : jalur berkas PNG keluaran.
      potong       : tuple (x1, y1, x2, y2) dalam piksel.
      potong_rasio : tuple (fx1, fy1, fx2, fy2) dalam pecahan 0.0–1.0.
      kotak        : daftar (x1, y1, x2, y2) atau (x1, y1, x2, y2, nomor) atau dict.
      nomor        : daftar (n, x, y) atau dict {"n", "x", "y", "warna"}.
      panah        : daftar (x1, y1, x2, y2) atau dict {"dari", "ke", "warna"}.
      lebar_maks   : lebar maksimum keluaran dalam piksel (tidak pernah memperbesar).
      bingkai      : tambahkan bingkai halus 1–2 px di tepi gambar.
      padding      : ruang putih tambahan di sekeliling gambar (piksel).
      kompresi     : optimasi PNG + kuantisasi adaptif bila ukuran > target_kb.
      target_kb    : target ukuran maksimum dalam KB (bawaan 380 KB).
      skala        : paksa faktor skala ukuran penanda (bawaan otomatis dari lebar).
    """
    a = Anotator(sumber, skala=skala)
    if potong is not None:
        a.potong(*potong)
    elif potong_rasio is not None:
        a.potong_rasio(*potong_rasio)

    for item in kotak or ():
        if isinstance(item, dict):
            x1, y1, x2, y2 = item["box"]
            a.kotak(
                x1, y1, x2, y2,
                warna=item.get("warna", "merah"),
                nomor=item.get("nomor"),
                tebal=item.get("tebal"),
                isi_transparan=item.get("isi_transparan", True),
                posisi_nomor=item.get("posisi_nomor", "kiri-atas"),
            )
        elif len(item) == 5:
            x1, y1, x2, y2, num = item
            a.kotak(x1, y1, x2, y2, nomor=num)
        else:
            x1, y1, x2, y2 = item
            a.kotak(x1, y1, x2, y2)

    for item in panah or ():
        if isinstance(item, dict):
            x1, y1 = item["dari"]
            x2, y2 = item["ke"]
            a.panah(x1, y1, x2, y2, warna=item.get("warna", "merah"), tebal=item.get("tebal"))
        else:
            x1, y1, x2, y2 = item
            a.panah(x1, y1, x2, y2)

    for item in nomor or ():
        if isinstance(item, dict):
            a.nomor(item["n"], item["x"], item["y"], warna=item.get("warna", "merah"), radius=item.get("radius"))
        else:
            n, x, y = item
            a.nomor(n, x, y)

    return a.simpan(
        tujuan,
        lebar_maks=lebar_maks,
        bingkai=bingkai,
        padding=padding,
        kompresi=kompresi,
        target_kb=target_kb,
    )


def _parse_nums(teks: str) -> list[int]:
    return [int(x.strip()) for x in teks.split(",")]


def _main() -> None:
    p = argparse.ArgumentParser(description="Anotasi tangkapan layar untuk buku earthchange.")
    p.add_argument("sumber", help="Berkas gambar mentah")
    p.add_argument("tujuan", help="Berkas PNG keluaran")
    p.add_argument("--potong", help="Potong piksel: x1,y1,x2,y2")
    p.add_argument("--kotak", action="append", default=[], help="Sorotan: x1,y1,x2,y2 atau x1,y1,x2,y2:nomor")
    p.add_argument("--nomor", action="append", default=[], help="Penanda bernomor: n:x,y")
    p.add_argument("--panah", action="append", default=[], help="Panah: x1,y1,x2,y2")
    p.add_argument("--lebar-maks", type=int, default=1600, help="Lebar maks px (bawaan 1600)")
    p.add_argument("--padding", type=int, default=0, help="Padding putih px (bawaan 0)")
    p.add_argument("--tanpa-bingkai", action="store_true", help="Jangan tambahkan bingkai luar")
    args = p.parse_args()

    potong = _parse_nums(args.potong) if args.potong else None

    kotak = []
    for k in args.kotak:
        if ":" in k:
            coords, num = k.split(":", 1)
            kotak.append((*_parse_nums(coords), num))
        else:
            kotak.append(tuple(_parse_nums(k)))

    nomor = []
    for nm in args.nomor:
        n, coords = nm.split(":", 1)
        x, y = _parse_nums(coords)
        nomor.append((n, x, y))

    panah = [tuple(_parse_nums(pa)) for pa in args.panah]

    hasil = anotasi(
        args.sumber,
        args.tujuan,
        potong=potong,
        kotak=kotak,
        nomor=nomor,
        panah=panah,
        lebar_maks=args.lebar_maks,
        bingkai=not args.tanpa_bingkai,
        padding=args.padding,
    )
    kb = hasil.stat().st_size / 1024
    print(f"Tersimpan: {hasil} ({kb:.1f} KB)")


if __name__ == "__main__":
    _main()
