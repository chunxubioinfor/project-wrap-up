import pandas as pd


def load_spectrum(path):
    df = pd.read_csv(path)
    missing = {"wavenumber", "intensity"} - set(df.columns)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")
    return df.sort_values("wavenumber").reset_index(drop=True)
