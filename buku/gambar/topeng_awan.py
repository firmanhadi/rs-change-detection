"""Gambar sebelum/sesudah perbaikan topeng awan (bab Earth Engine).

    python topeng_awan.py

Dua run sungguhan dengan perintah yang sama: hasil/konawe-mpc-040 dibuat dengan
earthchange 0.4.0, hasil/konawe-mpc dengan kode 0.4.1.
"""
import glob
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import rasterio  # noqa: E402

SINI = os.path.dirname(os.path.abspath(__file__))
HASIL = os.path.join(SINI, "..", "hasil")

fig, sumbu = plt.subplots(1, 2, figsize=(7, 3.9), dpi=200, layout="constrained")
for ax, folder, judul in zip(sumbu, ["konawe-mpc-040", "konawe-mpc"],
                             ["Versi 0.4.0", "Versi 0.4.1"]):
    with rasterio.open(glob.glob(os.path.join(HASIL, folder, "*.tif"))[0]) as src:
        d, b = src.read(1), src.bounds
    ax.imshow(d, cmap="RdYlGn", vmin=-0.6, vmax=0.6, interpolation="nearest",
              extent=[b.left, b.right, b.bottom, b.top])
    ax.set_xlim(b.left, 122.235)
    ax.set_ylim(b.bottom, -3.348)
    ax.set_title(judul)
    ax.set_xticks([])
    ax.set_yticks([])
fig.savefig(os.path.join(SINI, "topeng-awan.png"))
