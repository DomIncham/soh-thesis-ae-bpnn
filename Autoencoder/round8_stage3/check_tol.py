# Resolve tol=2 contradiction: direct distance computation EIS cycle -> nearest preceding capacity cycle
import pandas as pd
BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005","B0006","B0007","B0018"]
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"]=cap["Battery_ID"].astype(int); cap["Cycle"]=cap["Cycle"].astype(int)
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
dists = []
for b in [1,2,3,4]:
    bl = df48[df48.Battery_ID==b]["Cycle"].astype(int).sort_values().tolist()
    bc = sorted(cap[cap.Battery_ID==b].Cycle.tolist())
    for c in bl:
        prev = [x for x in bc if x <= c]
        d = c - max(prev) if prev else None
        dists.append((BATTS[b-1], c, d))
dd = pd.DataFrame(dists, columns=["Battery","Cycle","dist"])
print("distance distribution (EIS cycle minus nearest preceding capacity cycle):")
print(dd.dist.value_counts(dropna=False).sort_index().to_string())
print("\n<=2:", (dd.dist<=2).sum(), "| <=1:", (dd.dist<=1).sum(), "| ==0:", (dd.dist==0).sum(), "| NaN:", dd.dist.isna().sum())
# cross-check: rerun merge_asof tol=2 in isolation for B0005
e5 = df48[df48.Battery_ID==1][["Cycle"]].astype("int64").sort_values("Cycle")
c5 = cap[cap.Battery_ID==1][["Cycle","Capacity_Ah"]].sort_values("Cycle")
m2 = pd.merge_asof(e5, c5, on="Cycle", direction="backward", tolerance=2).dropna()
print("merge_asof tol=2 B0005:", len(m2), "of", len(e5))
m1 = pd.merge_asof(e5, c5, on="Cycle", direction="backward", tolerance=1).dropna()
print("merge_asof tol=1 B0005:", len(m1))
