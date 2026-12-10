# Round 7B: SCRATCH vs warm FT comparison (R7-C6.1), R7-C5 rule — matched runs are
# repeated combinations, not independent batteries: effect size + per-cell/per-seed
# consistency; Wilcoxon only as repeated-combination evidence.
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

s = pd.read_csv("phase7_summary_full.csv")
s["k"] = s.arm.str.extract(r"-(\d)$").astype(float)

# paired join on identical run keys (pool, seed, test_cell, path_id, k)
a = s[s.arm.str.startswith("FT-")][["pool", "seed", "test_cell", "path_id", "k",
                                    "MAE", "RMSE", "R2"]].rename(
    columns={"MAE": "MAE_ft", "RMSE": "RMSE_ft", "R2": "R2_ft"})
b = s[s.arm.str.startswith("SCRATCH-")][["pool", "seed", "test_cell", "path_id", "k",
                                         "MAE", "RMSE", "R2"]].rename(
    columns={"MAE": "MAE_sc", "RMSE": "RMSE_sc", "R2": "R2_sc"})
j = a.merge(b, on=["pool", "seed", "test_cell", "path_id", "k"], validate="one_to_one")
assert len(j) == 720, f"expected 720 matched pairs, got {len(j)}"
j["d_MAE"] = j.MAE_sc - j.MAE_ft          # negative = scratch better
j["d_R2"] = j.R2_sc - j.R2_ft

rows = []
for k in (1, 2, 3):
    sub = j[j.k == k]
    w = wilcoxon(sub.d_MAE, zero_method="wilcox")
    g = sub.groupby("test_cell").d_MAE.median()
    gs = sub.groupby("seed").d_MAE.median()
    rows.append(dict(
        k=k, n=len(sub),
        FT_MAE_med=round(s[s.arm == f"FT-{k}"].MAE.median(), 3),
        SC_MAE_med=round(s[s.arm == f"SCRATCH-{k}"].MAE.median(), 3),
        FT_R2_med=round(s[s.arm == f"FT-{k}"].R2.median(), 3),
        SC_R2_med=round(s[s.arm == f"SCRATCH-{k}"].R2.median(), 3),
        dMAE_med=round(sub.d_MAE.median(), 3), dMAE_mean=round(sub.d_MAE.mean(), 3),
        sc_better_runs=f"{int((sub.d_MAE < 0).sum())}/{len(sub)}",
        sc_better_cells=f"{int((g < 0).sum())}/8", sc_better_seeds=f"{int((gs < 0).sum())}/5",
        wilcoxon_p=round(float(w.pvalue), 4)))
res = pd.DataFrame(rows)
res.to_csv("phase7b_scratch_vs_ft.csv", index=False)
print(res.to_string(index=False))

# degenerate/diverged disclosure for scratch
print()
for k in (1, 2, 3):
    sc_k = s[s.arm == f"SCRATCH-{k}"]
    print(f"SCRATCH-{k}: R2<-1 rate {float((sc_k.R2 < -1).mean()):.3f}, "
          f"MAE>10 rate {float((sc_k.MAE > 10).mean()):.3f}, "
          f"sel_degenerate {float(sc_k.sel_degenerate.mean()):.3f}")
print("\nDONE phase7b scratch-vs-ft")
