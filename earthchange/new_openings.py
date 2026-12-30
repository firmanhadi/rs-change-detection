#!/usr/bin/env python3
"""New openings — which ground was green before and is stripped now, patch by patch.

`mining` and `deforestation` compare two medians and report a percentage of the
box. That percentage mixes farm clearing, drying fields, smoke and pits, and it
does not say where to look. This scenario answers the question people actually
ask — "is there new activity, where, and since when?" — and draws the answer on
one sheet: the site before, with every new opening outlined, and close-ups of
the most important ones on three dates.

Method
  1. Every Sentinel-2 date in both windows is read separately (no median), with
     clouds masked, and local HAZE masked too. Smoke passes the cloud masks as
     "clear" while pushing NDVI down, so a smoky August looks like clearing.
  2. An opening is ground whose median NDVI was above 0.6 in --pre and which is
     open (NDVI < 0.4, or water) in BOTH of its last two usable looks in --post.
     Asking for the last two drops a passing shadow and a field already regrown.
  3. Each patch is labelled "pit-like" or "other clearing". Washed sand and pond
     water are bright in red and dark in short-wave infrared; soil and crop
     residue are the reverse. The limits were set on ONE site (Capkala, West
     Kalimantan, 2026), by comparing with patches judged by eye.
  4. Sentinel-1 VH is compared for each patch as an independent check: stripping
     vegetation makes the ground darker in radar.

What it cannot say: who is digging, whether they hold a permit, or what the
material is. Outlines are 10 m pixels, so a patch under ~0.1 ha is a hint.

Outputs: new-openings_<name>.png and .pdf (the sheet), .geojson, .csv, .tif (1 = pit-like, 2 = other
clearing, 0 = tested and unchanged, 255 = not tested) and stats.json.
Backends: gee (Cloud Score+ masks) or mpc (Sentinel-2 scene classification).
"""

import csv
import datetime as dt
import json
import math
import os
import time

PX = 10.0                     # metres
BANDS = ("B02", "B03", "B04", "B08", "B11")
B, G, R, N, S = range(5)      # positions in the stack
GREEN_NDVI = 0.6              # vegetated before
OPEN_NDVI = 0.4               # stripped after
LOOKS = 2                     # most recent usable looks that must all be open
MIN_HA = 0.05                 # five pixels
TOUCH_M = 50.0                # "touches" an older pit
PIT_RATIO = 1.15              # SWIR/red below this: washed sand or water
PIT_RATIO_TOUCHING = 1.8      # looser where the patch touches an older pit
HAZE_DN = 520.0               # local dark-object blue reflectance x 10000
HAZE_MARGIN = 200.0           # ... or this far above the pixel's own clean level
THIN_HAZE = 300.0             # above the limit, bare soil can still be recognised
RADAR_DROP_DB = 1.5           # 5th percentile of stable green ground at Capkala
MAX_RADIUS_KM = 8.0           # every date is held in memory at 10 m
PANEL_PX = 60                 # close-up width, 600 m
KINDS = {1: "pit_like", 2: "other_clearing"}


