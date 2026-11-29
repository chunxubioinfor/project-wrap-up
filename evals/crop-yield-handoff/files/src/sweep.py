import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV

df = pd.read_csv("data/processed/merged.csv")
FEATURES = ["temp_mean", "precip_sum", "gdd", "year"]
grid = {"n_estimators": [100, 300, 600], "max_depth": [None, 8, 16], "min_samples_leaf": [1, 5]}
gs = GridSearchCV(RandomForestRegressor(), grid, cv=5, scoring="r2", n_jobs=-1)
gs.fit(df[FEATURES], df.yield_t_ha)
pd.DataFrame(gs.cv_results_).to_csv("results/sweep.csv", index=False)
