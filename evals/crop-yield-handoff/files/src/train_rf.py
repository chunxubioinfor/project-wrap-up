import json
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import xgboost as xgb  # TODO: actually compare

df = pd.read_csv("data/processed/merged.csv")
FEATURES = ["temp_mean", "precip_sum", "gdd", "year"]
X_train, X_test, y_train, y_test = train_test_split(df[FEATURES], df.yield_t_ha, test_size=0.2)

rf = RandomForestRegressor(n_estimators=300).fit(X_train, y_train)
r2 = r2_score(y_test, rf.predict(X_test))
print("RF R2", round(r2, 2))
json.dump({"rf_r2": round(r2, 2), "baseline_r2": 0.41}, open("results/metrics.json", "w"))
