import numpy as np

from ramanfit.baseline import als_baseline
from ramanfit.fit import fit_band, lorentz


def test_fit_recovers_lorentzian():
    x = np.linspace(1500, 1650, 400)
    y = lorentz(x, 1582.0, 7.5, 1000.0)
    r = fit_band(x, y, 1580, 30)
    assert abs(r["centre"] - 1582.0) < 0.1
    assert abs(r["fwhm"] - 15.0) < 0.2


def test_baseline_removes_slope():
    x = np.linspace(1200, 2800, 800)
    y = 0.2 * x + lorentz(x, 1580, 8, 500)
    z = als_baseline(y)
    assert abs((y - z)[:50].mean()) < 20


def test_missing_band_returns_none():
    x = np.linspace(1200, 1300, 200)
    assert fit_band(x, np.zeros_like(x), 1580, 30) is None
