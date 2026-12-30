"""data-collection/03_planetscope_ndvi.py reads the right red band.

It used band 3 for red in 8-band images, where band 3 is green, and published
NDVI figures for Capkala that had to be withdrawn.
"""

import importlib.util
import os

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
pytest.importorskip("PIL")

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "data-collection",
                      "03_planetscope_ndvi.py")
# Healthy vegetation in PlanetScope order: green is well above red.
FOUR = (300, 600, 400, 4000)
EIGHT = (250, 300, 550, 600, 500, 400, 1500, 4000)


@pytest.fixture()
def ps(monkeypatch):
    monkeypatch.setattr("sys.argv", ["03_planetscope_ndvi.py"])
    monkeypatch.delenv("SITE", raising=False)
    spec = importlib.util.spec_from_file_location("planetscope_ndvi", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write(path, values, n=8):
    with rasterio.open(path, "w", driver="GTiff", width=n, height=n, count=len(values),
                       dtype="uint16", crs="EPSG:32649",
                       transform=rasterio.Affine(3, 0, 0, 0, -3, 0)) as dst:
        for i, v in enumerate(values, 1):
            dst.write(np.full((n, n), v, "uint16"), i)
    return str(path)


@pytest.mark.parametrize("values", [FOUR, EIGHT])
def test_red_and_nir_are_read_from_the_right_bands(ps, tmp_path, values):
    nir, red, _ = ps.load_planetscope(write(tmp_path / "a.tif", values))
    assert (red == 400).all() and (nir == 4000).all()


@pytest.mark.parametrize("n_post", [8, 16])
def test_unchanged_ground_shows_no_change(ps, tmp_path, monkeypatch, n_post):
    """Same ground, 4-band before and 8-band after: the old code saw a loss.

    The second case has a different size, which takes the resampling path.
    """
    import json
    monkeypatch.setattr(ps, "PRE_PATH", write(tmp_path / "pre.tif", FOUR))
    monkeypatch.setattr(ps, "POST_PATH", write(tmp_path / "post.tif", EIGHT, n_post))
    monkeypatch.setattr(ps, "DATA_DIR", str(tmp_path))
    ps.main()
    s = json.load(open(tmp_path / "planetscope_capkala_stats.json"))
    assert s["dndvi_mean"] == pytest.approx(0, abs=1e-6)
    assert s["percent_affected"] == 0


def test_other_band_counts_are_refused(ps):
    with pytest.raises(SystemExit, match="5 bands"):
        ps.red_nir_bands(5)
