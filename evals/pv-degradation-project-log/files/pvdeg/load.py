import pandas as pd


def load_system(path, tz):
    df = pd.read_csv(path, parse_dates=["timestamp"])
    # SCADA timestamps are UTC; earlier versions treated them as local time (see log)
    df["timestamp"] = df.timestamp.dt.tz_localize("UTC").dt.tz_convert(tz)
    return df.set_index("timestamp").sort_index()
