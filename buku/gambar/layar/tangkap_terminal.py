"""Rekam sesi terminal sungguhan untuk Bab 2 dan 3 (macOS, zsh).

Perintah dijalankan betulan lewat pseudo-terminal, dengan HOME netral
(/tmp/ecbook/rumah) sehingga tidak ada nama pengguna, folder rumah, atau
kunci yang ikut terekam. Hasilnya byte mentah: mentah/<adegan>.ansi
Pengubahan menjadi gambar dilakukan render_terminal.py, bukan di sini.

    python tangkap_terminal.py                # semua adegan, berurutan
    python tangkap_terminal.py buat pasang    # hanya adegan tertentu

Urutan adegan penting (yang belakang memakai hasil yang depan).
"""

import os
import re
import sys
import time

import pexpect

SINI = os.path.dirname(os.path.abspath(__file__))
MENTAH = os.path.join(SINI, "mentah")
RUMAH = os.path.realpath(os.environ.get("EC_RUMAH", "/tmp/ecbook/rumah"))
KOLOM, BARIS = 88, 30
PROMPT = r"nama@komputer [^\r\n]*? % "
ENV = {"HOME": RUMAH, "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "USER": "nama",
       "LOGNAME": "nama", "SHELL": "/bin/zsh", "TERM": "xterm-256color",
       "LANG": "en_US.UTF-8", "TMPDIR": "/tmp/ecbook/dasar-a/tmp"}


def siapkan():
    os.makedirs(MENTAH, exist_ok=True)
    os.makedirs(os.path.join(RUMAH, "Downloads"), exist_ok=True)
    os.makedirs(ENV["TMPDIR"], exist_ok=True)
    rc = os.path.join(RUMAH, ".zshrc")
    if not os.path.exists(rc):      # `conda init` menambah bloknya sendiri di sini
        with open(rc, "w") as f:
            f.write("PS1='nama@komputer %1~ %# '\nunsetopt PROMPT_SP\n")
    cfg = os.path.join(RUMAH, ".jupyter")
    os.makedirs(cfg, exist_ok=True)
    with open(os.path.join(cfg, "jupyter_server_config.py"), "w") as f:
        # Token tetap: Jupyter lalu mencetak "token=..." dan bukan tokennya.
        # Peramban tidak dibuka agar desktop tidak tersentuh.
        f.write("c.IdentityProvider.token = 'belajar'\n"
                "c.ExtensionApp.open_browser = False\n"
                "c.ServerApp.open_browser = False\n")


class Sesi:
    def __init__(self, adegan, di=None):
        self.log = open(os.path.join(MENTAH, adegan + ".ansi"), "wb")
        self.p = pexpect.spawn("/bin/zsh", ["-i"], env=ENV, cwd=di or RUMAH,
                               dimensions=(BARIS, KOLOM), timeout=900)
        self.p.logfile_read = self.log
        self.p.expect(PROMPT)

    def ketik(self, teks, tunggu=PROMPT, timeout=900):
        time.sleep(0.4)
        self.p.send(teks + "\r")
        self.p.expect(tunggu, timeout=timeout)
        time.sleep(0.3)

    def tutup(self):
        self.p.close(force=True)
        self.log.close()


def halo():
    s = Sesi("02-halo"); s.ketik("echo halo"); s.tutup()


def miniforge():
    s = Sesi("02-miniforge")
    s.ketik("bash ~/Downloads/Miniforge3-Darwin-arm64.sh", r"continue\r\n>>> ")
    s.p.send("\r")
    while s.p.expect([r"license terms\? \[yes\|no\]\r\n>>> ", pexpect.TIMEOUT],
                     timeout=1.5):      # selama lisensi belum habis: spasi
        s.p.send(" ")
    s.ketik("yes", r"\[/[^\]]*\] >>> ")
    s.ketik("", r"\[no\] >>> ")
    s.ketik("yes")
    s.tutup()


def conda():
    s = Sesi("02-conda"); s.ketik("conda --version"); s.tutup()


def buat():
    s = Sesi("02-buat")
    s.ketik("conda create -n earthchange python=3.12", r"Proceed \(\[y\]/n\)\? ")
    s.ketik("y")
    s.tutup()


def aktif():
    s = Sesi("02-aktif")
    s.ketik("conda activate earthchange"); s.ketik("python --version"); s.tutup()


def _aktif(adegan, di=None):
    s = Sesi(adegan, di); s.ketik("conda activate earthchange"); return s


def pasang():
    s = _aktif("02-pasang")
    s.ketik('pip install "earthchange[all]" jupyterlab', timeout=1500); s.tutup()


def periksa():
    s = _aktif("02-periksa")
    s.ketik("pip show earthchange"); s.ketik("earthchange --list")
    s.ketik('python -c "import earthchange as ec; print(ec.run)"'); s.tutup()


def folder():
    s = _aktif("02-folder")
    s.ketik("mkdir belajar-earthchange"); s.ketik("cd belajar-earthchange")
    s.ketik("pwd"); s.tutup()


def jupyter():
    s = _aktif("02-jupyter", os.path.join(RUMAH, "belajar-earthchange"))
    s.ketik("jupyter lab", r"127\.0\.0\.1:\d+/lab\?token=\S+")
    time.sleep(3)
    s.p.sendintr(); s.p.expect(r"\(y/\[n\]\)\? "); s.ketik("y"); s.tutup()


def besok():
    s = Sesi("02-besok")
    s.ketik("conda activate earthchange"); s.ketik("cd belajar-earthchange")
    s.ketik("jupyter lab", r"127\.0\.0\.1:\d+/lab\?token=\S+")
    time.sleep(2); s.p.sendintr(); s.p.expect(r"\? "); s.ketik("y"); s.tutup()


ADEGAN = [halo, miniforge, conda, buat, aktif, pasang, periksa, folder, jupyter, besok]

if __name__ == "__main__":
    siapkan()
    mau = sys.argv[1:]
    for f in ADEGAN:
        if not mau or f.__name__ in mau:
            t = time.time(); f()
            print(f"{f.__name__}: {time.time() - t:.0f} detik", flush=True)
