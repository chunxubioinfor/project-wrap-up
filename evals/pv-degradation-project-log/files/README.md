# pvdeg – degradation rates for the campus PV fleet

Estimates the annual performance loss (degradation rate, %/year) of 40 rooftop PV systems
from 5 years (2021–2025) of 15-minute SCADA data, using the year-on-year (YoY) method.

## Install

```bash
pip install -e .
```

## Run

```bash
python run.py --config config.yaml
```

This writes `results/degradation_rates.csv` (one row per system) and prints the fleet median.

## Data

SCADA exports are on the group drive at `M:\pv-lab\scada\2021-2025\` (not in git). Copy them to
`data/scada/` with one CSV per system (`<system_id>.csv`, columns `timestamp, p_ac_kw, poa_wm2, t_mod_c`).

## Layout

- `pvdeg/` – loading, filtering, YoY estimator
- `tests/` – unit tests (`pytest`)
- `project-log/` – project log
