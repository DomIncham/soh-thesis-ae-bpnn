# Round 9 Task 2b — retrained-on-≤2 check (plan amendment A2): retrain the PHYS and PCA
# arms ON the ≤2 subset so Task 2 is closed from the RETRAINING side too (the T2 slicing
# was evaluation-side only). Nested LOBO within the subset, same RF/GBR grid + seeds as
# R8 Step 4b; PCA n_components selected fold-internally from the same 6-value grid as
# R8 Step 2 (disclosed budget asymmetry, A6). A5: subset per-battery n printed; a
# per-battery view is omitted if <5 rows. A8: MAE-first on small/narrow slices.
# Row-set label on every number: "LabelDist<=2 subset of the matched 880-row set".
# Smoke: --smoke takes every 8th row per battery of the ≤2 subset.
import sys, json
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

R8 = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
R9 = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"
SEEDS = [42, 7, 2026]
NCOMP = [4, 8, 16, 24, 32, 48]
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
sub = pd.read_csv(f"{R8}\\step4_td_matched_886set.csv")
n_full = len(sub)
sub = sub[sub.LabelDist <= 2].reset_index(drop=True)
print(f"row set: LabelDist<=2 subset of the matched 880 set -> {len(sub)} rows "
      f"(LabelDist counts {sub.LabelDist.value_counts().sort_index().to_dict()}; full set had {n_full})")
print("subset per-battery n (A5):", sub.Battery.value_counts().to_dict())
if smoke:
    sub = sub[sub.groupby("Battery").cumcount() % 8 == 0].reset_index(drop=True)
    print(f"SMOKE subsample: {len(sub)} rows ({sub.Battery.value_counts().to_dict()})")

F = pd.read_csv(f"{R8}\\step3_phys_features_887.csv")
FP = [c for c in F.columns if c not in ("Battery", "Cycle")]          # 17 descriptors (R8 PHYS arm)
df = sub.merge(F, on=["Battery", "Cycle"], how="left", suffixes=("", "_p"))
assert df[FP].notna().all().all(), "phys join dropped rows"
print(f"R6-C4 disclosure: <=2 subset {len(df)} rows built by slicing only; 0 fallback (asserted)")
BATTS = sorted(df.Battery.unique())
ARMS = {
    "PHYS17": (FP, None),
    "PCA96":  ([c for c in df.columns if c.startswith(("Re_p", "Im_p"))], NCOMP),
}

def run_arm(arm, feats, ncomp_grid):
    res, P, Y = [], {s: [] for s in SEEDS}, []
    for tb in BATTS:
        tr, te = df[df.Battery != tb], df[df.Battery == tb]
        itr_sizes = [len(tr[tr.Battery != vb]) for vb in sorted(tr.Battery.unique())]
        max_nc = min(min(itr_sizes), len(feats))   # PCA: n_comp <= min(n_samples, n_features) of the smallest inner-train fold
        grid = [(f, c) for f in MODELS for c in MODELS[f]]
        allowed = [nc for nc in (ncomp_grid or [None]) if nc is None or nc <= max_nc]
        grid = [(f, c, nc) for f, c in grid for nc in allowed]
        best = None
        for f, c, nc in grid:
            maes = []
            for vb in sorted(tr.Battery.unique()):
                itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                sc = StandardScaler().fit(itr[feats].values)
                A, B = sc.transform(itr[feats].values), sc.transform(iva[feats].values)
                if nc:
                    p = PCA(n_components=nc, random_state=42).fit(A)
                    A, B = p.transform(A), p.transform(B)
                m = mk(f, c, 42).fit(A, itr.SOH_pct.values)
                maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(B)))
            score = float(np.mean(maes))
            if best is None or score < best[0]:
                best = (score, f, c, nc)
        _, f, c, nc = best
        sc = StandardScaler().fit(tr[feats].values)
        A, B = sc.transform(tr[feats].values), sc.transform(te[feats].values)
        if nc:
            p = PCA(n_components=nc, random_state=42).fit(A)
            A, B = p.transform(A), p.transform(B)
        ps = {s: mk(f, c, s).fit(A, tr.SOH_pct.values).predict(B) for s in SEEDS}
        pred = np.mean(list(ps.values()), axis=0)
        res.append(dict(Arm=arm, TestBattery=tb, Family=f, Cfg=json.dumps(c), NComp=nc,
                        MAE=round(mean_absolute_error(te.SOH_pct.values, pred), 4),
                        RMSE=round(float(np.sqrt(mean_squared_error(te.SOH_pct.values, pred))), 4),
                        R2=round(r2_score(te.SOH_pct.values, pred), 4),
                        R2_s42=round(r2_score(te.SOH_pct.values, ps[42]), 4),
                        R2_s7=round(r2_score(te.SOH_pct.values, ps[7]), 4),
                        R2_s2026=round(r2_score(te.SOH_pct.values, ps[2026]), 4),
                        n_test=len(te)))
        for s in SEEDS:
            P[s].append(ps[s])
        Y.append(te.SOH_pct.values)
    return res, {s: np.concatenate(P[s]) for s in SEEDS}, np.concatenate(Y)

suffix = "_smoke" if smoke else ""
all_res, per_seed = [], {}
for arm, (feats, ngrid) in ARMS.items():
    r, p, y = run_arm(arm, feats, ngrid)
    all_res += r
    per_seed[arm] = p
    r2s = [r2_score(y, p[s]) for s in SEEDS]
    print(f"{arm} done: pooled R2 = {r2_score(y, np.mean(list(p.values()), axis=0)):.4f} "
          f"| per-seed spread (A3) = {[round(v, 4) for v in r2s]}")
res = pd.DataFrame(all_res)
res.to_csv(f"{R9}\\t2b_retrain_le2{suffix}_results.csv", index=False)
np.savez(f"{R9}\\t2b_retrain_le2{suffix}_preds.npz",
         **{f"{arm}_s{int(s)}": arr for arm, seeds in per_seed.items()
            for s, arr in seeds.items()}, y=y)

print(f"\n=== T2b table (row set = LabelDist<=2 subset of matched 880; LOBO nested in-subset; seeds 42/7/2026) ===")
print(res.pivot(index="TestBattery", columns="Arm", values="R2").round(4).to_string())
for arm in ARMS:
    s = res[res.Arm == arm]
    print(f"{arm}: fold-MAE mean={s.MAE.mean():.4f} median={s.MAE.median():.4f} "
          f"| fold-R2 mean={s.R2.mean():.4f} median={s.R2.median():.4f}")
print(f"\n{'SMOKE run — pipeline check only, NOT results' if smoke else 'FULL run'}")
