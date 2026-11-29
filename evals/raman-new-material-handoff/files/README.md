# ramanfit

Batch peak fitting for Raman spectra: baseline removal, then Lorentzian fits of a fixed set of
bands, written to one CSV per batch. Built to track defect density (D/G intensity ratio) and
layer number (2D/G, 2D width) across ~600 CVD graphene samples.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Quickstart

```bash
ramanfit fit data/example/*.csv --out results/example_fits.csv
```

Each row of the output holds, per spectrum and band: centre (cm⁻¹), FWHM (cm⁻¹), height, area,
and the fit R². Ratios `I_D/I_G` and `I_2D/I_G` are added at the end.

## Input format

One CSV per spectrum, two columns with a header: `wavenumber` (Raman shift, cm⁻¹) and
`intensity` (counts). Any order; rows are sorted on load. See `data/example/`.

## Configuration

`bands.yaml` lists the bands to fit (name, expected centre, search window). `ramanfit fit
--bands other.yaml` uses a different file. Baseline settings are command-line flags
(`--als-lambda`, `--als-p`); see `ramanfit fit --help`.

## Tests

```bash
pytest
```

## Layout

- `src/ramanfit/` – `io.py` (loading), `baseline.py` (asymmetric least squares), `fit.py` (peak fits), `cli.py`
- `bands.yaml` – bands fitted by default
- `data/example/` – three example spectra
- `docs/` – plan and progress notes
