"""Tangkap jendela QGIS untuk bab 12, 13, dan 14: python tangkap_12_14_qgis.py bab13

QGIS sungguhan dijalankan tanpa layar (platform "offscreen") dengan profil dan
folder rumah kosong. Lapisannya disalin dari buku/hasil/ ke folder netral.
Pola yang sama dengan tangkap_10_15_qgis.py.
"""

import os
import shutil
import subprocess
import sys

SINI = os.path.dirname(os.path.abspath(__file__))
HASIL = os.path.join(SINI, "..", "..", "hasil")
RUMAH = os.environ.get("EC_RUMAH_QGIS", "/tmp/ecbook/tema-b/rumah")
KERJA = os.path.join(RUMAH, "belajar-earthchange")
QGIS = "/Applications/QGIS.app/Contents/MacOS/QGIS"
FOLDER = {"bab12": ["banjir-demak"], "bab13": ["populasi-jawa"],
          "bab14": ["panas-jakarta"]}

mode = sys.argv[1]
for f in FOLDER[mode]:
    shutil.copytree(os.path.join(HASIL, f), os.path.join(KERJA, f), dirs_exist_ok=True)
os.makedirs(os.path.join(SINI, "mentah"), exist_ok=True)
log = os.path.join(RUMAH, mode + ".log")
env = {"HOME": RUMAH, "USER": "nama", "LOGNAME": "nama", "LANG": "en_US.UTF-8",
       "PATH": "/usr/bin:/bin", "QT_QPA_PLATFORM": "offscreen", "QT_SCALE_FACTOR": "2",
       "EC_KERJA": KERJA, "EC_MENTAH": os.path.join(SINI, "mentah"),
       "EC_MODE": mode, "EC_LOG": log}
try:
    subprocess.run([QGIS, "--nologo", "--noversioncheck", "--noplugins", "--lang", "en",
                    "--profiles-path", os.path.join(RUMAH, "profil"),
                    "--code", os.path.join(SINI, "qgis_bab12_14.py")],
                   env=env, cwd=KERJA, timeout=420, stdout=open(log + ".out", "w"),
                   stderr=subprocess.STDOUT)
except subprocess.TimeoutExpired:
    print("QGIS melewati batas waktu")
print(open(log).read() if os.path.exists(log) else "tidak ada log")
