"""new-openings, offline: a small made-up landscape with known answers.

Each feature in it is a way the first version of this analysis went wrong at
Capkala: smoke that cloud masks call clear, a pit hidden by late cloud, a field
that greened up again, and farm clearing counted as mining.
"""

import csv
import json

import numpy as np
import pytest

pytest.importorskip("scipy")
pytest.importorskip("rasterio")

from earthchange import new_openings as no  # noqa: E402

N = 120
PRE, POST = ("2026-04-01", "2026-06-30"), ("2026-07-01", "2026-12-29")
DATES = ["2026-04-10", "2026-05-10", "2026-06-10",
         "2026-07-10", "2026-08-10", "2026-09-10", "2026-11-10", "2026-12-10"]
#          B02   B03   B04   B08   B11
GREEN = (250, 500, 350, 3500, 1500)
SAND = (1500, 2100, 2500, 2900, 2300)
SOIL = (600, 900, 1200, 2000, 2900)
WATER = (700, 900, 600, 300, 100)
PIT, FIELD, REGROWN, EXTENSION = (np.s_[20:30, 20:30], np.s_[80:92, 20:32],
                                  np.s_[20:30, 80:90], np.s_[80:90, 90:96])
OLD_PIT = np.s_[78:92, 70:90]


def paint(img, box, colour):
    img[(slice(None),) + box] = np.array(colour)[:, None, None]


@pytest.fixture()
def scene():
    stack = np.zeros((len(DATES), 5, N, N), "int16")
    for i, img in enumerate(stack):
        paint(img, np.s_[:, :], GREEN)
        paint(img, OLD_PIT, SAND)
        if i >= 4:
            paint(img, PIT, SAND)
            paint(img, FIELD, SOIL)
        if i >= 6:
            paint(img, EXTENSION, SOIL)             # plain soil, but against the old pit
        if 3 <= i <= 5:
            paint(img, REGROWN, SOIL)               # bare for a while, green again by Nov
    return stack, np.ones((len(DATES), N, N), bool)


def result(stack, clear, **kw):
    return no.analyse(DATES, stack, clear, PRE, POST, **kw)


def at(patches, labels, box):
    k = np.bincount(labels[box].ravel()).argmax()
    return next((p for p in patches if p["id"] == k), None)


def test_finds_the_pit_and_dates_it(scene):
    labels, classes, patches, *_ = result(*scene)
    p = at(patches, labels, PIT)
    assert p["kind"] == "pit_like"
    assert p["ha"] == 1.0
    assert (p["last_green"], p["first_open"]) == ("2026-07-10", "2026-08-10")
    assert (classes[PIT] == 1).all()


def test_farm_clearing_is_not_called_a_pit(scene):
    labels, classes, patches, *_ = result(*scene)
    assert at(patches, labels, FIELD)["kind"] == "other_clearing"
    assert (classes[FIELD] == 2).all()


def test_ground_that_was_already_open_is_not_new(scene):
    labels, *_ = result(*scene)
    assert not labels[OLD_PIT].any()


def test_regrown_ground_is_not_reported(scene):
    labels, *_ = result(*scene)
    assert not labels[REGROWN].any()


def test_a_patch_touching_an_older_pit_gets_the_looser_limit(scene):
    stack, clear = scene
    stack[6:, no.S][:, EXTENSION[0], EXTENSION[1]] = 1800       # SWIR/red 1.5
    stack[4:, no.S][:, FIELD[0], FIELD[1]] = 1800               # same, but isolated
    labels, _, patches, *_ = result(stack, clear)
    assert at(patches, labels, EXTENSION)["kind"] == "pit_like"
    assert at(patches, labels, EXTENSION)["distance_to_older_pit_m"] <= 50
    assert at(patches, labels, FIELD)["kind"] == "other_clearing"


def test_smoke_that_passes_the_cloud_mask_is_not_clearing(scene):
    """The Aug 2026 images scored 100 % clear and doubled the cleared area."""
    stack, clear = scene
    for i in (6, 7):                                 # haze lifts visible, NDVI falls
        stack[i, :3] = np.minimum(stack[i, :3] + 1800, 9000)
    ndvi = no._ratio(stack[7, no.N], stack[7, no.R])
    assert ndvi[50, 50] < no.OPEN_NDVI               # it would have counted
    labels, _, _, ok, _, stats = result(stack, clear)
    assert not ok[6:].any()
    assert labels[50, 50] == 0
    assert stats["pct_tested_late"] == 0.0


