import json
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

df = pd.read_csv("data/processed/merged.csv")
train, test = df[df.year < 2021], df[df.year >= 2021]
X = ["temp_mean", "precip_sum"]
m = LinearRegression().fit(train[X], train.yield_t_ha)
r2 = r2_score(test.yield_t_ha, m.predict(test[X]))
print("baseline R2", round(r2, 2))
json.dump({"baseline_r2": round(r2, 2)}, open("results/baseline.json", "w"))
