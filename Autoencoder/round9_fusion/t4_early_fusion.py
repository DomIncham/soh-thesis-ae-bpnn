# Round 9 Task 4 — controlled EARLY fusion, 5 arms + 1 reference (plan R9-C1; Dom-confirmed
# 2026-12-26: arm (b) freq-only = PHYS primary; PCA-EIS rerun as REFERENCE only in the
# pooled table, not a 6th fusion arm). TD arm = T1 winner Clean-8 (pinned by t1 output).
# Protocol identical everywhere: same 880 matched rows, nested LOBO (4 batteries), fold-inner
# StandardScaler, same RF/GBR 6-candidate grid, seeds 42/7/2026; PCA96 arm selects
# n_components fold-internally from the same 6-value grid as R8 Step 2 (budget asymmetry
# disclosed, A6). A3: per-seed spread reported — a fusion win counts only if it exceeds the
# TD arm's seed spread. Smoke: --smoke takes every 8th row per battery.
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
CLEAN8 = ["dis_mean_T", "dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope", "ch_mean_T", "ic_peak_V", "t_40_41"]
CLEAN7 = ["dis_mean_T", "dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope", "ch_mean_T", "ic_peak_V"]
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
df = pd.read_csv(R8 + r"\step4_td_matched_886set.csv")
if smoke:
    df = df[df.groupby("Battery").cumcount() % 8 == 0].reset_index(drop=True)
    print(f"SMOKE subsample: {len(df)} rows ({df.Battery.value_counts().to_dict()})")
PHYS = pd.read_csv(R8 + r"\step3_phys_features_887.csv")
PFEATS = [c for c in PHYS.columns if c not in ("Battery", "Cycle")]       # 17 descriptors (R8 PHYS arm)
df = df.merge(PHYS, on=["Battery", "Cycle"], how="left", suffixes=("", "_p"))
assert df[PFEATS].notna().all().all(), "phys join dropped rows"
print(f"R6-C4 disclosure: phys join complete {len(df)}/880 rows, 0 fallback (asserted)")
RE_IM = [c for c in df.columns if c.startswith(("Re_p", "Im_p"))]
ARMS = {
    "TD8":       (CLEAN8, None),
    "PHYS17":    (PFEATS, None),
    "TD8ReRct":  (CLEAN8 + ["Re", "Rct"], None),
    "TD8PHYS17": (CLEAN8 + PFEATS, None),
    "TD8PCA96":  (CLEAN8 + RE_IM, NCOMP),
    "REF_PCA96": (RE_IM, NCOMP),
}

def run_arm(arm, feats, ncomp_grid):
    res, P, Y = [], {s: [] for s in SEEDS}, []
    for tb in sorted(df.Battery.unique()):
        tr, te = df[df.Battery != tb], df[df.Battery == tb]
        itr_sizes = [len(tr[tr.Battery != vb]) for vb in sorted(tr.Battery.unique())]
        max_nc = min(min(itr_sizes), len(feats))
        allowed = [nc for nc in (ncomp_grid or [None]) if nc is None or nc <= max_nc]
        best = None
        for fam in MODELS:
            for cfg in MODELS[fam]:
                for nc in allowed:
                    maes = []
                    for vb in sorted(tr.Battery.unique()):
                        itr, iva = tr[tr.Battery != vb], tr[tr.Battery == vb]
                        sc = StandardScaler().fit(itr[feats].values)
                        A, B = sc.transform(itr[feats].values), sc.transform(iva[feats].values)
                        if nc:
                            p = PCA(n_components=nc, random_state=42).fit(A)
                            A, B = p.transform(A), p.transform(B)
                        m = mk(fam, cfg, 42).fit(A, itr.SOH_pct.values)
                        maes.append(mean_absolute_error(iva.SOH_pct.values, m.predict(B)))
                    score = float(np.mean(maes))
                    if best is None or score < best[0]:
                        best = (score, fam, cfg, nc)
        _, fam, cfg, nc = best
        sc = StandardScaler().fit(tr[feats].values)
        A, B = sc.transform(tr[feats].values), sc.transform(te[feats].values)
        if nc:
            p = PCA(n_components=nc, random_state=42).fit(A)
            A, B = p.transform(A), p.transform(B)
        ps = {s: mk(fam, cfg, s).fit(A, tr.SOH_pct.values).predict(B) for s in SEEDS}
        pred = np.mean(list(ps.values()), axis=0)
        res.append(dict(Arm=arm, TestBattery=tb, Family=fam, Cfg=json.dumps(cfg), NComp=nc,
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
y = None
for arm, (feats, ngrid) in ARMS.items():
    r, p, y = run_arm(arm, feats, ngrid)
    all_res += r
    per_seed[arm] = p
    r2s = [r2_score(y, p[s]) for s in SEEDS]
    print(f"{arm} done: pooled R2 = {r2_score(y, np.mean(list(p.values()), axis=0)):.4f} "
          f"| per-seed spread (A3) = {[round(v, 4) for v in r2s]}")
res = pd.DataFrame(all_res)
res.to_csv(R9 + f"\\t4_early_fusion{suffix}_results.csv", index=False)
np.savez(R9 + f"\\t4_early_fusion{suffix}_preds.npz",
         **{f"{arm}_s{int(s)}": arr for arm, seeds in per_seed.items()
            for s, arr in seeds.items()}, y=y)

print("\n=== T4 matched table (880 matched rows; nested LOBO; seeds 42/7/2026) ===")
print(res.pivot(index="TestBattery", columns="Arm", values="R2").round(4).to_string())
for arm in ARMS:
    s = res[res.Arm == arm]
    print(f"{arm}: fold-MAE mean={s.MAE.mean():.4f} median={s.MAE.median():.4f} "
          f"| fold-R2 mean={s.R2.mean():.4f} median={s.R2.median():.4f}")
print(f"\n{'SMOKE run — pipeline check only, NOT results' if smoke else 'FULL run'}")
