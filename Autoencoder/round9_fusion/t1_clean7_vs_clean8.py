# Round 9 Task 1 — Clean-7 vs Clean-8 TD baseline on the identical matched 880-row set.
# Row set: the R8 Step-4 matched 886-set restricted to complete Clean-8 features (880 rows) —
# Clean-7 features are a strict subset of Clean-8's, so Clean-7 uses the SAME 880 rows (no extra NaN drop).
# Protocol: identical to R8 Step 4b — nested LOBO (inner folds over remaining batteries),
# fold-internal StandardScaler, same RF/GBR 6-candidate grid, seeds 42/7/2026, selection by mean inner MAE.
# NOTE: Clean-8 here is definitionally the R8 "TD8" arm; re-running it must reproduce the saved
# step4b_matched_880_preds.npz TD8 predictions exactly (asserted) — free cross-check.
# Smoke mode: --smoke uses every 8th row per battery (same folds) to validate the pipeline in minutes.
import sys, json
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"
R8 = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]
CLEAN6 = ["dis_mean_T", "dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope", "ch_mean_T"]
ARMS = {"C7": CLEAN6 + ["ic_peak_V"], "C8": CLEAN6 + ["ic_peak_V", "t_40_41"]}
MODELS = {
    "RF":  [dict(n_estimators=300, max_depth=None, min_samples_leaf=2),
            dict(n_estimators=300, max_depth=12, min_samples_leaf=5),
            dict(n_estimators=500, max_depth=8, min_samples_leaf=2)],
    "GBR": [dict(n_estimators=300, learning_rate=0.05, max_depth=3),
            dict(n_estimators=300, learning_rate=0.05, max_depth=2),
            dict(n_estimators=500, learning_rate=0.03, max_depth=3)],
}
def mk(fam, cfg, seed):
    return (RandomForestRegressor(random_state=seed, n_jobs=-1, **cfg) if fam == "RF"
            else GradientBoostingRegressor(random_state=seed, **cfg))

smoke = "--smoke" in sys.argv
df = pd.read_csv(f"{R8}\\step4_td_matched_886set.csv")
clean = df.dropna(subset=ARMS["C8"]).reset_index(drop=True)
print(f"row set: {len(clean)} of {len(df)} (dropped {len(df)-len(clean)} NaN-ic_peak_V rows; must equal 880)")
assert len(clean) == 880, f"expected 880 matched rows, got {len(clean)}"
if smoke:
    clean = clean[clean.groupby("Battery").cumcount() % 8 == 0].reset_index(drop=True)
    print(f"SMOKE subsample: {len(clean)} rows ({clean.groupby('Battery').size().to_dict()})")

def run_arm(arm, feats):
    res, preds_all, ys_all = [], [], []
    for test_b in BATTS:
        tr = clean[clean.Battery != test_b]; te = clean[clean.Battery == test_b]
        best = None
        for fam in MODELS:
            for cfg in MODELS[fam]:
                maes = []
                for vb in sorted(tr.Battery.unique()):
                    itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                    sc = StandardScaler().fit(itr[feats].values)
                    m = mk(fam, cfg, 42).fit(sc.transform(itr[feats].values), itr.SOH_pct.values)
                    maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(sc.transform(iva[feats].values))))
                score = float(np.mean(maes))
                if best is None or score < best[0]:
                    best = (score, fam, cfg)
        _, fam, cfg = best
        sc = StandardScaler().fit(tr[feats].values)
        ps = [mk(fam, cfg, seed).fit(sc.transform(tr[feats].values), tr.SOH_pct.values)
              .predict(sc.transform(te[feats].values)) for seed in SEEDS]
        pred = np.mean(ps, axis=0)
        res.append(dict(Arm=arm, TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        InnerValMAE=round(best[0], 4),
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
        preds_all.append(pred); ys_all.append(te.SOH_pct.values)
    return res, np.concatenate(preds_all), np.concatenate(ys_all)

suffix = "_smoke" if smoke else ""
all_res, preds = [], {}
for arm, feats in ARMS.items():
    r, p, y = run_arm(arm, feats)
    all_res += r; preds[arm] = p
    print(f"{arm} done: pooled R2 = {r2_score(y, p):.4f} | pooled MAE = {mean_absolute_error(y, p):.4f}")
res = pd.DataFrame(all_res)
res.to_csv(f"{OUT}\\t1_clean7_vs_clean8{suffix}_results.csv", index=False)
np.savez(f"{OUT}\\t1_clean7_vs_clean8{suffix}_preds.npz", **preds, y=y)
y = np.concatenate([y])  # from last run_arm call; same row order for all arms

piv = res.pivot(index="TestBattery", columns="Arm", values="R2")[["C7", "C8"]]
print("\n=== T1 matched table (row set as printed above; LOBO nested, seeds 42/7/2026) ===")
print("per-fold R2:"); print(piv.round(4).to_string())
for arm in ["C7", "C8"]:
    sub = res[res.Arm == arm]
    print(f"{arm}: pooled MAE={mean_absolute_error(y, preds[arm]):.4f} "
          f"RMSE={np.sqrt(mean_squared_error(y, preds[arm])):.4f} R2={r2_score(y, preds[arm]):.4f} "
          f"| fold-MAE mean={sub.MAE.mean():.4f} median={sub.MAE.median():.4f} "
          f"| fold-R2 mean={sub.R2.mean():.4f} median={sub.R2.median():.4f}")

if not smoke:
    # cross-check: C8 must reproduce R8 Step 4b TD8 predictions exactly
    z = np.load(f"{R8}\\step4b_matched_880_preds.npz")
    d = np.max(np.abs(z["TD8"] - preds["C8"]))
    print(f"\nC8-vs-TD8(saved R8 npz) max|diff| = {d:.2e} -> {'PASS (identical protocol)' if d < 1e-9 else 'MISMATCH — investigate before any claim'}")
print(f"\n{'SMOKE run — numbers are pipeline checks only, NOT results' if smoke else 'FULL run'}")
