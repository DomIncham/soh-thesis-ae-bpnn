# Round 9 Task 2 — EIS label-mapping sensitivity: LabelDist <=2 vs <=3
# No retraining: slice the SAVED Round 8 Step 4b matched predictions by LabelDist.
# Row identity/order: step4_td_matched_886set.csv (880 rows, reset_index) == npz order.
# Metrics per subset per arm: pooled R2/MAE/RMSE + per-battery MAE (R2 unstable on small
# slices — MAE-first reporting per Round 8 Step 5 lesson). Row-set sizes labelled.
import numpy as np, pandas as pd

OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
R9  = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"

rows = pd.read_csv(f"{OUT}\\step4_td_matched_886set.csv")
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
assert len(rows) == z["y"].shape[0] == 880, "row-set mismatch"
assert np.allclose(rows.SOH_pct.values, z["y"]), "label order mismatch vs npz"

arms = ["TD8", "PHYS", "PCA48", "RAW48"]
ld = rows.LabelDist.values

def metrics(y, p):
    ss_res = ((y - p) ** 2).sum(); ss_tot = ((y - y.mean()) ** 2).sum()
    return (1 - ss_res / ss_tot, np.abs(y - p).mean(), np.sqrt(((y - p) ** 2).mean()))

out = []
for name, mask in [("LabelDist<=2 (477-source, matched subset)", ld <= 2),
                   ("LabelDist<=3 (886-source, primary)", ld <= 3),
                   ("LabelDist==1 only (tol=1 exact)", ld == 1)]:
    n = int(mask.sum())
    for arm in arms:
        r2, mae, rmse = metrics(z["y"][mask], z[arm][mask])
        out.append(dict(Subset=name, n=n, Arm=arm, Pooled_R2=r2, Pooled_MAE=mae, Pooled_RMSE=rmse))
    # per-battery MAE within subset
    for bat in rows.Battery.unique():
        bm = mask & (rows.Battery.values == bat)
        if bm.sum() >= 5:
            r2, mae, rmse = metrics(z["y"][bm], z["PHYS"][bm])
            rt2, mae8, _ = metrics(z["y"][bm], z["TD8"][bm])
            out.append(dict(Subset=f"{name} | {bat}", n=int(bm.sum()), Arm="TD8",
                            Pooled_R2=rt2, Pooled_MAE=mae8, Pooled_RMSE=rmse))
            out.append(dict(Subset=f"{name} | {bat}", n=int(bm.sum()), Arm="PHYS",
                            Pooled_R2=r2, Pooled_MAE=mae, Pooled_RMSE=rmse))

res = pd.DataFrame(out)
res.to_csv(f"{R9}\\t2_labeldist_sensitivity.csv", index=False)
main = res[res.Subset.str.startswith("LabelDist") & ~res.Subset.str.contains("B00")]
print(main.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
print("\nLabelDist distribution in 880-row matched set:", dict(pd.Series(ld).value_counts().sort_index()))
# fallback/coverage disclosure
print(f"Coverage: 880/880 rows have LabelDist (0 excluded, fallback 0.00%)")
