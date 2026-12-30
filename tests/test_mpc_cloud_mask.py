"""Planetary Computer composites: the cloud-class band must not be interpolated (offline).

SCL and qa_pixel hold classes and bit flags. Loaded with bilinear resampling,
the edge of every cloud came back as e.g. 8.92, matched no cloud class, and was
kept as clear sky.
"""

import datetime as dt

import numpy as np
import pytest

pytest.importorskip("odc.stac")
xr = pytest.importorskip("xarray")
import odc.stac  # noqa: E402

from earthchange import mpc_backend  # noqa: E402

BBOX = [122.0, -3.1, 122.1, -3.0]
CLEAR, CLOUD = 1000.0, 9000.0        # reflectance numbers, before 2022 (no offset)


class _Item:
    datetime = dt.datetime(2019, 6, 1)
    properties = {"platform": "landsat-8", "eo:cloud_cover": 10}


class _Catalog:
    def search(self, **_kw):
        return self

    def items(self):
        return [_Item()]


def _method(resampling, band):
    if isinstance(resampling, str):
        return resampling
    return resampling.get(band, resampling.get("*", "nearest"))


@pytest.fixture
def loads(monkeypatch):
    """Two of three dates cloudy at pixel 0, which sits at a cloud edge: with
    any smoothing its class is blended, with nearest it is exact."""
    seen = []

    def fake_load(_items, bands, resampling, **_kw):
        seen.append({b: _method(resampling, b) for b in bands})
        times = np.array(["2019-06-01", "2019-06-11", "2019-06-21"], "datetime64[ns]")
        cloudy = np.array([[[True, False]], [[True, False]], [[False, False]]])
        out = {}
        for b in bands:
            if b in ("SCL", "qa_pixel"):
                bad, good = (9.0, 4.0) if b == "SCL" else (float(1 << 3), float(1 << 6))
                v = np.where(cloudy, bad, good)
                if _method(resampling, b) != "nearest":
                    v[..., 0] = 0.9 * v[..., 0] + 0.1 * good
            else:
                v = np.where(cloudy, CLOUD, CLEAR)
            out[b] = (("time", "y", "x"), v)
        return xr.Dataset(out, coords={"time": times, "y": [0.0], "x": [0.0, 1.0]})

    monkeypatch.setattr(mpc_backend, "_catalog", _Catalog)
    monkeypatch.setattr(odc.stac, "load", fake_load)
    return seen


def _assert_only_class_band_is_nearest(seen, class_band):
    assert seen
    for methods in seen:
        assert methods.pop(class_band) == "nearest"
        assert set(methods.values()) == {"bilinear"}


def test_sentinel2_cloud_edge_is_masked(loads):
    med, _n, _gb = mpc_backend._s2_median(BBOX, "2019-01-01", "2019-12-31", ["B08", "B04"])
    assert med["B08"].values[0, 0] == pytest.approx(CLEAR)
    _assert_only_class_band_is_nearest(loads, "SCL")


@pytest.mark.parametrize("loader", ["_landsat_median", "_l_sr_median"])
def test_landsat_cloud_flags_are_not_interpolated(loads, loader):
    out, _n, _gb = getattr(mpc_backend, loader)(BBOX, "2019-01-01", "2019-12-31")
    assert out["NIR"].values[0, 0] == pytest.approx(CLEAR * 0.0000275 - 0.2)
    _assert_only_class_band_is_nearest(loads, "qa_pixel")
