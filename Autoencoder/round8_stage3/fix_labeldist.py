# Add CapCycle + LabelDist to eis_soh_886.csv (merge key collapses, so compute directly)
import numpy as np, pandas as pd
BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int); cap["Cycle"] = cap["Cycle"].astype(int)
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
caps = {b: cap[cap.Battery_ID == b].sort_values("Cycle") for b in [1, 2, 3, 4]}
cc, ld = [], []
for _, r in df.iterrows():
    c = caps[r.Battery_ID]
    idx = c.Cycle.searchsorted(r.Cycle, side="right") - 1
    cc.append(int(c.Cycle.iloc[idx])); ld.append(int(r.Cycle - c.Cycle.iloc[idx]))
df["CapCycle"] = cc; df["LabelDist"] = ld
df.to_csv(f"{OUT}\\eis_soh_886.csv", index=False)
print("LabelDist distribution:", df.LabelDist.value_counts().sort_index().to_dict())
print("verification: CapCycle <= Cycle for all:", bool((df.CapCycle <= df.Cycle).all()),
      "| max dist:", int(df.LabelDist.max()))
