"""Halaman publik Earth Engine untuk Bab 5: peramban baru, tanpa masuk akun."""

import os

from playwright.sync_api import sync_playwright
from tangkap_jupyter import MENTAH, buka_peramban

HALAMAN = {
    "05-02-noncommercial": "https://earthengine.google.com/noncommercial/",
    "05-03-panduan-akses":
        "https://developers.google.com/earth-engine/guides/access?hl=en"
        "#registration-walkthrough",
}

with sync_playwright() as p:
    br = buka_peramban(p)
    for nama, url in HALAMAN.items():
        h = br.new_context(viewport={"width": 1000, "height": 640},
                           device_scale_factor=2, color_scheme="light",
                           locale="en-US").new_page()
        h.goto(url, wait_until="load")
        h.wait_for_timeout(4000)
        for t in ("Ok, Got it.", "OK, got it", "Got it", "No thanks", "Dismiss"):
            tombol = h.get_by_role("button", name=t)
            if tombol.count() and tombol.first.is_visible():
                tombol.first.click()
                h.wait_for_timeout(500)
        if "noncommercial" in nama:
            h.get_by_text("Institution Type").first.scroll_into_view_if_needed()
            h.wait_for_timeout(800)
        h.screenshot(path=os.path.join(MENTAH, nama + ".png"))
        print("potret", nama, h.url)
    br.close()
