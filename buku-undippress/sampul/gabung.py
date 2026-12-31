"""Gabungkan sampul dengan PDF cetak: sampul depan + isi buku + sampul belakang.

Isi diambil apa adanya dari PDF cetak, jadi tata letak dan nomor halamannya sama persis
(merender ulang dengan sampul di dalamnya menggeser satu baris tabel dan menambah satu
halaman depan). Tautan, daftar isi PDF (bookmark), dan label halaman ikut dibawa.

    quarto render buku-undippress --to pdf           # PDF cetak, tanpa sampul
    python buku-undippress/sampul/buat_sampul.py     # sampul
    python buku-undippress/sampul/gabung.py          # -> _ebook/Deteksi-Perubahan-dengan-Citra-Satelit.pdf

Perlu pypdf.
"""

import os

from pypdf import PdfReader, PdfWriter
from pypdf.constants import PageLabelStyle

SINI = os.path.dirname(os.path.abspath(__file__))
UNDIP = os.path.dirname(SINI)
NAMA = "Deteksi-Perubahan-dengan-Citra-Satelit.pdf"
CETAK = os.path.join(UNDIP, "_book", NAMA)
HASIL = os.path.join(UNDIP, "_ebook", NAMA)


def main():
    buku = PdfReader(CETAK)
    depan = PdfReader(os.path.join(SINI, "sampul-depan.pdf"))
    belakang = PdfReader(os.path.join(SINI, "sampul-belakang.pdf"))
    kotak = buku.pages[0].mediabox
    for sampul in (depan, belakang):
        s = sampul.pages[0].mediabox
        if abs(s.width - kotak.width) > 1 or abs(s.height - kotak.height) > 1:
            raise SystemExit("Ukuran sampul berbeda dengan ukuran halaman buku.")

    # halaman depan bernomor romawi sampai halaman sebelum "1" yang pertama
    label = [buku.page_labels[i] for i in range(len(buku.pages))]
    romawi = next(i for i, teks in enumerate(label) if teks == "1")
    if label[romawi - 1].isdigit() or label[-1] != str(len(label) - romawi):
        raise SystemExit("Label halaman PDF cetak tidak seperti yang diharapkan (i, ii, ... lalu 1, 2, ...).")

    hasil = PdfWriter()
    hasil.append(depan, import_outline=False)
    hasil.append(buku)                      # tautan, tujuan bernama, dan bookmark ikut disalin
    hasil.append(belakang, import_outline=False)
    n = len(label)
    hasil.set_page_label(0, 0, prefix="Sampul depan")
    hasil.set_page_label(1, romawi, style=PageLabelStyle.LOWERCASE_ROMAN)
    hasil.set_page_label(romawi + 1, n, style=PageLabelStyle.DECIMAL)
    hasil.set_page_label(n + 1, n + 1, prefix="Sampul belakang")
    hasil.add_metadata({k: v for k, v in (buku.metadata or {}).items() if isinstance(v, str)})

    os.makedirs(os.path.dirname(HASIL), exist_ok=True)
    with open(HASIL, "wb") as f:
        hasil.write(f)
    print(f"{HASIL}: {len(hasil.pages)} halaman "
          f"(sampul depan + {romawi} romawi + {n - romawi} arab + sampul belakang)")


if __name__ == "__main__":
    main()
