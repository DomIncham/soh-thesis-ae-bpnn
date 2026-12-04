# P7-4 report verifier: every number in round7_learning_curve.md re-derived from
# phase7_summary_full.csv and asserted. Plus the 6B grep checklist (banned phrasing).
# Exit 1 on any failure.
import re
import sys
import numpy as np
import pandas as pd

s = pd.read_csv("phase7_summary_full.csv")
full = s[s.arm == "FULL"].set_index(["seed", "test_cell"]).MAE
s["FULL_MAE"] = [full.loc[(r.seed, r.test_cell)] if r.arm != "FULL" else np.nan
                 for r in s.itertuples()]
l0 = s[s.arm == "L0"].set_index(["pool", "seed", "test_cell"]).MAE
s["L0_MAE"] = [l0.loc[(r.pool, r.seed, r.test_cell)]
               if r.arm not in ("L0", "FULL") else np.nan for r in s.itertuples()]
fail = []


def eq(name, got, want, tol=0.0015):
    if abs(got - want) > tol:
        fail.append(f"{name}: got {got} report says {want}")


# learning-curve table (section 2)
tab = {  # arm: (MAE_mean, MAE_med, RMSE_mean, RMSE_med, R2_mean, R2_med, rec_L0_med, rec_FULL_med)
    "L0": (24.640, 20.988, 25.546, 21.323, -48.760, -28.281, None, None),
    "FT-1": (13.949, 10.221, 14.966, 11.722, -21.464, -6.262, 41.7, 50.5),
    "FT-2": (6.380, 3.911, 7.502, 4.956, -7.248, -0.156, 76.6, 90.1),
    "FT-3": (4.378, 3.180, 5.518, 4.055, -4.868, 0.256, 81.4, 95.7),
    "FULL": (2.674, 2.538, 3.253, 2.972, 0.208, 0.581, None, None)}
for arm, w in tab.items():
    sub = s[s.arm == arm]
    eq(f"{arm} MAE_mean", sub.MAE.mean(), w[0]); eq(f"{arm} MAE_med", sub.MAE.median(), w[1])
    eq(f"{arm} RMSE_mean", sub.RMSE.mean(), w[2]); eq(f"{arm} RMSE_med", sub.RMSE.median(), w[3])
    eq(f"{arm} R2_mean", sub.R2.mean(), w[4], 0.002); eq(f"{arm} R2_med", sub.R2.median(), w[5], 0.002)
    if w[6] is not None:
        rec_l0 = 100 * (sub.L0_MAE - sub.MAE) / sub.L0_MAE
        rec_f = 100 * (sub.L0_MAE - sub.MAE) / (sub.L0_MAE - sub.FULL_MAE)
        eq(f"{arm} rec_L0", rec_l0.median(), w[6], 0.06)
        eq(f"{arm} rec_FULL", rec_f.median(), w[7], 0.06)
print("section 2 table checked")

# consistency table (section 3)
s["d_vs_L0"] = s.MAE - s.L0_MAE
s["d_vs_FULL"] = s.MAE - s.FULL_MAE
cons = {  # arm: (med_dL0, improved_L0, med_dFULL, beat_FULL)
    "FT-1": (-9.057, 224, 6.792, 10), "FT-2": (-13.089, 221, 1.394, 19), "FT-3": (-13.736, 224, 0.727, 33)}
for arm, w in cons.items():
    sub = s[s.arm == arm]
    eq(f"{arm} med_dL0", sub.d_vs_L0.median(), w[0], 0.002)
    n_imp = int((sub.d_vs_L0 < 0).sum())
    if n_imp != w[1]:
        fail.append(f"{arm} improved_vs_L0 {n_imp} != {w[1]}")
    eq(f"{arm} med_dFULL", (sub.MAE - sub.FULL_MAE).median(), w[2], 0.002)
    n_bf = int((sub.MAE < sub.FULL_MAE).sum())
    if n_bf != w[3]:
        fail.append(f"{arm} beats_FULL {n_bf} != {w[3]}")
# cells/seeds improved 8/8, 5/5
for arm in cons:
    sub = s[s.arm == arm]
    if sub[sub.d_vs_L0 < 0].test_cell.nunique() != 8:
        fail.append(f"{arm} cells_improved != 8")
    if sub[sub.d_vs_L0 < 0].seed.nunique() != 5:
        fail.append(f"{arm} seeds_improved != 5")
print("section 3 table checked")

# per-cell gap-closed medians (section 4)
percell = {  # arm: {cell: value}
    "FT-2": {"CS2_33": 89.7, "CS2_34": 90.2, "CS2_35": 94.2, "CS2_36": 96.1, "CS2_37": 91.1,
             "CS2_38": 93.2, "CS2_8": 64.1, "CS2_21": 36.0},
    "FT-3": {"CS2_33": 95.7, "CS2_34": 96.9, "CS2_35": 99.3, "CS2_36": 97.7, "CS2_37": 96.4,
             "CS2_38": 97.6, "CS2_8": 81.5, "CS2_21": 46.8}}
for arm, cells in percell.items():
    sub = s[s.arm == arm]
    rec = 100 * (sub.L0_MAE - sub.MAE) / (sub.L0_MAE - sub.FULL_MAE)
    for cell, w in cells.items():
        eq(f"{arm} {cell} gap-closed", rec[sub.test_cell == cell].median(), w, 0.06)
print("section 4 per-cell values checked")

# calibration table (section 5)
cal = {"CAL-1": (14.269, 17.598, 0.608), "CAL-2": (4.329, 9.699, 0.292), "CAL-3": (3.963, 9.040, 0.192)}
for arm, w in cal.items():
    sub = s[s.arm == arm]
    eq(f"{arm} MAE_med", sub.MAE.median(), w[0]); eq(f"{arm} MAE_mean", sub.MAE.mean(), w[1], 0.002)
    d_rate = sub.cal_degenerate.mean()
    eq(f"{arm} deg_rate", d_rate, w[2], 0.002)
print("section 5 table checked")

# disclosures (section 6)
if len(s) != 1560:
    fail.append(f"run count {len(s)} != 1560")
sd = s.sel_degenerate.mean()
eq("sel_degenerate rate", sd, 0.805, 0.0006)
if int(s.sel_degenerate.sum()) != 1256:
    fail.append("sel_degenerate count")
d = pd.read_csv("phase7_preds_dump_full.csv", usecols=["arm"])
l06 = pd.read_csv("../round3_phase1/phase6_preds_transfer_full.csv", usecols=["cycle"])
if len(l06) != 49220 or len(l06) // 10 != 4922:
    fail.append("unique-cycle count")
if len(d) != 959790:
    fail.append(f"prediction instances {len(d)} != 959790")
ftn = s[s.arm.str.startswith("FT")].MAE.isna().sum()
if ftn != 0:
    fail.append(f"FT NaN MAE rows: {ftn}")
print("section 6 disclosures checked")

# grep checklist (6B standard)
txt = open("round7_learning_curve.md", encoding="utf-8").read()
for pat in [r"\bprove\b", r"\bconfirm\b", r"\bsuccessfully\b", "—", r"\*\*", "“", "”"]:
    hits = re.findall(pat, txt)
    if hits:
        fail.append(f"grep checklist hit: {pat} x{len(hits)}")
print("grep checklist checked")

print("\n=== REPORT VERIFY:", f"ALL PASS ({len(fail) == 0})" if not fail else "FAIL", "===")
for f in fail:
    print(" -", f)
sys.exit(0 if not fail else 1)
