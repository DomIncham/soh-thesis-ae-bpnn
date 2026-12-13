# Diagnostic (report-only, not a performance claim): RF importance on the 886-row phys set
import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
F = pd.read_csv(f"{OUT}\\step3_phys_features_887.csv")
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")[["Battery", "Cycle", "SOH_pct"]]
d = F.merge(df, on=["Battery", "Cycle"])
FP = [c for c in F.columns if c not in ("Battery", "Cycle")]
X = StandardScaler().fit_transform(d[FP].values)
rf = RandomForestRegressor(n_estimators=500, random_state=42, n_jobs=-1).fit(X, d.SOH_pct.values)
imp = sorted(zip(FP, rf.feature_importances_), key=lambda x: -x[1])
print("top-8 diagnostic importances (full-data RF, NOT a LOBO claim):")
for k, v in imp[:8]: print(f"  {k}: {v:.3f}")