# ----------------------------- pure helpers (testable) -----------------------------
def utm_grid(lon, lat, radius_km):
    """(epsg, x0, y0, n): a north-up square 10 m UTM grid centred on the point."""
    from rasterio.warp import transform
    epsg = (32600 if lat >= 0 else 32700) + min(60, int((lon + 180) // 6) + 1)
    xs, ys = transform("EPSG:4326", f"EPSG:{epsg}", [lon], [lat])
    n = 2 * int(round(radius_km * 1000 / PX))
    x0 = round(xs[0] / PX) * PX - n // 2 * PX
    y0 = round(ys[0] / PX) * PX + n // 2 * PX
    return epsg, x0, y0, n


def _ratio(a, b):
    import numpy as np
    a, b = a.astype("float32"), b.astype("float32")
    return (a - b) / np.maximum(a + b, 1.0)


def sieve(mask, min_px):
    """(labels, count) of connected patches of at least min_px, largest first."""
    import numpy as np
    from scipy import ndimage as ndi
    lab, _ = ndi.label(mask, np.ones((3, 3)))
    size = np.bincount(lab.ravel())
    size[0] = 0
    order = [i for i in np.argsort(-size, kind="stable") if size[i] >= min_px]
    table = np.zeros(len(size), "int32")
    for new, old in enumerate(order, 1):
        table[old] = new
    return table[lab], len(order)


def bare_soil(img):
    """Unmistakably bare: NDVI near zero and much redder than blue.

    Cloud and smoke are white to bluish, so they can hide this signature but not
    create it. It rescues looks that would otherwise be thrown away: fresh sand is
    bright enough for the Sentinel-2 scene classification to call it cloud, which
    hid the largest new pit at Capkala from the mpc backend.
    """
    return (_ratio(img[N], img[R]) < 0.2) & (img[R] > 1.35 * img[B])


def usable_masks(stack, clear):
    """Clear AND haze-free pixels per date.

    Haze is read from the darkest nearby blue pixels (10th percentile in a
    ~400 m neighbourhood): over vegetation that is near zero in clean air, so
    whatever is there is the atmosphere. A place with no dark surface at all
    (a town, a large pit field) would always fail a fixed limit, so the limit
    rises with the pixel's own cleanest quarter of dates.
    """
    import numpy as np
    from scipy import ndimage as ndi
    n = stack.shape[-1]
    dark = []
    for img, ok in zip(stack, clear):
        blue = np.where(ok, img[B], 9999)[::4, ::4]
        dark.append(ndi.percentile_filter(blue, 10, size=min(11, max(3, n // 8 * 2 + 1))))
    dark = np.stack(dark).astype("float32")
    seen = np.where(dark < 9000, dark, np.nan)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            own = np.nanpercentile(seen, 25, axis=0)
    limit = np.maximum(HAZE_DN, np.nan_to_num(own, nan=0.0) + HAZE_MARGIN)
    out = np.zeros(clear.shape, bool)
    for i in range(len(stack)):
        bad = np.kron(dark[i] >= limit, np.ones((4, 4), bool))[:n, :n]
        out[i] = ndi.binary_erosion(clear[i] & ~bad, iterations=2, border_value=1)
        thin = np.kron(dark[i] < limit + THIN_HAZE, np.ones((4, 4), bool))[:n, :n]
        out[i] |= (ndi.binary_erosion(clear[i], iterations=2, border_value=1)
                   & thin & bare_soil(stack[i]))
    return out


def find_openings(stack, ok, is_pre, min_ha=MIN_HA):
    """Label new openings. Returns (labels, n, tested, older_pits, ndvi, water, once).

    `once` is green ground open in its newest usable look only: too little
    evidence to report as a patch, too much to leave unsaid.

    `older_pits` is ground already open and bright, or water, in --pre and at
    least 0.4 ha across: what a new patch may be an extension of.
    """
    import warnings

    import numpy as np
    from scipy import ndimage as ndi
    ndvi = np.stack([_ratio(i[N], i[R]) for i in stack])
    water = np.stack([_ratio(i[G], i[S]) for i in stack]) > 0
    ndvi[~ok] = np.nan
    pre = np.where(is_pre)[0]
    post = np.where(~is_pre)[0]
    shape = stack.shape[-2:]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        before = np.nanmedian(ndvi[pre], axis=0)
        bright = np.nanmedian(np.where(ok[pre], (stack[pre, G].astype("float32")
                                                 + stack[pre, R]) / 2, np.nan), axis=0)
    looks, opened = np.zeros(shape, "int16"), np.zeros(shape, "int16")
    newest = np.zeros(shape, bool)
    for i in post[::-1]:                                    # newest first
        take = ok[i] & (looks < LOOKS)
        is_open = take & ((ndvi[i] < OPEN_NDVI) | water[i])
        newest |= is_open & (looks == 0)
        opened += is_open
        looks += take
    tested = np.isfinite(before) & (looks >= LOOKS)
    least = max(1, round(min_ha * 1e4 / PX ** 2))
    green = tested & (before > GREEN_NDVI)
    labels, count = sieve(green & (opened >= LOOKS), least)
    once = sieve(green & newest & (opened < LOOKS), least)[0] > 0
    n_ok = np.maximum(ok[pre].sum(0), 1)
    wet = (water[pre] & ok[pre]).sum(0) / n_ok > 0.5
    pits, _ = sieve(((before < OPEN_NDVI) & (bright > 900)) | wet, 40)
    older = ndi.distance_transform_edt(pits == 0) * PX if pits.any() else np.full(shape, 1e9)
    return labels, count, tested, older, ndvi, water, once


def describe(labels, count, stack, ok, ndvi, water, older, dates, is_pre, vh=None):
    """One dict per patch: size, dates, spectral label and radar change."""
    import numpy as np
    from scipy import ndimage as ndi
    boxes = ndi.find_objects(labels, count)
    out = []
    for k in range(1, count + 1):
        box = boxes[k - 1]
        z = labels[box] == k
        seen = [i for i in range(len(dates)) if ok[i][box][z].mean() > 0.6]
        first, last_green, best, peak = None, None, None, -1.0
        for i in seen:
            u = z & ok[i][box]
            is_open = ((ndvi[i][box] < OPEN_NDVI) | water[i][box])[u].mean() > 0.5
            if not is_pre[i] and is_open:
                first = first or dates[i]
                b = float(np.median((stack[i, G][box][u].astype("float32")
                                     + stack[i, R][box][u]) / 2))
                if b > peak:
                    best, peak = i, b
            if first is None and np.median(ndvi[i][box][u]) > 0.55:
                last_green = dates[i]
        ratio = None
        if best is not None:
            u = z & ok[best][box]
            ratio = float(np.median(stack[best, S][box][u] / np.maximum(stack[best, R][box][u], 1.0)))
        near = float(older[box][z].min())
        pit = ratio is not None and (ratio < PIT_RATIO
                                     or (near <= TOUCH_M and ratio < PIT_RATIO_TOUCHING))
        row, col = (float(v.mean()) for v in np.nonzero(z))
        rec = {"id": k, "ha": round(float(z.sum()) * PX ** 2 / 1e4, 2),
               "kind": KINDS[1 if pit else 2],
               "last_green": last_green, "first_open": first,
               "last_seen": dates[seen[-1]] if seen else None,
               "swir_red_ratio": None if ratio is None else round(ratio, 2),
               "distance_to_older_pit_m": int(near) if near < 1e8 else None,
               "row": row + box[0].start, "col": col + box[1].start}
        if vh is not None:
            lin = [np.nanmean(10 ** (v[box][z] / 10)) for v in vh]
            drop = 10 * math.log10(lin[0] / min(lin[1:])) if min(lin) > 0 else float("nan")
            rec["vh_drop_db"] = round(drop, 1) if math.isfinite(drop) else None
            rec["radar_agrees"] = bool(drop >= RADAR_DROP_DB) if math.isfinite(drop) else None
        out.append(rec)
    return out


def pick_windows(mask, size, n=3):
    """Top-left (row, col) of up to n non-overlapping windows holding most of `mask`.

    Pixels near a window's rim do not count towards it, unless the rim is the
    edge of the map, so a large patch is framed instead of cut in half.
    """
    import numpy as np
    m = mask.astype("int64")
    c = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    top = np.arange(m.shape[0] - size + 1)
    rim = size // 10
    a = np.where(top == 0, 0, top + rim)
    b = np.where(top == top[-1], top + size, top + size - rim)
    full = c[np.ix_(b, b)] - c[np.ix_(a, b)] - c[np.ix_(b, a)] + c[np.ix_(a, a)]
    out = []
    for _ in range(n):
        s = full.copy()
        for r, k in out:                                     # no overlap with earlier picks
            s[max(0, r - size + 1):r + size, max(0, k - size + 1):k + size] = 0
        if s.max() <= 0:
            break
        r, k = (int(v) for v in np.unravel_index(np.argmax(s), s.shape))
        rr, kk = np.nonzero(m[r:r + size, k:k + size])       # centre on what was found
        r2 = int(np.clip(r + (rr.min() + rr.max()) // 2 - size // 2, 0, m.shape[0] - size))
        k2 = int(np.clip(k + (kk.min() + kk.max()) // 2 - size // 2, 0, m.shape[1] - size))
        if all(abs(r2 - a) >= size or abs(k2 - b) >= size for a, b in out):
            r, k = r2, k2
        out.append((r, k))
    return out


def pick_dates(ok, is_pre, box, patch, is_open=None):
    """(before, middle, latest) image indices for one close-up; middle may be None.

    A date qualifies when the patches are visible and most of the window is.
    `is_open` (per date, already cropped to the window) makes the latest image one
    that shows the openings, not merely a clean one from before they existed.
    """
    import numpy as np
    view = np.array([o[box].mean() for o in ok])
    on = np.array([o[box][patch].mean() if patch.any() else 1.0 for o in ok])
    good = np.where((on > 0.9) & (view > 0.6))[0]
    if not len(good):
        good = np.where(on > 0.5)[0]
    pre = [i for i in good if is_pre[i]]
    pre = [i for i in pre if view[i] >= 0.95 * max(view[pre])]      # recent, but clean
    post = [i for i in good if not is_pre[i]]
    if is_open is not None and patch.any():
        shown = np.array([(o[box] & w)[patch].mean() for o, w in zip(ok, is_open)])
        cand = [i for i in np.where(~is_pre & (view > 0.5))[0]]
        if cand and max(shown[cand]) > 0:
            last = max(i for i in cand if shown[i] >= 0.9 * max(shown[cand]))
            post = [i for i in post if i < last] + [last]
    a = pre[-1] if pre else int(np.argmax(np.where(is_pre, view, -1)))
    c = post[-1] if post else int(np.argmax(np.where(~is_pre, view, -1)))
    mid = [i for i in post if i < c]
    # a middle date near the centre of the change, not next door to either end
    b = min(mid, key=lambda i: abs(i - (a + c) / 2)) if mid else None
    return a, b, c


# ----------------------------- text -----------------------------
MONTHS = {"id": "Januari Februari Maret April Mei Juni Juli Agustus September Oktober "
                "November Desember".split(),
          "en": "January February March April May June July August September October "
                "November December".split()}
SHORT = {"id": "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split(),
         "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()}
TEXT = {
    "id": {"title": "{name}: bukaan baru, {post}",
           "sub": "Tanah yang masih hijau pada {pre}, lalu terbuka pada dua pengamatan jelas terakhir.",
           "main": "Citra {date}, dengan garis bukaan baru",
           "pit": "Mirip tambang (pasir terang atau air)", "other": "Bukaan lain (kemungkinan ladang/kebun)",
           "none": "Tidak ditemukan bukaan baru pada bagian yang teramati.",
           "total": "Mirip tambang: {pit} ha di {npit} lokasi. Bukaan lain: {other} ha di {nother} lokasi. "
                    "Teramati cukup jelas: {tested}% area; sejak {late}: {tlate}%.",
           "foot": "Citra satelit tidak menunjukkan siapa pelakunya atau status izinnya. "
                   "Data: Copernicus Sentinel-2{s1}. Dibuat dengan earthchange{credit}.",
           "s1": " dan Sentinel-1", "credit": ". Olah data: {c}"},
    "en": {"title": "{name}: new openings, {post}",
           "sub": "Ground that was green in {pre} and open in its last two clear views.",
           "main": "Image of {date}, with new openings outlined",
           "pit": "Pit-like (bright sand or water)", "other": "Other clearing (probably farmland)",
           "none": "No new openings found in the part that could be observed.",
           "total": "Pit-like: {pit} ha in {npit} places. Other clearing: {other} ha in {nother} places. "
                    "Seen clearly enough: {tested}% of the area; since {late}: {tlate}%.",
           "foot": "Satellite images do not show who is responsible or whether there is a permit. "
                   "Data: Copernicus Sentinel-2{s1}. Made with earthchange{credit}.",
           "s1": " and Sentinel-1", "credit": ". Analysis: {c}"}}


def day_text(iso, lang, year=False):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {SHORT[lang][d.month - 1]}" + (f" {d.year}" if year else "")


def period_text(start, end, lang):
    """'Juli–Desember 2026', 'Juli 2025–Juni 2026' or 'Juli 2026'."""
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    m = MONTHS[lang]
    if (a.year, a.month) == (b.year, b.month):
        return f"{m[a.month - 1]} {a.year}"
    first = m[a.month - 1] + ("" if a.year == b.year else f" {a.year}")
    return f"{first}–{m[b.month - 1]} {b.year}"


def number(x, lang, digits=1):
    s = f"{x:.{digits}f}"
    return s.replace(".", ",") if lang == "id" else s


# ----------------------------- imagery -----------------------------
def _next_day(iso):
    return (dt.date.fromisoformat(iso) + dt.timedelta(days=1)).isoformat()


def load_gee(grid, windows):
    """(dates, int16 stack [t, band, y, x], clear [t, y, x], dates that failed)."""
    from concurrent.futures import ThreadPoolExecutor

    import ee
    import numpy as np
    import requests
    from rasterio.io import MemoryFile
    epsg, x0, y0, n = grid
    crs = f"EPSG:{epsg}"
    box = ee.Geometry.Rectangle([x0, y0 - n * PX, x0 + n * PX, y0], crs, False)
    cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
    # One filtered collection, never merge(): merging rewrites system:index, the
    # key linkCollection joins on, and every date then scores 0 % clear.
    spans = [ee.Filter.date(a, _next_day(b)) for a, b in windows]
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(box)
           .filter(ee.Filter.Or(*spans)).linkCollection(cs, ["cs_cdf"]))

    def seen(i):
        frac = i.select("cs_cdf").gt(0.65).unmask(0).reduceRegion(
            ee.Reducer.mean(), box, 60).get("cs_cdf")
        return ee.Feature(None, {"d": i.date().format("YYYY-MM-dd"), "c": frac})
    best = {}
    for f in col.map(seen).getInfo()["features"]:
        p = f["properties"]
        best[p["d"]] = max(best.get(p["d"], 0), p.get("c") or 0)
    dates = sorted(d for d, c in best.items() if c > 0.15)
    print(f"Sentinel-2: {len(best)} dates, {len(dates)} with usable sky")
    names = ["B2", "B3", "B4", "B8", "B11"]
    step = 1000                                     # stays under the request limit
    tiles = [(r, c, min(step, n - r), min(step, n - c))
             for r in range(0, n, step) for c in range(0, n, step)]

    def fetch(job):
        d, (r, c, h, w) = job
        day = col.filterDate(d, _next_day(d))
        img = (day.select(names).mosaic()
               .addBands(day.select("cs_cdf").mosaic().multiply(1000)).unmask(0).toInt16())
        err = None
        for attempt in range(3):
            try:
                url = img.getDownloadURL({
                    "crs": crs, "dimensions": f"{w}x{h}", "format": "GEO_TIFF",
                    "crs_transform": [PX, 0, x0 + c * PX, 0, -PX, y0 - r * PX]})
                resp = requests.get(url, timeout=(30, 180))
                resp.raise_for_status()
                with MemoryFile(resp.content) as m, m.open() as src:
                    return d, r, c, src.read()
            except Exception as e:  # noqa: BLE001 — retried, then reported by date
                err = e
                time.sleep(3 * (attempt + 1))
        return d, r, c, err

    stack = np.zeros((len(dates), 5, n, n), "int16")
    clear = np.zeros((len(dates), n, n), bool)
    failed = {}
    with ThreadPoolExecutor(12) as ex:
        for d, r, c, a in ex.map(fetch, [(d, t) for d in dates for t in tiles]):
            if isinstance(a, Exception):
                failed[d] = a.__class__.__name__
                continue
            i = dates.index(d)
            stack[i, :, r:r + a.shape[1], c:c + a.shape[2]] = a[:5]
            clear[i, r:r + a.shape[1], c:c + a.shape[2]] = (a[5] > 650) & (a[3] > 0)
    return dates, stack, clear, failed


def _geobox(grid):
    from affine import Affine
    from odc.geo.geobox import GeoBox
    epsg, x0, y0, n = grid
    return GeoBox((n, n), Affine(PX, 0, x0, 0, -PX, y0), f"EPSG:{epsg}")


def load_mpc(grid, windows, bbox):
    """As load_gee, from Planetary Computer. Clouds come from the scene
    classification (SCL), corrected where it takes bright sand for cloud."""
    import numpy as np
    import odc.stac

    from .mpc_backend import _catalog
    items = []
    for a, b in windows:
        items += list(_catalog().search(collections=["sentinel-2-l2a"], bbox=bbox,
                                        datetime=f"{a}/{b}",
                                        query={"eo:cloud_cover": {"lt": 85}}).items())
    if not items:
        return [], np.zeros((0, 5, grid[3], grid[3]), "int16"), np.zeros((0, grid[3], grid[3]), bool), {}
    ds = odc.stac.load(items, geobox=_geobox(grid), bands=list(BANDS) + ["SCL"], groupby="solar_day",
                       chunks={"x": 1024, "y": 1024},
                       resampling={"SCL": "nearest", "*": "bilinear"}).compute()
    days = [str(t)[:10] for t in ds["time"].values.astype("datetime64[D]")]
    scl = ds["SCL"].values
    stack = np.stack([ds[b].values.astype("int32") for b in BANDS], axis=1)
    valid = stack[:, N] > 0
    # Processing baseline 04.00 added 1000 to every value from 2022-01-25.
    new = np.array([d >= "2022-01-25" for d in days])
    stack[new] = np.maximum(stack[new] - 1000, 1)
    clear = np.isin(scl, (2, 4, 5, 6, 7))
    for i in range(len(days)):                          # bright sand taken for cloud
        clear[i] |= np.isin(scl[i], (8, 9)) & bare_soil(stack[i])
    clear &= valid
    keep = [i for i in range(len(days)) if clear[i].mean() > 0.15]
    print(f"Sentinel-2: {len(days)} dates, {len(keep)} with usable sky")
    return ([days[i] for i in keep], np.minimum(stack[keep], 32000).astype("int16"), clear[keep], {})


def radar_windows(pre, post):
    """--pre, then --post cut into thirds (or fewer when short), as date pairs."""
    a, b = (dt.date.fromisoformat(d) for d in post)
    days = (b - a).days + 1
    k = max(1, min(3, days // 36))                      # three passes at 12 days
    cuts = [a + dt.timedelta(days=round(days * i / k)) for i in range(k + 1)]
    return [tuple(pre)] + [(cuts[i].isoformat(), (cuts[i + 1] - dt.timedelta(days=1)).isoformat())
                           for i in range(k)]


def radar_gee(grid, windows):
    """Mean VH (dB) per window on one orbit direction, or raises."""
    import ee
    import numpy as np
    import requests
    from rasterio.io import MemoryFile
    epsg, x0, y0, n = grid
    if n > 1600:
        raise RuntimeError("area too large for a single radar request")
    box = ee.Geometry.Rectangle([x0, y0 - n * PX, x0 + n * PX, y0], f"EPSG:{epsg}", False)

    def col(orbit, w):
        return (ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(box)
                .filterDate(w[0], _next_day(w[1])).filter(ee.Filter.eq("instrumentMode", "IW"))
                .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
                .filter(ee.Filter.eq("orbitProperties_pass", orbit)).select("VH"))
    counts = {o: ee.List([col(o, w).size() for w in windows]).getInfo()
              for o in ("DESCENDING", "ASCENDING")}
    orbit = max(counts, key=lambda o: (min(counts[o]) > 0, sum(counts[o])))
    if min(counts[orbit]) == 0:
        raise RuntimeError(f"no orbit covers every window: {counts}")
    # Average power, not decibels: the mean of logs is biased low under speckle.
    img = ee.Image.cat([col(orbit, w).map(lambda i: ee.Image(10).pow(i.divide(10))).mean()
                        .rename(f"w{k}") for k, w in enumerate(windows)]).toFloat()
    url = img.getDownloadURL({"crs": f"EPSG:{epsg}", "dimensions": f"{n}x{n}", "format": "GEO_TIFF",
                              "crs_transform": [PX, 0, x0, 0, -PX, y0]})
    resp = requests.get(url, timeout=(30, 240))
    resp.raise_for_status()
    with MemoryFile(resp.content) as m, m.open() as src:
        a = src.read().astype("float32")
    return 10 * np.log10(np.where(a > 0, a, np.nan)), orbit.lower(), counts[orbit]


def radar_mpc(grid, windows, bbox):
    import numpy as np

    from .mpc_backend import _best_orbit, _s1_mean_db
    orbit, covered, counts = _best_orbit(bbox, windows, "vh")
    if not covered:
        raise RuntimeError(f"no orbit covers every window: {counts}")
    gb = _geobox(grid)
    return (np.stack([_s1_mean_db(bbox, a, b, "vh", orbit, geobox=gb)[0] for a, b in windows]),
            orbit, counts)


# ----------------------------- outputs -----------------------------
def class_raster(labels, patches, tested):
    import numpy as np
    out = np.where(tested, 0, 255).astype("uint8")
    table = np.zeros(len(patches) + 1, "uint8")
    for p in patches:
        table[p["id"]] = 1 if p["kind"] == KINDS[1] else 2
    return np.where(labels > 0, table[labels], out)


def write_vectors(base, labels, patches, grid):
    """Outlines as GeoJSON (lon/lat) and the same table as CSV."""
    from rasterio.features import shapes
    from rasterio.transform import Affine
    from rasterio.warp import transform, transform_geom
    epsg, x0, y0, _ = grid
    crs = f"EPSG:{epsg}"
    if patches:
        lons, lats = transform(crs, "EPSG:4326", [x0 + (p["col"] + .5) * PX for p in patches],
                               [y0 - (p["row"] + .5) * PX for p in patches])
        for p, lon, lat in zip(patches, lons, lats):
            p.pop("row"), p.pop("col")
            p["lat"], p["lon"] = round(lat, 5), round(lon, 5)
    polys = {}
    for geom, k in shapes(labels.astype("int32"), labels > 0, connectivity=8,
                          transform=Affine(PX, 0, x0, 0, -PX, y0)):
        polys.setdefault(int(k), []).append(transform_geom(crs, "EPSG:4326", geom, precision=6)["coordinates"])
    feats = [{"type": "Feature", "properties": p,
              "geometry": {"type": "MultiPolygon", "coordinates": polys[p["id"]]}} for p in patches]
    with open(base + ".geojson", "w") as f:
        json.dump({"type": "FeatureCollection", "features": feats}, f)
    cols = ["id", "ha", "kind", "last_green", "first_open", "last_seen", "swir_red_ratio",
            "distance_to_older_pit_m", "vh_drop_db", "radar_agrees", "lat", "lon"]
    with open(base + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(patches)


def draw(path, stack, ok, dates, is_pre, classes, stats, name, pre, post, lang="id",
         title=None, credit=None, radar=True):
    """The sheet: the site before with every opening outlined, and close-ups.

    Written to `path` (.png) and beside it as .pdf, where the outlines and text
    stay sharp at any print size.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.lines import Line2D
    from matplotlib.patches import Rectangle
    t, n = TEXT[lang], classes.shape[0]
    pit, other = classes == 1, classes == 2
    col = {"pit": "#ff7a00", "other": "#7fd4ff"}

    def rgb(i):
        a = stack[i][[R, G, B]].transpose(1, 2, 0).astype("float32")
        return np.clip((a - 150) / 1900, 0, 1) ** .65

    def show(ax, i, r, c, w, lw):
        ax.imshow(rgb(i)[r:r + w, c:c + w], extent=(c - .5, c + w - .5, r + w - .5, r - .5),
                  interpolation="nearest")
        for m, k in ((other, "other"), (pit, "pit")):
            if m[r:r + w, c:c + w].any():
                ax.contour(m, [.5], colors=col[k], linewidths=lw)
        ax.set(xlim=(c - .5, c + w - .5), ylim=(r + w - .5, r - .5), xticks=[], yticks=[])

    def bar(ax, r, c, w, share=.36, tall=.042):
        m = max(v for v in (50, 100, 200, 500, 1000, 2000, 5000) if v <= max(50, w * PX * share))
        px, x, y, h = m / PX, c + w * .05, r + w * .96, w * tall
        ax.add_patch(Rectangle((x - px * .1, y - h * 2), px * 1.2, h * 2.7, fc="white", ec="none", zorder=5))
        ax.plot([x, x + px], [y, y], color="k", lw=3, zorder=6, solid_capstyle="butt")
        ax.text(x + px / 2, y - h * .4, f"{m // 1000} km" if m >= 1000 else f"{m} m",
                ha="center", fontsize=10, zorder=7)

    main = pit if pit.any() else other
    size = min(PANEL_PX, n // 2)
    wins = pick_windows(main, size) if main.any() else []
    clear = np.array([o.mean() for o in ok])
    pres = np.where(is_pre)[0]
    good = [i for i in pres if clear[i] >= .95 * clear[pres].max()]
    base = good[-1]
    wide = 18.5 if wins else 10.6
    fig = plt.figure(figsize=(wide, 11.9))
    fx = lambda v: v * 18.5 / wide  # noqa: E731 — layout was drawn for the wide sheet
    ax = fig.add_axes([fx(.02), .115, fx(.49), .762])
    show(ax, base, 0, 0, n, 1.1)
    bar(ax, 0, 0, n, .2, .014)
    ax.set_title(t["main"].format(date=day_text(dates[base], lang, True)), loc="left", fontsize=13)
    shown = []
    for k, (r, c) in enumerate(wins):
        letter = "ABC"[k]
        ax.add_patch(Rectangle((c, r), size, size, fc="none", ec="white", lw=1.8))
        right = c + size * 1.7 < n
        ax.text(c + size * 1.07 if right else c - size * .07, r + size * .35, letter, color="white",
                fontsize=16, fontweight="bold", ha="left" if right else "right")
        box = np.s_[r:r + size, c:c + size]
        opened = [(_ratio(s[N][box], s[R][box]) < OPEN_NDVI) | (_ratio(s[G][box], s[S][box]) > 0)
                  for s in stack]
        trio = pick_dates(ok, is_pre, box, main[box], opened)
        ha = main[box].sum() * PX ** 2 / 1e4
        for j, i in enumerate(trio):
            if i is None:
                continue
            p = fig.add_axes([.54 + j * .153, .637 - k * .2685, .149, .2317])
            show(p, i, r, c, size, 1.6)
            head = f"{letter}. {number(ha, lang)} ha, " if j == 0 else ""
            p.set_title(head + day_text(dates[i], lang, dates[i][:4] != post[1][:4]), loc="left", fontsize=11)
            if j == 0:
                bar(p, r, c, size)
        shown.append({"panel": letter, "ha": round(float(ha), 2),
                      "dates": [dates[i] for i in trio if i is not None]})
    fig.text(fx(.02), .955, title or t["title"].format(name=name.replace("_", " "), post=period_text(*post, lang)),
             fontsize=23 if wins else 18, fontweight="bold")
    fig.text(fx(.02), .922, t["sub"].format(pre=period_text(*pre, lang)), fontsize=13.5 if wins else 11)
    small = 11 if wins else 8.5
    if main.any():
        fig.legend(handles=[Line2D([], [], color=col[k], lw=3, label=t[k]) for k in ("pit", "other")],
                   loc="lower left", bbox_to_anchor=(fx(.013), .066), ncol=2, frameon=False, fontsize=small + 1)
    else:
        fig.text(fx(.02), .085, t["none"], fontsize=small + 1, fontweight="bold")
    fig.text(fx(.02), .046, t["total"].format(
        pit=number(stats["pit_like_ha"], lang), npit=stats["pit_like_patches"],
        other=number(stats["other_clearing_ha"], lang), nother=stats["other_clearing_patches"],
        tested=round(stats["pct_tested"]), late=day_text(stats["late_from"], lang, True),
        tlate=round(stats["pct_tested_late"])), fontsize=small, wrap=True)
    fig.text(fx(.02), .018, t["foot"].format(s1=t["s1"] if radar else "",
             credit=t["credit"].format(c=credit) if credit else ""), fontsize=small, wrap=True)
    fig.savefig(path, dpi=125)
    with plt.rc_context({"pdf.fonttype": 42}):              # real, searchable text
        fig.savefig(os.path.splitext(path)[0] + ".pdf")
    plt.close(fig)
    return shown


# ----------------------------- run -----------------------------
def analyse(dates, stack, clear, pre, post, vh=None, min_ha=MIN_HA):
    """Everything between the imagery and the files. Dates must be sorted.

    Returns (labels, classes, patches, ok, is_pre, stats).
    """
    import numpy as np
    is_pre = np.array([d <= pre[1] for d in dates], bool)
    if not is_pre.any() or is_pre.all():
        which = "--pre" if not is_pre.any() else "--post"
        raise SystemExit(f"No usable Sentinel-2 dates in the {which} window: every image was "
                         "cloudy or missing. Widen that window.")
    ok = usable_masks(stack, clear)
    labels, count, tested, older, ndvi, water, once = find_openings(stack, ok, is_pre, min_ha)
    patches = describe(labels, count, stack, ok, ndvi, water, older, dates, is_pre, vh)
    classes = class_raster(labels, patches, tested)
    # How much of the area was looked at in the last third of --post. Without
    # this a cloudy season reads as a quiet one.
    a, b = (dt.date.fromisoformat(d) for d in post)
    late = (a + (b - a) * 2 / 3).isoformat()
    recent = np.array([d >= late for d in dates])
    pct = lambda m: round(100.0 * float(m.mean()), 1)  # noqa: E731
    by = {k: [p for p in patches if p["kind"] == k] for k in KINDS.values()}
    stats = {"method": "New openings (Sentinel-2, last two usable looks)",
             "pre": list(pre), "post": list(post),
             "dates_pre": [d for d, p in zip(dates, is_pre) if p],
             "dates_post": [d for d, p in zip(dates, is_pre) if not p],
             "area_ha": round(classes.size * PX ** 2 / 1e4),
             "pct_tested": pct(tested), "late_from": late,
             "open_in_newest_look_only_ha": round(float(once.sum()) * PX ** 2 / 1e4, 2),
             "pct_tested_late": pct(ok[recent].any(0)) if recent.any() else 0.0}
    for k, v in by.items():
        stats[f"{k}_ha"] = round(sum(p["ha"] for p in v), 2)
        stats[f"{k}_patches"] = len(v)
    if vh is not None and patches:
        area = sum(p["ha"] for p in by[KINDS[1]])
        agree = sum(p["ha"] for p in by[KINDS[1]] if p.get("radar_agrees"))
        stats["pct_pit_like_area_radar_agrees"] = round(100 * agree / area, 1) if area else None
    return labels, classes, patches, ok, is_pre, stats


def run(backend, lat, lon, radius, name, run_dir, run_id, pre=None, post=None,
        config_key=None, min_ha=None, lang="id", title=None, credit=None):
    """Entry point called by detect.py. Writes everything to run_dir."""
    if backend not in ("gee", "mpc"):
        raise SystemExit("new-openings runs with --backend gee or --backend mpc.")
    if radius > MAX_RADIUS_KM:
        raise SystemExit(f"new-openings reads every image at 10 m, so --radius is limited to "
                         f"{MAX_RADIUS_KM:g} km (got {radius:g}). Run neighbouring areas separately.")
    if pre[1] >= post[0]:
        raise SystemExit(f"--pre must end before --post starts (got {pre[1]} and {post[0]}).")
    try:
        import matplotlib  # noqa: F401
        import numpy as np
        import rasterio
        import scipy  # noqa: F401
    except ImportError as e:
        raise SystemExit(f"new-openings needs {e.name}: pip install 'earthchange[{backend},maps]'")
    grid = utm_grid(lon, lat, radius)
    epsg, x0, y0, n = grid
    windows = [tuple(pre), tuple(post)]
    if backend == "gee":
        from .gee_utils import initialize_ee
        initialize_ee(config_key)
        dates, stack, clear, failed = load_gee(grid, windows)
    else:
        from .mpc_backend import square_bbox
        bbox = square_bbox(lon, lat, radius * 1.02)
        dates, stack, clear, failed = load_mpc(grid, windows, bbox)
    if failed:
        print(f"  WARNING: {len(failed)} date(s) could not be downloaded in full: {failed}")
    vh, radar = None, {}
    rw = radar_windows(pre, post)
    try:
        vh, orbit, counts = radar_gee(grid, rw) if backend == "gee" else radar_mpc(grid, rw, bbox)
        radar = {"orbit": orbit, "windows": [list(w) for w in rw], "images_per_window": counts}
        print(f"Sentinel-1: {orbit}, images per window {counts}")
    except Exception as e:  # noqa: BLE001 — a cross-check, not the measurement
        radar = {"unavailable": f"{e.__class__.__name__}: {e}"[:200]}
        print(f"  WARNING: radar cross-check skipped ({radar['unavailable']})")

    labels, classes, patches, ok, is_pre, stats = analyse(
        dates, stack, clear, pre, post, vh, min_ha or MIN_HA)
    stats["radar"] = radar
    if failed:
        stats["dates_failed"] = failed

    base = os.path.join(run_dir, f"new-openings_{name}")
    write_vectors(base, labels, patches, grid)
    with rasterio.open(base + ".tif", "w", driver="GTiff", height=n, width=n, count=1, dtype="uint8",
                       crs=f"EPSG:{epsg}", transform=rasterio.Affine(PX, 0, x0, 0, -PX, y0),
                       nodata=255, compress="deflate") as dst:
        dst.write(classes, 1)
    langs = ("id", "en") if lang == "both" else (lang,)
    for lg in langs:
        png = base + (f"_{lg}" if lang == "both" else "") + ".png"
        stats["panels"] = draw(png, stack, ok, dates, is_pre, classes, stats, name, pre, post, lg,
                               title, credit, radar=vh is not None)
    with open(os.path.join(run_dir, "stats.json"), "w") as f:
        json.dump({"run_id": run_id, "scenario": "new-openings", "backend": backend,
                   "location": {"lat": lat, "lon": lon}, "radius_km": radius,
                   "results": stats}, f, indent=2)

    print("\n=== Results ===")
    print(f"Pit-like:       {stats['pit_like_ha']:6.1f} ha in {stats['pit_like_patches']} places")
    print(f"Other clearing: {stats['other_clearing_ha']:6.1f} ha in {stats['other_clearing_patches']} places")
    for p in [p for p in patches if p["kind"] == KINDS[1]][:8]:
        tail = f", radar {-p['vh_drop_db']:+.1f} dB" if p.get("vh_drop_db") is not None else ""
        print(f"  {p['ha']:5.2f} ha  {p['lat']}, {p['lon']}  green {p['last_green']} -> open {p['first_open']}{tail}")
    if stats["open_in_newest_look_only_ha"]:
        print(f"Open in the newest look only: {stats['open_in_newest_look_only_ha']:.1f} ha, not counted above. "
              "New ground or a passing shadow; a later run will tell.")
    print(f"Seen clearly enough: {stats['pct_tested']:.0f}% of the area; "
          f"since {stats['late_from']}: {stats['pct_tested_late']:.0f}%")
    if stats["pct_tested_late"] < 80:
        print("  Part of the area was hidden late in the window, so recent openings may be missing.")
    print("The pit-like label was calibrated on one site. Check it against the close-ups.")
    return stats
