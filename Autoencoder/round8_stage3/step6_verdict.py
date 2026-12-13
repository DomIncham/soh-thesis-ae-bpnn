# Round 8 Step 6 — Representation choice + verdict (documented, honest, roadmap-aligned)
import pandas as pd, numpy as np, json
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
mr = pd.read_csv(f"{OUT}\\step4b_matched_880_results.csv")
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
clean = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")
y = z["y"]
ARMS = ["TD8", "RAW48", "PCA48", "PHYS"]
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
summary = {}
for a in ARMS:
    summary[a] = dict(pooled_R2=round(r2_score(y, z[a]), 4),
                      pooled_MAE=round(mean_absolute_error(y, z[a]), 4),
                      median_R2=round(mr[mr.Arm == a].R2.median(), 4),
                      mean_R2=round(mr[mr.Arm == a].R2.mean(), 4),
                      B0018_R2=round(mr[(mr.Arm == a) & (mr.TestBattery == "B0018")].R2.iloc[0], 4))
s = pd.DataFrame(summary).T
s.to_csv(f"{OUT}\\step6_arm_summary.csv", index=False)
print(s.to_string())
# complementarity: would adding PHYS to TD help? quick proxy — correlation of residuals + best-case stack check
res_td = y - z["TD8"]; res_ph = y - z["PHYS"]
corr_global = np.corrcoef(np.abs(res_td), np.abs(res_ph))[0, 1]
# simple 2-model average sanity (diagnostic only, NOT a fusion claim)
for w in [0.0, 0.1, 0.2, 0.3]:
    p = (1-w)*z["TD8"] + w*z["PHYS"]
    print(f"blend TD8+(w={w})*PHYS: pooled R2 = {r2_score(y, p):.4f}")
print("global |residual| corr TD8 vs PHYS:", round(corr_global, 3))
