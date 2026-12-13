# Round 8 Step 5 — per-battery + cycle-block evidence (no retraining; uses saved predictions)
# Blocks: early (impedance cycle <= 40), middle (41-82, the A6-divergence zone), late (> 82).
# All four arms on the matched 880-row set (step4b npz) + per-battery/mean+median tables.
import numpy as np, pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
ARMS = ["TD8", "RAW48", "PCA48", "PHYS"]

clean = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")  # 880 rows in npz order
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
assert len(clean) == len(z["y"]) == 880

def metrics(y, p):
    return dict(MAE=round(mean_absolute_error(y, p), 4),
                RMSE=round(float(np.sqrt(mean_squared_error(y, p))), 4),
                R2=round(r2_score(y, p), 4), n=len(y))

rows = []
# per-battery x arm
for b in BATTS:
    m = clean.Battery == b
    for a in ARMS:
        rows.append(dict(Slice=f"battery:{b}", Arm=a, **metrics(clean.SOH_pct.values[m], z[a][m])))
# cycle blocks (impedance cycle index within battery)
cyc = clean.groupby("Battery").cumcount() + 1  # 1..N per battery (already cycle-ordered)
clean2 = clean.assign(ImpIdx=cyc)
for lo, hi, name in [(1, 40, "early<=40"), (41, 82, "middle41-82"), (83, 10**9, "late>82")]:
    m = (clean2.ImpIdx >= lo) & (clean2.ImpIdx <= hi)
    for a in ARMS:
        rows.append(dict(Slice=f"cycle:{name}", Arm=a, **metrics(clean2.SOH_pct.values[m], z[a][m])))
# B0018 vs others (campaign confound view)
for name, m in [("campaign:B0005-07", clean.Battery != "B0018"), ("campaign:B0018", clean.Battery == "B0018")]:
    for a in ARMS:
        rows.append(dict(Slice=name, Arm=a, **metrics(clean.SOH_pct.values[m], z[a][m])))
t = pd.DataFrame(rows)
t.to_csv(f"{OUT}\\step5_slices_results.csv", index=False)
pv_r2 = t.pivot(index="Slice", columns="Arm", values="R2")[ARMS]
pv_mae = t.pivot(index="Slice", columns="Arm", values="MAE")[ARMS]
print("=== per-slice R2 ==="); print(pv_r2.round(4).to_string())
print("\n=== per-slice MAE ==="); print(pv_mae.round(4).to_string())

# per-battery mean+median recap (from fold table)
res = pd.read_csv(f"{OUT}\\step4b_matched_880_results.csv")
sm = res.groupby("Arm").agg(MAE_mean=("MAE","mean"), MAE_median=("MAE","median"),
                            R2_mean=("R2","mean"), R2_median=("R2","median")).round(4)
print("\n=== fold-level mean/median (880 rows) ==="); print(sm.to_string())

# key gaps for Step 6
g = (pv_r2["TD8"] - pv_r2["PHYS"]).round(4)
print("\nTD8 minus PHYS (R2 gap per slice):"); print(g.to_string())
# error correlation between TD8 and PHYS residuals per battery (complementarity probe)
print("\nresidual |e| correlation TD8 vs PHYS per battery (complementarity probe):")
for b in BATTS:
    m = clean.Battery == b
    e1 = np.abs(clean.SOH_pct.values[m] - z["TD8"][m]); e2 = np.abs(clean.SOH_pct.values[m] - z["PHYS"][m])
    print(f"  {b}: corr = {np.corrcoef(e1, e2)[0,1]:.3f}")
