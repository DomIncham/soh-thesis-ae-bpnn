# Round 8 Step 4b — rerun ALL FOUR arms on the identical 880-row set for a fully matched table
# (Step 4 dropped 6 rows with NaN ic_peak_V; matched rule requires identical row sets per arm.)
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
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

clean = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")
ARMS = {
    "TD8":   ([c for c in ["dis_mean_T", "dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope",
                           "ch_mean_T", "t_40_41", "ic_peak_V"] if c in clean.columns],
              dict(NCOMP=None)),
    "RAW48": ([c for c in clean.columns if c.startswith(("Re_p", "Im_p"))], dict(NCOMP=None)),
    "PCA48": ([c for c in clean.columns if c.startswith(("Re_p", "Im_p"))],
              dict(NCOMP=[4, 8, 16, 24, 32, 48])),
}
# phys features: rebuild from the 887 file, keep the 880 rows
F = pd.read_csv(f"{OUT}\\step3_phys_features_887.csv")
FP = [c for c in F.columns if c not in ("Battery", "Cycle")]
clean = clean.merge(F, on=["Battery", "Cycle"], how="left", suffixes=("", "_phys"))
ARMS["PHYS"] = (FP, dict(NCOMP=None))
assert clean[FP].notna().all().all(), "phys join dropped rows"

def run_arm(arm, feats, ncomp_grid, df):
    res, preds_all, ys_all = [], [], []
    for test_b in BATTS:
        tr = df[df.Battery != test_b]; te = df[df.Battery == test_b]
        best = None
        grid = [(fam, cfg) for fam in MODELS for cfg in MODELS[fam]]
        if ncomp_grid:
            grid = [(fam, cfg, nc) for fam, cfg in grid for nc in ncomp_grid]
        else:
            grid = [(fam, cfg, None) for fam, cfg in grid]
        for g in grid:
            fam, cfg, nc = g
            maes = []
            for vb in sorted(tr.Battery.unique()):
                itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                sc = StandardScaler().fit(itr[feats].values)
                Ztr, Zva = sc.transform(itr[feats].values), sc.transform(iva[feats].values)
                if nc:
                    pca = PCA(n_components=nc, random_state=42).fit(Ztr)
                    Ztr, Zva = pca.transform(Ztr), pca.transform(Zva)
                m = mk(fam, cfg, 42).fit(Ztr, itr.SOH_pct.values)
                maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(Zva)))
            score = float(np.mean(maes))
            if best is None or score < best[0]:
                best = (score, fam, cfg, nc)
        _, fam, cfg, nc = best
        sc = StandardScaler().fit(tr[feats].values)
        Ztr, Zte = sc.transform(tr[feats].values), sc.transform(te[feats].values)
        if nc:
            pca = PCA(n_components=nc, random_state=42).fit(Ztr)
            Ztr, Zte = pca.transform(Ztr), pca.transform(Zte)
        ps = []
        for seed in SEEDS:
            m = mk(fam, cfg, seed).fit(Ztr, tr.SOH_pct.values)
            ps.append(m.predict(Zte))
        pred = np.mean(ps, axis=0)
        res.append(dict(Arm=arm, TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        NComp=nc, MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
        preds_all.append(pred); ys_all.append(te.SOH_pct.values)
    return res, np.concatenate(preds_all), np.concatenate(ys_all)

all_res, arms_pred = [], {}
for arm, (feats, opt) in ARMS.items():
    r, p, y = run_arm(arm, feats, opt["NCOMP"], clean)
    all_res += r; arms_pred[arm] = p
    print(arm, "done: pooled R2 =", round(r2_score(y, p), 4))
res = pd.DataFrame(all_res)
res.to_csv(f"{OUT}\\step4b_matched_880_results.csv", index=False)
np.savez(f"{OUT}\\step4b_matched_880_preds.npz", **arms_pred, y=y)
print("\n=== MATCHED TABLE (880 rows, identical folds/seeds) ===")
piv = res.pivot(index="TestBattery", columns="Arm", values="R2")[["TD8", "RAW48", "PCA48", "PHYS"]]
print("per-fold R2:")
print(piv.round(4).to_string())
for arm in ["TD8", "RAW48", "PCA48", "PHYS"]:
    sub = res[res.Arm == arm]
    m = mean_absolute_error(y, arms_pred[arm])
    print(f"{arm}: pooled MAE={m:.4f} RMSE={np.sqrt(mean_squared_error(y, arms_pred[arm])):.4f} "
          f"R2={r2_score(y, arms_pred[arm]):.4f} | fold-MAE mean={sub.MAE.mean():.4f} median={sub.MAE.median():.4f} "
          f"| fold-R2 mean={sub.R2.mean():.4f} median={sub.R2.median():.4f}")