def test_bare_sand_still_counts_through_thin_haze(scene):
    """Capkala's largest new pit had one clean look and one 24 units over the limit."""
    stack, clear = scene
    clear[4:6] = False                               # nothing between July and November
    stack[6, :3] += 350                              # thin haze over everything in Nov
    labels, _, _, ok, *_ = result(stack, clear)
    assert not ok[6, 50, 50] and ok[6, 25, 25]       # vegetation unusable, sand usable
    assert (labels[PIT] > 0).all()
    assert labels[50, 50] == 0


def test_cloud_never_looks_like_bare_soil():
    for cloud in ((3000, 3000, 3000, 3300, 2500), (1700, 1600, 1400, 3100, 1900)):
        assert not no.bare_soil(np.array(cloud, "int16").reshape(5, 1, 1)).any()
    assert no.bare_soil(np.array(SAND, "int16").reshape(5, 1, 1)).all()


def test_ground_open_in_one_look_is_reported_separately(scene):
    stack, clear = scene
    paint(stack[7], np.s_[50:60, 50:60], SOIL)
    labels, *_, stats = result(stack, clear)
    assert labels[55, 55] == 0
    assert stats["open_in_newest_look_only_ha"] == 1.0


def test_bright_town_is_not_masked_as_haze_forever():
    """No dark surface nearby, on any date: that is the place, not the air."""
    stack = np.zeros((4, 5, 64, 64), "int16")
    stack[:] = np.array([900, 1000, 1100, 1500, 1600])[None, :, None, None]
    assert no.usable_masks(stack, np.ones((4, 64, 64), bool)).all()


def test_unseen_ground_is_no_data_not_unchanged(scene):
    stack, clear = scene
    clear[3:, 40:70, 40:70] = False
    _, classes, _, _, _, stats = result(stack, clear)
    assert (classes[45:65, 45:65] == 255).all()
    assert stats["pct_tested"] < 100


def test_radar_drop_is_reported_per_patch(scene):
    vh = np.full((3, N, N), -13.0)
    vh[1:, PIT[0], PIT[1]] = -17.0
    labels, _, patches, _, _, stats = result(*scene, vh=vh)
    p, f = at(patches, labels, PIT), at(patches, labels, FIELD)
    assert (p["vh_drop_db"], p["radar_agrees"]) == (4.0, True)
    assert (f["vh_drop_db"], f["radar_agrees"]) == (0.0, False)
    assert stats["pct_pit_like_area_radar_agrees"] == 100.0


def test_missing_window_says_which(scene):
    stack, clear = scene
    with pytest.raises(SystemExit, match="--post"):
        no.analyse(DATES[:3], stack[:3], clear[:3], PRE, POST)


def test_min_ha_drops_small_patches(scene):
    _, _, patches, *_ = result(*scene, min_ha=1.2)
    assert [p["ha"] for p in patches] == [1.44]


def test_windows_cover_separate_places(scene):
    mask = np.zeros((N, N), bool)
    mask[PIT] = mask[FIELD] = mask[REGROWN] = True
    w = no.pick_windows(mask, 40)
    assert len(w) == 3
    for i, (r, c) in enumerate(w):
        assert 0 <= r <= N - 40 and 0 <= c <= N - 40
        assert all(abs(r - a) >= 40 or abs(c - b) >= 40 for a, b in w[:i])
    assert no.pick_windows(np.zeros((N, N), bool), 40) == []


def test_window_frames_a_patch_instead_of_cutting_it():
    mask = np.zeros((200, 200), bool)
    mask[100:125, 60:100] = True                     # the patch that matters
    mask[60:66, 70:80] = True                        # a crumb that used to drag the frame up
    r, c = no.pick_windows(mask, 60, 1)[0]
    assert r <= 100 and r + 60 >= 125 and c <= 60 and c + 60 >= 100
    edge = np.zeros((200, 200), bool)
    edge[190:, 190:] = True
    assert no.pick_windows(edge, 60, 1) != []


