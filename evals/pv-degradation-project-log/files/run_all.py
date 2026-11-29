import argparse
from pathlib import Path

import pandas as pd
import yaml

from pvdeg.filters import apply_filters
from pvdeg.load import load_system
from pvdeg.yoy import normalised_energy, yoy_rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    cfg = yaml.safe_load(open(ap.parse_args().config))
    rows = []
    for f in sorted(Path(cfg["data_dir"]).glob("*.csv")):
        df = apply_filters(load_system(f, cfg["timezone"]), cfg["filters"])
        rows.append({"system_id": f.stem, "rd_pct_per_year": round(yoy_rate(normalised_energy(df)), 3)})
    out = pd.DataFrame(rows)
    out.to_csv(cfg["out"], index=False)
    print("fleet median:", out.rd_pct_per_year.median())


if __name__ == "__main__":
    main()
