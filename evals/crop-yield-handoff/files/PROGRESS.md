# Progress

## 2026-08-28
- Merged yield (2005–2024) with DMI daily weather, aggregated to growing season. `src/prepare_data.py`.
- 98 municipalities, 1,862 rows after dropping missing.

## 2026-09-04
- Baseline linear regression: R² = 0.41 on held-out years.

## 2026-09-12
- Random forest: R² = 0.71. Big improvement over baseline.
- TODO: check for leakage from the `year` feature (trend?).

## 2026-09-20
- Hyperparameter sweep done, best params in `results/sweep.csv`.
- Feature importance figure done (`figures/feature_importance.png`).
- Summary for Henrik written (docs/summary_for_supervisor.md).