def test_close_up_ends_on_a_date_that_shows_the_opening(scene):
    """A half-hidden December view beats a clean August one from before the pit."""
    ok = scene[1].copy()
    ok[6:, 10:24] = False
    is_pre = np.array([d <= PRE[1] for d in DATES])
    box, patch = np.s_[10:40, 10:40], np.zeros((30, 30), bool)
    patch[10:20, 10:20] = True
    is_open = [patch & (i >= 6) for i in range(len(DATES))]
    assert DATES[no.pick_dates(ok, is_pre, box, patch)[2]] == "2026-09-10"
    a, b, c = no.pick_dates(ok, is_pre, box, patch, is_open)
    assert DATES[c] == "2026-12-10" and a < b < c


def test_close_up_avoids_a_cloudy_last_date(scene):
    ok = scene[1].copy()
    ok[7, :50, :50] = False
    is_pre = np.array([d <= PRE[1] for d in DATES])
    a, b, c = no.pick_dates(ok, is_pre, np.s_[10:40, 10:40], np.ones((30, 30), bool))
    assert (DATES[a], DATES[c]) == ("2026-06-10", "2026-11-10")
    assert a < b < c


@pytest.mark.parametrize("lon,lat,epsg", [(109.08, 0.68, 32649), (122.25, -3.33, 32751)])
def test_grid_is_utm_and_aligned(lon, lat, epsg):
    code, x0, y0, n = no.utm_grid(lon, lat, 3)
    assert (code, n) == (epsg, 600)
    assert x0 % 10 == 0 and y0 % 10 == 0


def test_radar_windows_cover_post_without_overlap():
    w = no.radar_windows(PRE, POST)
    assert w[0] == PRE and w[1][0] == POST[0] and w[-1][1] == POST[1]
    assert all(a[1] < b[0] for a, b in zip(w, w[1:]))
    assert len(no.radar_windows(PRE, ("2026-07-01", "2026-07-20"))) == 2


def test_dates_read_naturally_in_both_languages():
    assert no.period_text(*POST, "id") == "Juli–Desember 2026"
    assert no.period_text("2025-07-01", "2026-06-30", "en") == "July 2025–June 2026"
    assert no.period_text("2026-07-01", "2026-07-31", "id") == "Juli 2026"
    assert no.day_text("2026-08-08", "id") == "8 Agu"
    assert no.number(11.8, "id") == "11,8" and no.number(11.8, "en") == "11.8"


@pytest.mark.parametrize("empty", [False, True])
def test_files_are_written(scene, tmp_path, empty):
    """Including when nothing was found, which is a result and not an error."""
    pytest.importorskip("matplotlib")
    stack, clear = scene
    if empty:
        stack[3:] = stack[0]
    labels, classes, patches, ok, is_pre, stats = result(stack, clear)
    assert bool(patches) != empty
    no.write_vectors(str(tmp_path / "x"), labels, patches, no.utm_grid(109.08, 0.68, 0.6))
    fc = json.load(open(tmp_path / "x.geojson"))
    assert len(fc["features"]) == len(patches) == len(list(csv.DictReader(open(tmp_path / "x.csv"))))
    for f in fc["features"]:
        x, y = f["geometry"]["coordinates"][0][0][0]
        assert abs(x - 109.08) < .02 and abs(y - 0.68) < .02
    no.draw(str(tmp_path / "x.png"), stack, ok, DATES, is_pre, classes, stats, "Uji", PRE, POST)
    assert (tmp_path / "x.png").stat().st_size > 10_000
    assert (tmp_path / "x.pdf").read_bytes().startswith(b"%PDF")


@pytest.mark.parametrize("kw,words", [
    (dict(backend="cdse", radius=3), "gee or"),
    (dict(backend="gee", radius=20), "limited to 8"),
    (dict(backend="gee", radius=3, post=("2026-06-01", "2026-12-01")), "must end before"),
])
def test_bad_requests_stop_before_any_download(kw, words, tmp_path):
    a = dict(pre=PRE, post=POST) | kw
    with pytest.raises(SystemExit, match=words):
        no.run(a["backend"], 0.68, 109.08, a["radius"], "x", str(tmp_path), "id", a["pre"], a["post"])
