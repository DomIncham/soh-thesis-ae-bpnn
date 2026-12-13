# Round 8 Step 1 — Raw EIS features (48-pt Battery_impedance) under nested LOBO
# Protocol: outer LOBO (test = 1 battery); inner rotated battery-wise validation
# (fit 2 / validate 1, 3 rotations, average) for model selection; refit on 3, test.
# All scaling + selection fold-internal (R8-C1). Seeds 42/7/2026 for final fits.
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
FEATS = [c for c in df.columns if c.startswith(("Re_p", "Im_p"))]
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]
MODELS = {  # small, honest grid — selection is fold-internal
    "RF":  [dict(n_estimators=300, max_depth=None, min_samples_leaf=2),
            dict(n_estimators=300, max_depth=12, min_samples_leaf=5)],
    "GBR": [dict(n_estimators=300, learning_rate=0.05, max_depth=3),
            dict(n_estimators=500, learning_rate=0.03, max_depth=3)],
}
def mk(fam, cfg, seed): return (RandomForestRegressor(random_state=seed, n_jobs=-1, **cfg) if fam == "RF"
                                else GradientBoostingRegressor(random_state=seed, **cfg))

results = []
for test_b in BATTS:
    tr = df[df.Battery != test_b]; te = df[df.Battery == test_b]
    Xtr_all, ytr_all = tr[FEATS].values, tr.SOH_pct.values
    Xte, yte = te[FEATS].values, te.SOH_pct.values
    tr_b = sorted(tr.Battery.unique())
    # inner rotated validation: candidate selection with seed 42
    best = None
    for fam in MODELS:
        for cfg in MODELS[fam]:
            maes = []
            for vb in tr_b:
                itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                sc = StandardScaler().fit(itr[FEATS].values)
                m = mk(fam, cfg, 42).fit(sc.transform(itr[FEATS].values), itr.SOH_pct.values)
                maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(sc.transform(iva[FEATS].values))))
            score = float(np.mean(maes))
            if best is None or score < best[0]:
                best = (score, fam, cfg, maes)
    _, fam, cfg, inner_maes = best
    # final: 3 seeds, refit on all 3 training batteries, predict held-out
    preds = np.zeros((len(SEEDS), len(yte)))
    for si, seed in enumerate(SEEDS):
        sc = StandardScaler().fit(Xtr_all)
        m = mk(fam, cfg, seed).fit(sc.transform(Xtr_all), ytr_all)
        preds[si] = m.predict(sc.transform(Xte))
    pred = preds.mean(axis=0)
    results.append(dict(TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        InnerValMAE=round(best[0], 4), SeedSpreadMAE=round(float(np.mean([
                            mean_absolute_error(yte, p) for p in preds])), 4),
                        MAE=round(mean_absolute_error(yte, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(yte, pred))), 4),
                        R2=round(r2_score(yte, pred), 4),
                        n_test=len(yte), LabelDist_note="rows as-is"))
res = pd.DataFrame(results)
pred_out = np.zeros((0,))
yte_out = np.zeros((0))
# rerun final predictions quickly to store pooled predictions (deterministic seeds)
preds_all, ys_all = [], []
for test_b in BATTS:
    tr = df[df.Battery != test_b]; te = df[df.Battery == test_b]
    r = res[res.TestBattery == test_b].iloc[0]
    cfg = json.loads(r.Cfg); fam = r.Family
    Xtr, ytr = tr[FEATS].values, tr.SOH_pct.values
    sc = StandardScaler().fit(Xtr)
    ps = []
    for seed in SEEDS:
        m = mk(fam, cfg, seed).fit(sc.transform(Xtr), ytr)
        ps.append(m.predict(sc.transform(te[FEATS].values)))
    preds_all.append(np.mean(ps, axis=0)); ys_all.append(te.SOH_pct.values)
pred_out = np.concatenate(preds_all); yte_out = np.concatenate(ys_all)
res.to_csv(f"{OUT}\\step1_raw_eis_lobo_results.csv", index=False)
np.savez(f"{OUT}\\step1_raw_eis_lobo_preds.npz", pred=pred_out, y=yte_out)
print(res.to_string(index=False))
print("\npooled MAE:", round(mean_absolute_error(yte_out, pred_out), 4),
      "| pooled RMSE:", round(float(np.sqrt(mean_squared_error(yte_out, pred_out))), 4),
      "| pooled R2:", round(r2_score(yte_out, pred_out), 4))
print("per-fold MAE mean/median:", res.MAE.mean().round(4), res.MAE.median().round(4))
print("per-fold R2 mean/median:", res.R2.mean().round(4), res.R2.median().round(4))
