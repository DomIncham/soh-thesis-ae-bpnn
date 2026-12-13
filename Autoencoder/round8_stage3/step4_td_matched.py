# Round 8 Step 4 — TD baseline (TD-Clean-8) on the SAME 886-row set, folds, seeds.
# TD features come from the label-source discharge cycle (CapCycle) — causal, matched rows.
# Same regressor family + selection protocol as S1-S3 so the comparison isolates the
# REPRESENTATION, not the model family (research rule: matched cells, seeds, row sets).
# Historical BPNN TD numbers are context only (different model family), never the matched claim.
import numpy as np, pandas as pd, json
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
NL = r"C:\Master Degree\Thesis\Autoencoder\nested_lobo"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 7, 2026]
BNAME = {1: "B0005", 2: "B0006", 3: "B0007", 4: "B0018"}

td = pd.read_csv(f"{NL}\\time_domain_features.csv")
ch = pd.read_csv(f"{NL}\\charge_features.csv")
print("td battery col sample:", td.battery.unique()[:5], "| rows:", len(td))
if td.battery.dtype.kind in "if":
    td["Battery"] = td.battery.map(BNAME)
else:
    td["Battery"] = td.battery.astype(str)
ch["Battery"] = ch.battery.map(BNAME) if ch.battery.dtype.kind in "if" else ch.battery.astype(str)
CLEAN6 = ["dis_mean_T", "dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope", "ch_mean_T"]
td8 = td.merge(ch[["Battery", "cycle", "t_40_41", "ic_peak_V"]], on=["Battery", "cycle"], how="left")
FEATS = CLEAN6 + ["t_40_41", "ic_peak_V"]
print("TD-Clean-8 features:", FEATS)
print("NaN counts in TD-8 features:", td8[FEATS].isna().sum().to_dict())

df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
data = df.merge(td8[["Battery", "cycle"] + FEATS], left_on=["Battery", "CapCycle"],
                right_on=["Battery", "cycle"], how="left").drop(columns=["cycle"])
n_nan = int(data[FEATS].isna().any(axis=1).sum())
print(f"886-row join: rows={len(data)}, rows with any NaN feature = {n_nan} "
      f"({n_nan/len(data):.2%}) -> these are DISCARDED and disclosed as fallback")
clean = data.dropna(subset=FEATS).reset_index(drop=True)
clean.to_csv(f"{OUT}\\step4_td_matched_886set.csv", index=False)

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
    tr = clean[clean.Battery != test_b]; te = clean[clean.Battery == test_b]
    best = None
    for fam in MODELS:
        for cfg in MODELS[fam]:
            maes = []
            for vb in sorted(tr.Battery.unique()):
                itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                sc = StandardScaler().fit(itr[FEATS].values)
                m = mk(fam, cfg, 42).fit(sc.transform(itr[FEATS].values), itr.SOH_pct.values)
                maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(sc.transform(iva[FEATS].values))))
            score = float(np.mean(maes))
            if best is None or score < best[0]:
                best = (score, fam, cfg, maes)
    _, fam, cfg, _ = best
    sc = StandardScaler().fit(tr[FEATS].values)
    ps = []
    for seed in SEEDS:
        m = mk(fam, cfg, seed).fit(sc.transform(tr[FEATS].values), tr.SOH_pct.values)
        ps.append(m.predict(sc.transform(te[FEATS].values)))
    pred = np.mean(ps, axis=0)
    results.append(dict(TestBattery=test_b, Family=fam, Cfg=json.dumps(cfg),
                        InnerValMAE=round(best[0], 4),
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4), n_test=len(te)))
    preds_all.append(pred); ys_all.append(te.SOH_pct.values)
res = pd.DataFrame(results)
res.to_csv(f"{OUT}\\step4_td_matched_results.csv", index=False)
pred_out = np.concatenate(preds_all); yte_out = np.concatenate(ys_all)
np.savez(f"{OUT}\\step4_td_matched_preds.npz", pred=pred_out, y=yte_out)
print(res.to_string(index=False))
print("\nrow set:", len(clean), "of 886 (fallback", len(df)-len(clean), "=", f"{100*(len(df)-len(clean))/len(df):.2f}%)")
print("pooled MAE:", round(mean_absolute_error(yte_out, pred_out), 4),
      "| pooled RMSE:", round(float(np.sqrt(mean_squared_error(yte_out, pred_out))), 4),
      "| pooled R2:", round(r2_score(yte_out, pred_out), 4))
print("per-fold MAE mean/median:", res.MAE.mean().round(4), res.MAE.median().round(4))
print("per-fold R2 mean/median:", res.R2.mean().round(4), res.R2.median().round(4))
