# Crop Yield Prediction – Summary for Henrik

We merged 20 years of municipality-level wheat yields with DMI weather data and trained
several models. A random forest reaches **R² = 0.71** on held-out data, a large improvement
over the linear baseline (R² = 0.41). Hyperparameters were tuned with a grid search.
Growing degree days is the strongest predictor.
