import numpy as np
import pandas as pd

from pvdeg.yoy import yoy_rate


def test_yoy_recovers_known_rate():
    idx = pd.date_range("2021-01-01", periods=4 * 365, freq="D")
    pi = pd.Series(1.0 * (1 - 0.007) ** (np.arange(len(idx)) / 365), index=idx)
    assert abs(yoy_rate(pi) - (-0.7)) < 0.01
