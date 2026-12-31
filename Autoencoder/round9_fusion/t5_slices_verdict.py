# Round 9 Task 5 — incremental contribution of EIS: slices from T4 saved preds (NO retraining).
# Inputs: t4_early_fusion_preds.npz (per-seed preds per arm + y). Row frame rebuilt with the
# SAME merge as T4 (matched 880 CSV + phys join on Battery/Cycle) — alignment VERIFIED by
# asserting y equality and reproducing TD8 pooled R2 = 0.8841 before any slice is quoted.
# Slices (A8: MAE-first, R2 shown only when n>=25 and y-range >= 3; A4: B0018 read via T3 lens):
#   per-battery | campaign split (B0018 vs B0005/06/07) | SOH bins (5 pts) | raw-cycle regions
#   (weak zone = raw cycles 41-83, early life = cycles <= 30).
# A3 rule per slice: TD8+PHYS17 beats TD8 only if the MAE gain exceeds TD8's per-seed MAE spread.
# Outputs: t5_slices_results.csv (long), t5_verdict.md.
import numpy as np, pandas as pd
from sklearn.metrics import r2_score, mean_absolute_error

R8 = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
R9 = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"
ARMS = ["TD8", "PHYS17", "TD8ReRct", "TD8PHYS17", "TD8PCA96", "REF_PCA96"]
SEEDS = [42, 7, 2026]

z = np.load(f"{R9}\\t4_early_fusion_preds.npz")
print("npz keys:", sorted(z.files))
y = z["y"]
P = {a: {s: z[f"{a}_s{int(s)}"] for s in SEEDS} for a in ARMS}

df = pd.read_csv(f"{R8}\\step4_td_matched_886set.csv")
assert len(df) == 880 == len(y), f"row mismatch: csv={len(df)} npz={len(y)}"
assert np.allclose(df.SOH_pct.values, y), "y alignment FAILED vs matched CSV"
mean_pred = {a: np.mean([P[a][s] for s in SEEDS], axis=0) for a in ARMS}
td8_r2 = r2_score(y, mean_pred["TD8"])
assert abs(td8_r2 - 0.8841) < 5e-4, f"TD8 pooled R2 {td8_r2:.4f} != 0.8841 — alignment broken"
print(f"alignment VERIFIED: TD8 pooled R2 = {td8_r2:.4f} (== published T4/T1) — slices may be quoted\n")

df["resid_TD8"] = y - mean_pred["TD8"]
soh_bins = [(80, 85), (85, 90), (90, 95), (95, 100.01)]
df["soh_bin"] = pd.cut(df.SOH_pct, bins=[80, 85, 90, 95, 100.01], right=False)
df["zone"] = np.where(df.Cycle <= 30, "early_le30",
              np.where((df.Cycle >= 41) & (df.Cycle <= 83), "weak_41_83", "other"))
slices = [("battery", df.Battery)] + [("campaign", np.where(df.Battery == "B0018", "B0018", "B0005/06/07"))] + \
         [("soh_bin", df.soh_bin.astype(str))] + [("zone", df.zone)]

rows = []
def slice_stats(name, mask):
    n = int(mask.sum())
    yy = y[mask]
    for a in ARMS:
        p = mean_pred[a][mask]
        mae = mean_absolute_error(yy, p)
        seed_mae = [mean_absolute_error(yy, P[a][s][mask]) for s in SEEDS]
        stable = (n >= 25) and (float(np.ptp(yy)) >= 3)
        r2 = round(r2_score(yy, p), 4) if stable else None
        rows.append(dict(Slice=name, Group=name.split("=", 1)[1] if "=" in name else name,
                         Arm=a, n=n, MAE=round(mae, 4),
                         MAE_seed_min=round(min(seed_mae), 4), MAE_seed_max=round(max(seed_mae), 4),
                         R2=r2, R2_stable=stable))

for sname, svals in slices:
    sv = pd.Series(np.asarray(svals, dtype=object)).reset_index(drop=True)
    for g in pd.unique(sv):
        if (sv == g).sum() == 0:
            continue
        slice_stats(f"{sname}={g}", (sv == g).values)
res = pd.DataFrame(rows)
res.to_csv(f"{R9}\\t5_slices_results.csv", index=False)

print("=== per-slice MAE (primary, A8): rows = slice, cols = arm ===")
piv = res.pivot_table(index=["Slice", "Group"], columns="Arm", values="MAE")
print(piv[ARMS].round(3).to_string())
print("\n=== A3 test: TD8PHYS17 vs TD8 MAE gain vs TD8 seed spread ===")
td8_by = res[res.Arm == "TD8"].set_index(["Slice", "Group"])
tdp_by = res[res.Arm == "TD8PHYS17"].set_index(["Slice", "Group"])
for k in td8_by.index:
    gain = td8_by.loc[k, "MAE"] - tdp_by.loc[k, "MAE"]
    spread = td8_by.loc[k, "MAE_seed_max"] - td8_by.loc[k, "MAE_seed_min"]
    verdict = "WIN beyond spread" if gain > spread else ("win within spread (noise)" if gain > 0 else "LOSS")
    print(f"{k}: gain={gain:+.4f} vs TD8 spread={spread:.4f} -> {verdict}")

print("\n=== residual correlation (TD8 residual vs freq-arm residual; |r| near 0 => complementary) ===")
for a in ["PHYS17", "TD8PHYS17", "TD8ReRct", "TD8PCA96", "REF_PCA96"]:
    r = np.corrcoef(df.resid_TD8, y - mean_pred[a])[0, 1]
    print(f"{a}: Pearson r = {r:+.3f}")
print(f"\nFULL run — verdict file t5_verdict.md next")
