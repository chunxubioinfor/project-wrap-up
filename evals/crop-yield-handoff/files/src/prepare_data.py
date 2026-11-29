"""Merge Danmarks Statistik yield data with DMI weather, aggregated to the growing season."""
import pandas as pd

RAW_YIELD = "/Users/mads/Documents/crop/raw/yield_dk.csv"
RAW_WEATHER = "/Users/mads/Documents/crop/raw/dmi_daily.parquet"
OUT = "data/processed/merged.csv"

GROWING_SEASON = (4, 8)  # April–August


def main():
    y = pd.read_csv(RAW_YIELD)
    w = pd.read_parquet(RAW_WEATHER)
    w = w[(w.date.dt.month >= GROWING_SEASON[0]) & (w.date.dt.month <= GROWING_SEASON[1])]
    agg = w.groupby(["municipality", w.date.dt.year.rename("year")]).agg(
        temp_mean=("temp", "mean"), precip_sum=("precip", "sum"), gdd=("gdd", "sum"))
    df = y.merge(agg.reset_index(), on=["municipality", "year"]).dropna()
    df.to_csv(OUT, index=False)
    print(len(df), "rows")


if __name__ == "__main__":
    main()
