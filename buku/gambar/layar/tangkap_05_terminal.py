"""Rekam sesi terminal sungguhan untuk Bab 5 (memakai alat dari Bab 2).

`earthengine authenticate` direkam hanya sampai menunggu peramban, lalu
dihentikan: tidak ada akun yang masuk. BROWSER diganti program kosong supaya
tidak ada jendela yang terbuka. ID proyeknya contoh.
"""

import os

import tangkap_terminal as t

KRED = os.path.join(t.RUMAH, ".config", "earthengine", "credentials")


def main():
    if os.path.exists(KRED):
        raise SystemExit("Rumah netral sudah berisi kredensial; jangan ditimpa.")
    t.ENV["BROWSER"] = "/usr/bin/true"
    t.siapkan()
    s = t._aktif("05-pustaka")
    s.ketik("pip show earthengine-api")
    s.tutup()
    s = t._aktif("05-masuk")
    s.ketik("earthengine authenticate", r"Waiting for[^\r\n]*\r?\n", timeout=60)
    s.tutup()
    s = t._aktif("05-proyek")
    s.ketik("earthengine set_project ID-PROYEK-ANDA")
    s.tutup()
    os.remove(KRED)              # hanya berisi ID contoh di atas


if __name__ == "__main__":
    main()
