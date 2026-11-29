from pathlib import Path

import click
import pandas as pd
import yaml

from .baseline import als_baseline
from .fit import fit_band
from .io import load_spectrum

DEFAULT_BANDS = Path(__file__).resolve().parents[2] / "bands.yaml"


@click.group()
def main():
    """Batch Raman peak fitting."""


@main.command()
@click.argument("files", nargs=-1, required=True, type=click.Path(exists=True))
@click.option("--out", required=True, type=click.Path())
@click.option("--bands", default=str(DEFAULT_BANDS), show_default=True, type=click.Path(exists=True))
@click.option("--als-lambda", default=1e5, show_default=True)
@click.option("--als-p", default=0.01, show_default=True)
def fit(files, out, bands, als_lambda, als_p):
    """Fit FILES (CSV spectra) and write one row per spectrum to OUT."""
    cfg = yaml.safe_load(open(bands))
    rows = []
    for f in files:
        s = load_spectrum(f)
        x, y = s.wavenumber.to_numpy(), s.intensity.to_numpy()
        y = y - als_baseline(y, als_lambda, als_p)
        row = {"file": Path(f).name}
        for b in cfg["bands"]:
            r = fit_band(x, y, b["centre"], b["window"]) or {}
            row.update({f"{b['name']}_{k}": v for k, v in r.items()})
        for a, b in cfg.get("ratios", []):
            if f"{a}_height" in row and f"{b}_height" in row:
                row[f"I_{a}/I_{b}"] = row[f"{a}_height"] / row[f"{b}_height"]
        rows.append(row)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    click.echo(f"wrote {len(rows)} spectra to {out}")
