# Hard asserts: every headline number in round_09_report_to_advisor.md vs artifacts.
# Constants transcribed from the artifact dump (2026-12-31 run, transcript in session);
# re-run after any report edit. Exits non-zero on the first mismatch.
import numpy as np, pandas as pd
from sklearn.metrics import r2_score

R9 = r"Autoencoder/round9_fusion"
SEEDS = [42, 7, 2026]

def pooled(npz, arm):
    z = np.load(f"{R9}/{npz}")
    y = z["y"]
    if f"{arm}_s42" in z.files:
        ps = [z[f"{arm}_s{s}"] for s in SEEDS]
        mp = np.mean(ps, axis=0)
    else:                                   # T1 stores pooled (mean-over-seed) predictions only
        mp = z[arm]
    return float(np.abs(y - mp).mean()), r2_score(y, mp)

CHECKS = [
    # (arm, npz, pooled MAE quoted, pooled R2 quoted)
    ("C7", "t1_clean7_vs_clean8_preds.npz", 2.8228, 0.8717),
    ("C8", "t1_clean7_vs_clean8_preds.npz", 2.5249, 0.8841),
    ("TD8", "t4_early_fusion_preds.npz", 2.5249, 0.8841),
    ("PHYS17", "t4_early_fusion_preds.npz", 5.5268, 0.4533),
    ("TD8ReRct", "t4_early_fusion_preds.npz", 2.6446, 0.8727),
    ("TD8PHYS17", "t4_early_fusion_preds.npz", 2.4054, 0.8922),
    ("TD8PCA96", "t4_early_fusion_preds.npz", 3.3716, 0.7821),
    ("REF_PCA96", "t4_early_fusion_preds.npz", 5.4771, 0.4702),
    ("PHYS17", "t2b_retrain_le2_preds.npz", 6.2253, 0.3228),
    ("PCA96", "t2b_retrain_le2_preds.npz", 5.9456, 0.3665),
]
for arm, npz, mae_q, r2_q in CHECKS:
    mae, r2 = pooled(npz, arm)
    assert abs(mae - mae_q) < 5e-4, f"{arm}/{npz}: MAE {mae:.4f} != {mae_q}"
    assert abs(r2 - r2_q) < 5e-4, f"{arm}/{npz}: R2 {r2:.4f} != {r2_q}"
    print(f"OK  {arm:9s} {npz}  MAE {mae:.4f}  R2 {r2:.4f}")

# T5 slice rows quoted in the report (MAE column, t5_slices_results.csv)
t5 = pd.read_csv(f"{R9}/t5_slices_results.csv")
Q = {("battery=B0007", "TD8"): 1.7613, ("battery=B0007", "TD8PHYS17"): 1.3842,
     ("battery=B0018", "TD8"): 3.6330, ("battery=B0018", "TD8PHYS17"): 3.2650,
     ("zone=other", "TD8"): 2.4711, ("zone=other", "TD8PHYS17"): 2.3509,
     ("soh_bin=[90.0, 95.0)", "TD8"): 2.2316, ("soh_bin=[90.0, 95.0)", "TD8PHYS17"): 2.0685,
     ("zone=early_le30", "TD8"): 7.8625, ("zone=early_le30", "TD8PHYS17"): 6.9063,
     ("soh_bin=[85.0, 90.0)", "TD8"): 1.7203, ("soh_bin=[85.0, 90.0)", "TD8PHYS17"): 1.7981,
     ("soh_bin=[95.0, 100.01)", "TD8"): 4.0307, ("soh_bin=[95.0, 100.01)", "TD8PHYS17"): 4.2379,
     ("battery=B0006", "TD8"): 3.2268, ("battery=B0006", "TD8PHYS17"): 3.3040}
for (s, a), v in Q.items():
    got = t5[(t5.Slice == s) & (t5.Arm == a)].MAE.iloc[0]
    assert abs(got - v) < 5e-4, f"T5 {s}/{a}: {got:.4f} != {v}"
    print(f"OK  T5 {s}/{a}  MAE {got:.4f}")

# quoted seed spreads (endpoints)
SPREADS = {"TD8": (0.8839, 0.8842), "TD8PHYS17": (0.8920, 0.8925),
           "TD8ReRct": (0.8718, 0.8739), "TD8PCA96": (0.7807, 0.7828),
           "PHYS17": (0.4484, 0.4565), "REF_PCA96": (0.4639, 0.4742)}
z = np.load(f"{R9}/t4_early_fusion_preds_preds.npz") if False else np.load(f"{R9}/t4_early_fusion_preds.npz")
y = z["y"]
for a, (lo, hi) in SPREADS.items():
    ps = sorted(r2_score(y, z[f"{a}_s{s}"]) for s in SEEDS)
    assert abs(ps[0] - lo) < 5e-4 and abs(ps[-1] - hi) < 5e-4, f"{a} spread {ps} != [{lo},{hi}]"
print("OK  seed spreads (6 of 6)")
print("\nALL REPORT NUMBERS VERIFIED AGAINST ARTIFACTS")
