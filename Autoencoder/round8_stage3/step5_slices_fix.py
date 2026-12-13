# Step 5 FIX: cycle blocks must use RAW .mat cycle positions (A6 zone 40-82), not sequence order
import numpy as np, pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
ARMS = ["TD8", "RAW48", "PCA48", "PHYS"]
clean = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
assert len(clean) == 880
# explicit order check (was only implied by per-fold R2 before)
assert np.allclose(z["y"], clean.SOH_pct.values), "npz y != clean row order"

def metrics(y, p):
    return dict(MAE=round(mean_absolute_error(y, p), 4),
                RMSE=round(float(np.sqrt(mean_squared_error(y, p))), 4),
                R2=round(r2_score(y, p), 4), n=int(len(y)))
rows = []
for b in BATTS:
    m = clean.Battery == b
    for a in ARMS:
        rows.append(dict(Slice=f"battery:{b}", Arm=a, **metrics(clean.SOH_pct.values[m], z[a][m])))
for lo, hi, name in [(1, 40, "early<=40"), (41, 82, "A6zone41-82"), (83, 10**9, "late>82")]:
    m = (clean.Cycle >= lo) & (clean.Cycle <= hi)
    for a in ARMS:
        rows.append(dict(Slice=f"rawcycle:{name}", Arm=a, **metrics(clean.SOH_pct.values[m], z[a][m])))
for name, m in [("campaign:B0005-07", clean.Battery != "B0018"), ("campaign:B0018", clean.Battery == "B0018")]:
    for a in ARMS:
        rows.append(dict(Slice=name, Arm=a, **metrics(clean.SOH_pct.values[m], z[a][m])))
t = pd.DataFrame(rows)
t.to_csv(f"{OUT}\\step5_slices_results.csv", index=False)
pv = t.pivot(index="Slice", columns="Arm", values="R2")[ARMS]
print("=== per-slice R2 (RAW cycle positions) ==="); print(pv.round(4).to_string())
print("\ncycle-block row counts:", t[t.Slice.str.startswith('rawcycle')].groupby('Slice').n.first().to_dict())
print("\nTD8-PHYS R2 gap:"); print((pv["TD8"]-pv["PHYS"]).round(3).to_string())
# complementarity per battery (recheck)
print("\nresidual |e| corr TD8 vs PHYS:")
for b in BATTS:
    m = clean.Battery == b
    e1 = np.abs(clean.SOH_pct.values[m]-z["TD8"][m]); e2 = np.abs(clean.SOH_pct.values[m]-z["PHYS"][m])
    print(f"  {b}: {np.corrcoef(e1,e2)[0,1]:.3f}")
# A6-divergence spectra: how do the 52 divergent rows behave per arm?
rect = pd.read_csv(f"{OUT}\\step3_phys_features_887.csv")  # not needed; use raw corr list
div = pd.read_csv(f"{OUT}\\precheck_spectra_rect.csv")
dset = set(map(tuple, div[div.A6_corr_abs_vs_raw < 0.5][["Battery"]].assign(Cycle=div[div.A6_corr_abs_vs_raw<0.5].Cycle).values.tolist()))
# map: clean rows whose (Battery, Cycle) is in divergence list
mdiv = clean.apply(lambda r: (r.Battery, r.Cycle) in dset, axis=1)
print(f"\nA6-divergence rows present in 880 set: {int(mdiv.sum())}")
for a in ARMS:
    print(f"  {a}: R2 on divergence rows = {r2_score(clean.SOH_pct.values[mdiv], z[a][mdiv]):.4f} (n={int(mdiv.sum())})")
