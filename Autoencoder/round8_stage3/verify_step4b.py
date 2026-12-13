# Verify step4b artifacts: recompute pooled + per-fold from npz vs results CSV
import pandas as pd, numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
z = np.load(f"{OUT}\\step4b_matched_880_preds.npz")
res = pd.read_csv(f"{OUT}\\step4b_matched_880_results.csv")
y = z["y"]
ok = True
def chk(n, c, d=""):
    global ok; print(f"[{'PASS' if c else 'FAIL'}] {n} {d}"); ok = ok and c
chk("len y = 880", len(y) == 880, f"got {len(y)}")
claims = {"TD8": (2.5280, 3.2066, 0.8839), "RAW48": (5.8278, 7.1066, 0.4296),
          "PCA48": (5.4771, 6.8491, 0.4702), "PHYS": (5.5268, 6.9575, 0.4533)}
for arm, c in claims.items():
    p = z[arm]
    chk(f"{arm} pooled MAE/RMSE/R2 == claim", 
        abs(mean_absolute_error(y, p)-c[0])<1e-3 and abs(np.sqrt(mean_squared_error(y,p))-c[1])<1e-3
        and abs(r2_score(y,p)-c[2])<1e-3,
        f"recomputed MAE={mean_absolute_error(y,p):.4f} R2={r2_score(y,p):.4f}")
sizes = res[res.Arm=="TD8"].set_index("TestBattery").loc[["B0005","B0006","B0007","B0018"],"n_test"].values
chk("fold sizes 276/276/276/52", list(sizes)==[276,276,276,52], str(list(sizes)))
i0=0
for tb,n in zip(["B0005","B0006","B0007","B0018"], sizes):
    for arm in ["TD8","RAW48","PCA48","PHYS"]:
        r2f = round(r2_score(y[i0:i0+n], z[arm][i0:i0+n]),4)
        r2r = float(res[(res.Arm==arm)&(res.TestBattery==tb)].R2.iloc[0])
        if abs(r2f-r2r) >= 1e-3: chk(f"{arm} {tb} per-fold R2", False, f"{r2f} vs {r2r}")
    i0 += n
print("OVERALL:", "ALL PASS" if ok else "FAILURES")
