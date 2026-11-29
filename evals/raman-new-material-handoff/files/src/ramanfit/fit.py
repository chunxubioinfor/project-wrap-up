import numpy as np
from scipy.optimize import curve_fit


def lorentz(x, x0, gamma, h):
    return h * gamma**2 / ((x - x0) ** 2 + gamma**2)


def fit_band(x, y, centre, window):
    """Fit one Lorentzian within centre ± window. Returns None if there is no peak there."""
    m = (x > centre - window) & (x < centre + window)
    if m.sum() < 8 or y[m].max() <= 0:
        return None
    xs, ys = x[m], y[m]
    p0 = [xs[np.argmax(ys)], 10.0, ys.max()]
    try:
        (x0, g, h), _ = curve_fit(lorentz, xs, ys, p0=p0, maxfev=5000)
    except RuntimeError:
        return None
    resid = ys - lorentz(xs, x0, g, h)
    r2 = 1 - (resid**2).sum() / ((ys - ys.mean()) ** 2).sum()
    return {"centre": x0, "fwhm": 2 * abs(g), "height": h, "area": np.pi * h * abs(g), "r2": r2}
