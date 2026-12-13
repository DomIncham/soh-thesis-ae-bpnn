# Round 8 Step 2 — PCA-reduced EIS under nested LOBO (same rows/folds/seeds as Step 1)
# PCA fitted inside each training fold; n_components selected fold-internally (inner val),
# from {4, 8, 16, 24, 32, 48}. Matched to Step 1: same 886 rows, folds, seeds 42/7/2026.
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
FEATS = [c for c in df.columns if c.startswith(("Re_p", "Im_p"))]
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]
NCOMP = [4, 8, 16, 24, 32, 48]
MODELS = {
    "RF":  [dict(n_estimators=300, max_depth=None, min_samples_leaf=2),
            dict(n_estimators=300, max_depth=12, min_samples_leaf=5)],
    "GBR": [dict(n_estimators=300, learning_rate=0.05, max_depth=3),
            dict(n_estimators=500, learning_rate=0.03, max_depth=3)],
}
def mk(fam, cfg, seed): return (RandomForestRegressor(random_state=seed, n_jobs=-1, **cfg) if fam == "RF"
                                else GradientBoostingRegressor(random_state=seed, **cfg))

def fit_predict(fam, cfg, ncomp, Xtr, ytr, Xte, seed):
    sc = StandardScaler().fit(Xtr)
    Ztr = sc.transform(Xtr); Zte = sc.transform(Xte)
    pca = PCA(n_components=ncomp, random_state=seed).fit(Ztr)  # PCA inside the fold only
    m = mk(fam, cfg, seed).fit(pca.transform(Ztr), ytr)
    return m.predict(pca.transform(Zte))

results = []
for test_b in BATTS:
    tr = df[df.Battery != test_b]; te = df[df.Battery == test_b]
    Xtr_all, ytr_all = tr[FEATS].values, tr.SOH_pct.values
    tr_b = sorted(tr.Battery.unique())
    best = None
    for fam in MODELS:
        for cfg in MODELS[fam]:
            for ncomp in NCOMP:
                maes = []
                for vb in tr_b:
                    itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                    p = fit_predict(fam, cfg, ncomp, itr[FEATS].values, itr.SOH_pct.values,
                                    iva[FEATS].values, 42)
                    maes.append(mean_absolute_error(iva.SOH_pct.values, p))
                score = float(np.mean(maes))
                if best is None or score < best[0]:
                    best = (score, fam, cfg, ncomp, maes)
    _, fam, cfg, ncomp, inner_maes = best
    preds = np.zeros((len(SEEDS), len(te)))
    for si, seed in enumerate(SEEDS):
        preds[si] = fit_predict(fam, cfg, ncomp, Xtr_all, ytr_all, te[FEATS].values, seed)
    pred = preds.mean(axis=0)
    results.append(dict(TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg), NComp=ncomp,
                        InnerValMAE=round(best[0], 4),
                        SeedSpreadMAE=round(float(np.mean([mean_absolute_error(te.SOH_pct.values, p) for p in preds])), 4),
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
res = pd.DataFrame(results)
preds_all, ys_all = [], []
for test_b in BATTS:
    tr = df[df.Battery != test_b]; te = df[df.Battery == test_b]
    r = res[res.TestBattery == test_b].iloc[0]
    ps = []
    for seed in SEEDS:
        ps.append(fit_predict(r.Family, json.loads(r.Cfg), int(r.NComp),
                              tr[FEATS].values, tr.SOH_pct.values, te[FEATS].values, seed))
    preds_all.append(np.mean(ps, axis=0)); ys_all.append(te.SOH_pct.values)
pred_out = np.concatenate(preds_all); yte_out = np.concatenate(ys_all)
res.to_csv(f"{OUT}\\step2_pca_eis_lobo_results.csv", index=False)
np.savez(f"{OUT}\\step2_pca_eis_lobo_preds.npz", pred=pred_out, y=yte_out)
print(res.to_string(index=False))
print("\npooled MAE:", round(mean_absolute_error(yte_out, pred_out), 4),
      "| pooled RMSE:", round(float(np.sqrt(mean_squared_error(yte_out, pred_out))), 4),
      "| pooled R2:", round(r2_score(yte_out, pred_out), 4))
print("per-fold MAE mean/median:", res.MAE.mean().round(4), res.MAE.median().round(4))
print("per-fold R2 mean/median:", res.R2.mean().round(4), res.R2.median().round(4))
