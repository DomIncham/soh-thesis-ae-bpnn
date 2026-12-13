# Full verification pass: recompute every reported number from saved artifacts
import pandas as pd, numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
BATTS = ["B0005", "B0006", "B0007", "B0018"]
ok = True
def chk(name, cond, detail=""):
    global ok
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    ok = ok and cond

# --- 1. eis_soh_886 integrity ---
df = pd.read_csv(f"{OUT}\\eis_soh_886.csv")
chk("row count = 886", len(df) == 886, f"got {len(df)}")
chk("causal (CapCycle <= Cycle) all rows", bool((df.CapCycle <= df.Cycle).all()))
chk("LabelDist <= 3 all rows", bool((df.LabelDist <= 3).all()))
dist = df.LabelDist.value_counts().sort_index().to_dict()
chk("dist distribution {1:452, 2:25, 3:409}", dist == {1: 452, 2: 25, 3: 409}, str(dist))
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int); cap["Cycle"] = cap["Cycle"].astype(int)
m = df.merge(cap, left_on=["Battery_ID", "CapCycle"], right_on=["Battery_ID", "Cycle"],
             suffixes=("", "_cap"), how="left")
chk("SOH_pct = Capacity/2.0*100 exactly", bool(np.allclose(m.SOH_pct, m.Capacity_Ah/2.0*100)))
chk("per-battery counts 278/278/278/52", df.Battery.value_counts().to_dict() ==
    {"B0005": 278, "B0006": 278, "B0007": 278, "B0018": 52})
# the excluded spectrum: find which one
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
excl = df48.merge(df[["Battery", "Cycle"]], on=["Battery", "Cycle"], how="left", indicator=True)
ex = excl[excl._merge == "left_only"][["Battery", "Cycle"]]
chk("excluded spectrum identified (1 row)", len(ex) == 1, ex.to_string(index=False))

# --- 2. Step 1/2/3: recompute pooled + per-fold metrics from saved preds vs reported CSVs ---
for step, f in [("S1", "step1_raw_eis_lobo"), ("S2", "step2_pca_eis_lobo"), ("S3", "step3_phys_eis_lobo")]:
    z = np.load(f"{OUT}\\{f}_preds.npz")
    res = pd.read_csv(f"{OUT}\\{f}_results.csv")
    pred, y = z["pred"], z["y"]
    p_mae = round(mean_absolute_error(y, pred), 4)
    p_r2 = round(r2_score(y, pred), 4)
    p_rmse = round(float(np.sqrt(mean_squared_error(y, pred))), 4)
    chk(f"{step} pooled recomputed: MAE={p_mae} RMSE={p_rmse} R2={p_r2}", True)
    # report claims: S1 6.0161/7.3918/0.3918 ; S2 5.7182/7.1923/0.4242 ; S3 5.5433/6.9956/0.4553
    claims = {"S1": (6.0161, 7.3918, 0.3918), "S2": (5.7182, 7.1923, 0.4242), "S3": (5.5433, 6.9956, 0.4553)}
    c = claims[step]
    chk(f"{step} pooled MAE == claim {c[0]}", abs(p_mae - c[0]) < 1e-3, f"recomputed={p_mae}")
    chk(f"{step} pooled RMSE == claim {c[1]}", abs(p_rmse - c[1]) < 1e-3, f"recomputed={p_rmse}")
    chk(f"{step} pooled R2 == claim {c[2]}", abs(p_r2 - c[2]) < 1e-3, f"recomputed={p_r2}")
    chk(f"{step} len(pred)==886", len(pred) == 886, f"got {len(pred)}")
    # per-fold boundaries: rows grouped by battery order B0005(278),B0006(278),B0007(278),B0018(52)
    sizes = res.set_index("TestBattery").loc[BATTS, "n_test"].values
    chk(f"{step} fold sizes 278/278/278/52", list(sizes) == [278, 278, 278, 52], str(list(sizes)))
    i0 = 0
    for tb, n in zip(BATTS, sizes):
        seg_pred, seg_y = pred[i0:i0+n], y[i0:i0+n]
        r2f = round(r2_score(seg_y, seg_pred), 4)
        r2rep = float(res.set_index("TestBattery").loc[tb, "R2"])
        chk(f"{step} {tb} per-fold R2 == report {r2rep}", abs(r2f - r2rep) < 1e-3, f"recomputed={r2f}")
        i0 += n

# --- 3. cross-arm: identical y vectors (same row order) across the three arms ---
y1 = np.load(f"{OUT}\\step1_raw_eis_lobo_preds.npz")["y"]
y2 = np.load(f"{OUT}\\step2_pca_eis_lobo_preds.npz")["y"]
y3 = np.load(f"{OUT}\\step3_phys_eis_lobo_preds.npz")["y"]
chk("identical y (row order) across S1/S2/S3", bool(np.array_equal(y1, y2) and np.array_equal(y2, y3)))
chk("y equals eis_soh_886 SOH_pct in file order", bool(np.allclose(y1, df.SOH_pct.values)))
print("\nOVERALL:", "ALL PASS" if ok else "FAILURES PRESENT")
