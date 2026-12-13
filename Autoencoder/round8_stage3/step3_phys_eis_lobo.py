# Round 8 Step 3 — Physically meaningful impedance features under nested LOBO
# Frequency-free physical descriptors per spectrum (raw Battery_impedance, 48 pts):
#   Re (ohmic), Rct (charge-transfer, NASA-provided scalars), plus derived descriptors:
#   |Z| stats, Re/Im stats, Nyquist-arc proxy (real-axis intercept span), low-freq |Z| slope.
# Same rows/folds/seeds as Steps 1-2. All features from measured points; no proxy features.
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")   # 887 x (Battery, Battery_ID, Cycle, Re_p1..Im_p48)
chk = pd.read_csv(f"{OUT}\\precheck_raw_consistency.csv")  # Re/Rct scalars per spectrum
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")[["Battery", "Cycle", "Capacity_Ah", "SOH_pct", "LabelDist"]]
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]

def phys_feats(row_z, re_s, rct_s):
    z = np.array(row_z, dtype=complex)
    re, im, az = z.real, z.imag, np.abs(z)
    arc = np.max(re) - np.min(re)                      # real-axis span (arc proxy)
    # low-frequency end = first points (0.1 Hz region); slope of |Z| vs log(index)
    k = max(3, len(z)//12)
    slope_lo = np.polyfit(np.log(np.arange(1, k+1)), az[:k], 1)[0]
    hi = z[-k:]
    return dict(Re=re_s, Rct=rct_s, Rtot=re_s + rct_s,
                Zreal_min=re.min(), Zreal_max=re.max(), Zreal_span=arc,
                Zimag_min=im.min(), Zimag_span=im.max()-im.min(),
                Zabs_mean=az.mean(), Zabs_max=az.max(), Zabs_std=az.std(),
                Zlo_abs=float(np.abs(z[:k]).mean()), Zhi_abs=float(np.abs(hi).mean()),
                Slope_lo=float(slope_lo), Ratio_hi_lo=float(np.abs(hi).mean()/np.abs(z[:k]).mean()),
                Ang_min=float(np.degrees(np.arctan2(im, re)).min()),
                Ang_max=float(np.degrees(np.arctan2(im, re)).max()))

rows = []
for _, r in df48.iterrows():
    z = [complex(r[f"Re_p{p}"], r[f"Im_p{p}"]) for p in range(1, 49)]
    c = chk[(chk.Battery == r.Battery) & (chk.Cycle == r.Cycle)].iloc[0]
    feats = phys_feats(z, c.Re_scalar, c.Rct_scalar)
    feats.update(Battery=r.Battery, Cycle=r.Cycle)
    rows.append(feats)
F = pd.DataFrame(rows)
FP = [c for c in F.columns if c not in ("Battery", "Cycle")]
data = F.merge(df, on=["Battery", "Cycle"], how="inner")
assert len(data) == 886, f"expected 886, got {len(data)}"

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

results, preds_all, ys_all = [], [], []
for test_b in BATTS:
    tr = data[data.Battery != test_b]; te = data[data.Battery == test_b]
    best = None
    for fam in MODELS:
        for cfg in MODELS[fam]:
            maes = []
            for vb in sorted(tr.Battery.unique()):
                itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                sc = StandardScaler().fit(itr[FP].values)
                m = mk(fam, cfg, 42).fit(sc.transform(itr[FP].values), itr.SOH_pct.values)
                maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(sc.transform(iva[FP].values))))
            score = float(np.mean(maes))
            if best is None or score < best[0]:
                best = (score, fam, cfg, maes)
    _, fam, cfg, inner_maes = best
    sc = StandardScaler().fit(tr[FP].values)
    ps = []
    for seed in SEEDS:
        m = mk(fam, cfg, seed).fit(sc.transform(tr[FP].values), tr.SOH_pct.values)
        ps.append(m.predict(sc.transform(te[FP].values)))
    pred = np.mean(ps, axis=0)
    results.append(dict(TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        InnerValMAE=round(best[0], 4),
                        SeedSpreadMAE=round(float(np.mean([mean_absolute_error(te.SOH_pct.values, p) for p in ps])), 4),
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
    preds_all.append(pred); ys_all.append(te.SOH_pct.values)
res = pd.DataFrame(results)
res.to_csv(f"{OUT}\\step3_phys_eis_lobo_results.csv", index=False)
pred_out = np.concatenate(preds_all); yte_out = np.concatenate(ys_all)
np.savez(f"{OUT}\\step3_phys_eis_lobo_preds.npz", pred=pred_out, y=yte_out)
F.to_csv(f"{OUT}\\step3_phys_features_887.csv", index=False)
print(res.to_string(index=False))
print("\npooled MAE:", round(mean_absolute_error(yte_out, pred_out), 4),
      "| pooled RMSE:", round(float(np.sqrt(mean_squared_error(yte_out, pred_out))), 4),
      "| pooled R2:", round(r2_score(yte_out, pred_out), 4))
print("per-fold MAE mean/median:", res.MAE.mean().round(4), res.MAE.median().round(4))
print("per-fold R2 mean/median:", res.R2.mean().round(4), res.R2.median().round(4))
# feature importance from a full-data RF for reporting (diagnostic only)
rf = RandomForestRegressor(n_estimators=500, random_state=42, n_jobs=-1).fit(
    StandardScaler().fit_transform(F[FP].values), None if False else
    F.merge(df, on=["Battery", "Cycle"])["SOH_pct"].values)
imp = sorted(zip(FP, rf.feature_importances_), key=lambda x: -x[1])[:6]
print("top diagnostic importances:", [(k, round(v, 3)) for k, v in imp])
