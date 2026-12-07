# Round 7B Check 2 (R7-C6.2): degradation-trend verification.
# Per held-out CALCE cell: actual vs predicted SOH curves + per-cell MAE/RMSE/R2,
# for every arm in the existing per-cycle dump (L0 / FT-1/2/3 / CAL-1/2/3 / FULL).
# Focus cells: CS2_8, CS2_21. No new fitting — reads phase7_preds_dump_full.csv only.
# Wording scope (R7-C6.2 note): conclusions are about target-BATTERY data efficiency.
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DUMP = "phase7_preds_dump_full.csv"
FOCUS = ["CS2_8", "CS2_21"]
ARMS = ["L0", "FT-1", "FT-2", "FT-3", "CAL-1", "CAL-2", "CAL-3", "FULL"]


def metrics(y, p):
    mae = float(np.mean(np.abs(y - p)))
    rmse = float(np.sqrt(np.mean((y - p) ** 2)))
    ss = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - float(np.sum((y - p) ** 2)) / ss if ss > 0 else np.nan
    return mae, rmse, r2


d = pd.read_csv(DUMP)
print(f"dump rows={len(d)}  cells={sorted(d.cell.unique())}  arms={sorted(d.arm.unique())}")

# ---- per-run metrics -> per-cell summary (median over runs; runs = pool x seed x path) ----
rows = []
for (cell, arm, pool, seed, pid, level), g in d.groupby(
        ["cell", "arm", "pool", "seed", "path_id", "level"], dropna=False):
    g = g.sort_values("cycle")
    mae, rmse, r2 = metrics(g.y.values, g.yhat.values)
    rows.append(dict(cell=cell, arm=arm, level=level, pool=pool, seed=seed, path_id=pid,
                     n_cycles=len(g), MAE=mae, RMSE=rmse, R2=r2))
runs = pd.DataFrame(rows)
runs.to_csv("phase7b_per_run_metrics.csv", index=False)

agg = (runs.groupby(["cell", "arm"])
       .agg(n_runs=("MAE", "size"), MAE_med=("MAE", "median"), MAE_mean=("MAE", "mean"),
            RMSE_med=("RMSE", "median"), R2_med=("R2", "median"), R2_mean=("R2", "mean"))
       .reset_index())
agg["MAE_med"] = agg.MAE_med.round(3)
agg["MAE_mean"] = agg.MAE_mean.round(3)
agg["RMSE_med"] = agg.RMSE_med.round(3)
agg["R2_med"] = agg.R2_med.round(3)
agg["R2_mean"] = agg.R2_mean.round(3)
agg.to_csv("phase7b_per_cell_metrics.csv", index=False)

order = pd.Categorical(agg.arm, categories=ARMS, ordered=True)
agg = agg.assign(_o=order).sort_values(["cell", "_o"]).drop(columns="_o")
print(agg.to_string(index=False))

# near-average check: per cell/arm, |pred range| vs actual range and pred std ratio
trend = []
for (cell, arm), g in d.groupby(["cell", "arm"]):
    per_run_std = g.groupby(["pool", "seed", "path_id"]).yhat.std()
    trend.append(dict(cell=cell, arm=arm,
                      y_range=round(float(g.groupby("cycle").y.first().max()
                                        - g.groupby("cycle").y.first().min()), 3),
                      pred_range_med=round(float(g.groupby(["pool", "seed", "path_id"])
                                                .apply(lambda x: x.sort_values("cycle").yhat.max()
                                                       - x.sort_values("cycle").yhat.min()).median()), 3),
                      pred_std_med=round(float(per_run_std.median()), 4),
                      y_std=round(float(g.groupby("cycle").y.first().std()), 4)))
tr = pd.DataFrame(trend)
tr["pred_range/y_range"] = (tr.pred_range_med / tr.y_range).round(3)
tr.to_csv("phase7b_trend_checks.csv", index=False)
print("\ntrend check (flat-prediction diagnostics):")
print(tr.to_string(index=False))

# ---- figures: focus cells first (full detail), then all 8 cells ----
cells = sorted(d.cell.unique())
for tag, cl in [("focus", FOCUS), ("all", cells)]:
    n = len(cl)
    ncol = 2 if tag == "focus" else 4
    nrow = 1 if tag == "focus" else 2
    fig, axes = plt.subplots(nrow, ncol, figsize=(5.2 * ncol, 3.6 * nrow), squeeze=False)
    for i, cell in enumerate(cl):
        ax = axes[i // ncol][i % ncol]
        g0 = d[(d.cell == cell) & (d.arm == "L0")].groupby("cycle").y.first()
        ax.plot(g0.index, g0.values, "k-", lw=2, label="actual")
        for arm in ["FT-1", "FT-2", "FT-3", "FULL"]:
            g = d[(d.cell == cell) & (d.arm == arm)]
            med = (g.pivot_table(index="cycle", columns=["pool", "seed", "path_id"],
                                 values="yhat").median(axis=1))
            ax.plot(g0.index, med.values, lw=1.2, label=f"{arm} (median run)")
        m = agg[agg.cell == cell].set_index("arm")
        note = "; ".join(f"{a}: MAE {m.MAE_med[a]:.2f} R2 {m.R2_med[a]:.2f}"
                         for a in ["FT-3", "FULL"] if a in m.index)
        ax.set_title(f"{cell}\n{note}", fontsize=9)
        ax.set_xlabel("cycle"); ax.set_ylabel("SOH (%)" if i == 0 else "")
        if i == 0:
            ax.legend(fontsize=7)
    fig.tight_layout()
    out = f"phase7b_fig_degradation_{tag}.png"
    fig.savefig(out, dpi=150)
    print(f"figure written: {out}")
print("DONE phase7b")
