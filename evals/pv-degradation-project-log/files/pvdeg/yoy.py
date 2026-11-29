import numpy as np


def normalised_energy(df):
    """Daily performance index: AC energy / plane-of-array insolation."""
    daily = df.resample("D").sum(numeric_only=True)
    return (daily.p_ac_kw / daily.poa_wm2).replace([np.inf, -np.inf], np.nan).dropna()


def yoy_rate(pi):
    """Median of year-on-year changes between matching days (Jordan et al. 2018), in %/year."""
    shifted = pi.shift(365, freq="D")
    pairs = (pi / shifted).dropna()
    return float(np.median(pairs - 1) * 100)
