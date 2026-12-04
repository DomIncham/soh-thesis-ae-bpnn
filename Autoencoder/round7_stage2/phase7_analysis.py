# P7-4: Round 7 Stage 2 analysis — matched learning-curve table, effect size + consistency
# (R7-C5 rule), recovery vs L0 and vs FULL (both labeled), 80-90%-of-FULL threshold.
# Inputs: phase7_summary_full.csv (+ per-row dump for spot verification). Outputs:
#   phase7_learning_curve_table.csv, phase7_consistency.csv, phase7_fig_learning_curve.png
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

s = pd.read_csv("phase7_summary_full.csv")

# Join FULL (pool="shared") to both pools by (seed, test_cell) for per-run recovery
full = s[s.arm == "FULL"].set_index(["seed", "test_cell"])
s["FULL_MAE"] = [full.MAE.loc[(r.seed, r.test_cell)] if r.arm != "FULL" else np.nan
                 for r in s.itertuples()]
l0 = s[s.arm == "L0"].set_index(["pool", "seed", "test_cell"])
s["L0_MAE"] = [l0.MAE.loc[(r.pool, r.seed, r.test_cell)]
               if (r.arm != "L0" and r.arm != "FULL") else np.nan
               for r in s.itertuples()]
s["d_vs_L0"] = s.MAE - s.L0_MAE          # negative = better than zero-shot
s["d_vs_FULL"] = s.MAE - s.FULL_MAE      # negative = better than full retraining
# recovery definitions (labeled, per R7-C1/R7-C5):
s["rec_vs_L0_pct"] = 100 * (s.L0_MAE - s.MAE) / s.L0_MAE            # (a) MAE reduction vs matched L0
s["rec_of_FULL_pct"] = 100 * (s.L0_MAE - s.MAE) / (s.L0_MAE - s.FULL_MAE)  # gap closed toward FULL

LEVELS = [("L0", 0), ("FT-1", 1), ("FT-2", 2), ("FT-3", 3), ("FULL", 7)]
ft = s[s.arm.str.startswith("FT") | (s.arm == "L0") | (s.arm == "FULL")].copy()
ft["level"] = ft.arm.map({"L0": 0, "FT-1": 1, "FT-2": 2, "FT-3": 3, "FULL": 7})

rows = []
for arm, k in LEVELS:
    sub = s[s.arm == arm]
    # FT arms: only warm-FT rows (weights updated); L0/FULL references as-is
    rows.append(dict(
        arm=arm, level=k, n_runs=len(sub),
        weights_updated=("yes" if arm.startswith("FT") else "no"),
        labels_used=({0: "0 cells", 1: "1 cell", 2: "2 cells", 3: "3 cells",
                      7: "7 cells (all non-test)"}[k]),
        MAE_mean=round(sub.MAE.mean(), 3), MAE_median=round(sub.MAE.median(), 3),
        RMSE_mean=round(sub.RMSE.mean(), 3), RMSE_median=round(sub.RMSE.median(), 3),
        R2_mean=round(sub.R2.mean(), 3), R2_median=round(sub.R2.median(), 3),
        rec_vs_L0_med=round(sub.rec_vs_L0_pct.median(), 1),
        rec_of_FULL_med=round(sub.rec_of_FULL_pct.median(), 1),
        fallback_rate=round(float(sub.cal_degenerate.fillna(False).mean()), 3)))
tab = pd.DataFrame(rows)
tab.to_csv("phase7_learning_curve_table.csv", index=False)
print(tab.to_string(index=False))

# effect size + consistency (R7-C5): paired deltas at run level, direction counts
cons = []
for arm, k in [("FT-1", 1), ("FT-2", 2), ("FT-3", 3)]:
    sub = s[s.arm == arm]
    dl = sub.d_vs_L0.dropna()
    dfu = sub.d_vs_FULL.dropna()
    cons.append(dict(
        arm=arm, n=len(dl),
        med_d_vs_L0=round(dl.median(), 3), mean_d_vs_L0=round(dl.mean(), 3),
        improved_vs_L0=f"{int((dl < 0).sum())}/{len(dl)}",
        cells_improved_vs_L0=f"{sub[sub.d_vs_L0 < 0].groupby('test_cell').size().shape[0]}/8",
        seeds_improved_vs_L0=f"{sub[sub.d_vs_L0 < 0].groupby('seed').size().shape[0]}/5",
        med_d_vs_FULL=round(dfu.median(), 3),
        improved_vs_FULL=f"{int((dfu < 0).sum())}/{len(dfu)}"))
c = pd.DataFrame(cons)
c.to_csv("phase7_consistency.csv", index=False)
print()
print(c.to_string(index=False))

# figure: learning curve (median MAE) + recovery panel + per-cell spaghetti
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
ax.plot(tab.level, tab.MAE_median, "o-", lw=2, label="median MAE")
ax.plot(tab.level, tab.MAE_mean, "s--", lw=1, alpha=0.6, label="mean MAE")
for cell in sorted(s.test_cell.unique()):
    per_cell = [s[(s.arm == a) & (s.test_cell == cell)].MAE.median() for a, _ in LEVELS]
    ax.plot(tab.level, per_cell, color="grey", alpha=0.25, lw=0.8)
ax.set_xticks(tab.level)
ax.set_xticklabels(["0", "1", "2", "3", "full\n(7)"])
ax.set_xlabel("Number of labeled target cells (warm fine-tuning)")
ax.set_ylabel("MAE (%SOH), test-cell rows")
ax.set_title("Round 7 learning curve (run-level, pools room+all13)")
ax.legend()
ax = axes[1]
gap_L0 = (s[s.arm == "L0"].groupby(["pool", "seed", "test_cell"]).MAE.mean())
ax.plot(tab.level[:4], [tab.rec_of_FULL_med.iloc[i] for i in range(4)], "o-", color="C2", lw=2)
ax.axhspan(80, 90, color="C2", alpha=0.12)
ax.text(0.1, 85, "80-90% of FULL band", fontsize=8, color="C2")
ax.set_xticks(tab.level[:4]); ax.set_xticklabels(["0", "1", "2", "3"])
ax.set_xlabel("Number of labeled target cells")
ax.set_ylabel("Median gap closed toward FULL (%)")
ax.set_title("Recovery toward full target-domain retraining")
fig.tight_layout()
fig.savefig("phase7_fig_learning_curve.png", dpi=160)
print("\nfigure written: phase7_fig_learning_curve.png")
