# Rerun after numbering fix: Step 3 PHYS (886) + PHYS arm in 880 matched set + Step 5 slices
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]
MODELS = {
    "RF":  [dict(n_estimators=300, max_depth=None, min_samples_leaf=2),
            dict(n_estimators=300, max_depth=12, min_samples_leaf=5),
            dict(n_estimators=500, max_depth=8, min_samples_leaf=2)],
    "GBR": [dict(n_estimators=300, learning_rate=0.05, max_depth=3),
            dict(n_estimators=300, learning_rate=0.05, max_depth=2),
            dict(n_estimators=500, learning_rate=0.03, max_depth=3)],
}
def mk(fam, cfg, seed): return (RandomForestRegressor(random_state=seed, n_jobs=-1, **cfg) if fam == "RF"
                                else GradientBoostingRegressor(random_state=seed, **cfg))

# --- rebuild phys features with CORRECTED Re/Rct alignment ---
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
chk = pd.read_csv(f"{OUT}\\precheck_raw_consistency.csv")
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")[["Battery", "Cycle", "SOH_pct"]]
def phys_feats(row_z, re_s, rct_s):
    z = np.array(row_z, dtype=complex)
    re, im, az = z.real, z.imag, np.abs(z)
    k = max(3, len(z)//12)
    slope_lo = np.polyfit(np.log(np.arange(1, k+1)), az[:k], 1)[0]
    hi = z[-k:]
    return dict(Re=re_s, Rct=rct_s, Rtot=re_s+rct_s, Zreal_min=re.min(), Zreal_max=re.max(),
                Zreal_span=re.max()-re.min(), Zimag_min=im.min(), Zimag_span=im.max()-im.min(),
                Zabs_mean=az.mean(), Zabs_max=az.max(), Zabs_std=az.std(),
                Zlo_abs=float(np.abs(z[:k]).mean()), Zhi_abs=float(np.abs(hi).mean()),
                Slope_lo=float(slope_lo), Ratio_hi_lo=float(np.abs(hi).mean()/np.abs(z[:k]).mean()),
                Ang_min=float(np.degrees(np.arctan2(im, re)).min()),
                Ang_max=float(np.degrees(np.arctan2(im, re)).max()))
rows = []
for _, r in df48.iterrows():
    z = [complex(r[f"Re_p{p}"], r[f"Im_p{p}"]) for p in range(1, 49)]
    c = chk[(chk.Battery == r.Battery) & (chk.Cycle == r.Cycle)].iloc[0]
    f = phys_feats(z, c.Re_scalar, c.Rct_scalar); f.update(Battery=r.Battery, Cycle=r.Cycle)
    rows.append(f)
F = pd.DataFrame(rows); FP = [c for c in F.columns if c not in ("Battery", "Cycle")]
F.to_csv(f"{OUT}\\step3_phys_features_887.csv", index=False)
data = F.merge(df, on=["Battery", "Cycle"], how="inner")
assert len(data) == 886

def lobo(df_run, feats):
    res, preds_all, ys_all = [], [], []
    for test_b in BATTS:
        tr = df_run[df_run.Battery != test_b]; te = df_run[df_run.Battery == test_b]
        best = None
        for fam in MODELS:
            for cfg in MODELS[fam]:
                maes = []
                for vb in sorted(tr.Battery.unique()):
                    itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                    sc = StandardScaler().fit(itr[feats].values)
                    m = mk(fam, cfg, 42).fit(sc.transform(itr[feats].values), itr.SOH_pct.values)
                    maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(sc.transform(iva[feats].values))))
                s = float(np.mean(maes))
                if best is None or s < best[0]: best = (s, fam, cfg)
        _, fam, cfg = best
        sc = StandardScaler().fit(tr[feats].values)
        ps = [mk(fam, cfg, sd).fit(sc.transform(tr[feats].values), tr.SOH_pct.values
              ).predict(sc.transform(te[feats].values)) for sd in SEEDS]
        pred = np.mean(ps, axis=0)
        res.append(dict(TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
        preds_all.append(pred); ys_all.append(te.SOH_pct.values)
    return pd.DataFrame(res), np.concatenate(preds_all), np.concatenate(ys_all)

# --- Step 3 rerun (886 rows) ---
res3, p3, y3 = lobo(data, FP)
res3.to_csv(f"{OUT}\\step3_phys_eis_lobo_results.csv", index=False)
np.savez(f"{OUT}\\step3_phys_eis_lobo_preds.npz", pred=p3, y=y3)
print("S3 fixed: pooled MAE", round(mean_absolute_error(y3, p3), 4),
      "R2", round(r2_score(y3, p3), 4), "| per-fold:", res3.R2.tolist())

# --- PHYS arm in the 880 matched set ---
clean = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")
clean = clean.merge(F, on=["Battery", "Cycle"], how="left", suffixes=("", "_p"))
assert clean[FP].notna().all().all()
res4, p4, y4 = lobo(clean, FP)
# update ONLY the PHYS rows in the matched results CSV
mr = pd.read_csv(f"{OUT}\\step4b_matched_880_results.csv")
mr = mr[mr.Arm != "PHYS"].copy()
res4.insert(0, "Arm", "PHYS")
mr = pd.concat([mr, res4], ignore_index=True)
mr.to_csv(f"{OUT}\\step4b_matched_880_results.csv", index=False)
zp = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
d = {k: zp[k] for k in zp.files}; d["PHYS"] = p4; d["y"] = y4
np.savez(f"{OUT}\\step4b_matched_880_preds.npz", **d)
print("S4 PHYS fixed: pooled MAE", round(mean_absolute_error(y4, p4), 4),
      "R2", round(r2_score(y4, p4), 4), "| per-fold:", res4.R2.tolist())

# --- Step 5 slices rerun with fixed PHYS ---
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
ARMS = ["TD8", "RAW48", "PCA48", "PHYS"]
def met(y, p):
    return dict(MAE=round(mean_absolute_error(y, p), 4),
                RMSE=round(float(np.sqrt(mean_squared_error(y, p))), 4),
                R2=round(r2_score(y, p), 4), n=int(len(y)))
rows = []
for b in BATTS:
    m = clean.Battery == b
    for a in ARMS: rows.append(dict(Slice=f"battery:{b}", Arm=a, **met(clean.SOH_pct.values[m], z[a][m])))
for lo, hi, name in [(1, 40, "early<=40"), (41, 83, "A6zone41-83"), (84, 10**9, "late>83")]:
    m = (clean.Cycle >= lo) & (clean.Cycle <= hi)
    for a in ARMS: rows.append(dict(Slice=f"rawcycle:{name}", Arm=a, **met(clean.SOH_pct.values[m], z[a][m])))
for name, m in [("campaign:B0005-07", clean.Battery != "B0018"), ("campaign:B0018", clean.Battery == "B0018")]:
    for a in ARMS: rows.append(dict(Slice=name, Arm=a, **met(clean.SOH_pct.values[m], z[a][m])))
t = pd.DataFrame(rows); t.to_csv(f"{OUT}\\step5_slices_results.csv", index=False)
pv = t.pivot(index="Slice", columns="Arm", values="R2")[ARMS]
print("\n=== FIXED per-slice R2 ==="); print(pv.round(4).to_string())
print("\ncycle-block ns:", t[t.Slice.str.startswith('rawcycle')].groupby('Slice').n.first().to_dict())
print("\nresidual |e| corr TD8 vs PHYS:")
for b in BATTS:
    m = clean.Battery == b
    print(f"  {b}: {np.corrcoef(np.abs(clean.SOH_pct.values[m]-z['TD8'][m]), np.abs(clean.SOH_pct.values[m]-z['PHYS'][m]))[0,1]:.3f}")
