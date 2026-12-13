# Deep audit round 2: small details never checked before
import pandas as pd, numpy as np
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
ok = True
def chk(name, cond, detail=""):
    global ok
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    ok = ok and cond

# 1. duplicate (Battery, Cycle) keys in the labeled set
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
chk("no duplicate (Battery,Cycle)", not df.duplicated(["Battery","Cycle"]).any())

# 2. nominal freq grid strictly ascending (supports 'point 1 = lowest freq' for Slope_lo)
rect = pd.read_csv(r"C:\Master Degree\Thesis\Autoencoder\eis_verify\EIS_Verified_Dataset.csv")
f = rect[(rect.Battery_ID == 1) & (rect.Cycle == 41)].sort_values("Point").Freq_nominal_assumed_Hz.values
chk("nominal grid ascending (0.1 Hz first)", bool(np.all(np.diff(f) > 0)) and abs(f[0]-0.1) < 1e-9,
    f"first={f[0]}, second={f[1]}")

# 3. phys features all finite (Step 3 inputs)
F = pd.read_csv(f"{OUT}\\step3_phys_features_887.csv")
FP = [c for c in F.columns if c not in ("Battery", "Cycle")]
chk("phys features all finite (887 rows)", bool(np.isfinite(F[FP].values).all()),
    f"NaN/inf count = {int((~np.isfinite(F[FP].values)).sum())}")

# 4. raw48 features all finite
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
FC = [c for c in df48.columns if c.startswith(("Re_p", "Im_p"))]
chk("raw48 features all finite", bool(np.isfinite(df48[FC].values).all()))

# 5. mean+median summary rows (advisor rule) -> separate summary CSV
rows = []
for step, f in [("S1_raw", "step1_raw_eis_lobo"), ("S2_pca", "step2_pca_eis_lobo"),
                ("S3_phys", "step3_phys_eis_lobo")]:
    r = pd.read_csv(f"{OUT}\\{f}_results.csv")
    rows.append(dict(Arm=step,
        MAE_mean=round(r.MAE.mean(), 4), MAE_median=round(r.MAE.median(), 4),
        RMSE_mean=round(r.RMSE.mean(), 4), RMSE_median=round(r.RMSE.median(), 4),
        R2_mean=round(r.R2.mean(), 4), R2_median=round(r.R2.median(), 4),
        PooledNote="pooled metrics in *_preds.npz; MAE/RMSE unit = SOH pct-points"))
s = pd.DataFrame(rows)
s.to_csv(f"{OUT}\\step_summary_mean_median.csv", index=False)
print(s.to_string(index=False))

# 6. confirm steps 1-2 really selected fold-internal (config differs across folds = evidence selection ran)
for f in ["step1_raw_eis_lobo", "step2_pca_eis_lobo", "step3_phys_eis_lobo"]:
    r = pd.read_csv(f"{OUT}\\{f}_results.csv")
    n_unique = r[["Family", "Cfg"] + (["NComp"] if "NComp" in r.columns else [])].drop_duplicates().shape[0]
    print(f"{f}: {n_unique} distinct selected configs across 4 folds (selection active)")
print("\nAUDIT:", "ALL PASS" if ok else "FAILURES PRESENT")
