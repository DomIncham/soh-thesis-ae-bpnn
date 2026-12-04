# P7-3 loop check for phase7_learning_curve.py full-run outputs (run: 2026-12-04).
# Independent verification: recomputes every metric from the per-row dump, checks row-set
# parity against the Round 6 L0 dump, held-out integrity, CAL degenerate fallback exactness,
# and L0 backbone reproduction vs the Round 6 dump. Exits non-zero on any failure.
import re
import sys
import numpy as np
import pandas as pd

HERE = __file__.rsplit("\\", 1)[0] if "\\" in __file__ else "."
TOL = 0.011      # summary values are rounded to 3 decimals
L0_TOL = 0.05    # %SOH backbone-reproduction tolerance (6B disclosed 0.0219)
fail = []

s = pd.read_csv(f"{HERE}/phase7_summary_full.csv")
d = pd.read_csv(f"{HERE}/phase7_preds_dump_full.csv")
l06 = pd.read_csv(f"{HERE}/../round3_phase1/phase6_preds_transfer_full.csv")

# 0. expected structure: 80 L0 + 3*240 FT + 3*240 CAL + 40 FULL(shared)
cnt = s.groupby(["pool", "arm"]).size()
exp = {"room": {"L0": 40, "FT-1": 120, "FT-2": 120, "FT-3": 120, "CAL-1": 120, "CAL-2": 120, "CAL-3": 120},
       "all13": {"L0": 40, "FT-1": 120, "FT-2": 120, "FT-3": 120, "CAL-1": 120, "CAL-2": 120, "CAL-3": 120},
       "shared": {"FULL": 40}}
for pool, arms in exp.items():
    for arm, n in arms.items():
        got = int(cnt.get((pool, arm), 0))
        if got != n:
            fail.append(f"structure {pool}/{arm}: {got} != {n}")
print(f"0. structure 1560 rows: {'OK' if not fail else fail}")

# 1. independent metric recompute from the per-row dump
g = d.groupby(["pool", "seed", "cell", "arm", "level", "path_id"])
rec = g.apply(lambda x: pd.Series({
    "MAE_r": np.mean(np.abs(x.y - x.yhat)),
    "RMSE_r": np.sqrt(np.mean((x.y - x.yhat) ** 2)),
    "R2_r": 1 - np.sum((x.y - x.yhat) ** 2) / np.sum((x.y - x.y.mean()) ** 2)}),
    include_groups=False).reset_index()
m = s.merge(rec, left_on=["pool", "seed", "test_cell", "arm", "level", "path_id"],
            right_on=["pool", "seed", "cell", "arm", "level", "path_id"],
            how="outer", indicator=True)
if (m._merge != "both").any():
    fail.append(f"summary<->dump key mismatch: {(m._merge != 'both').sum()}")
bad = m[((m.MAE - m.MAE_r).abs() > TOL) | ((m.RMSE - m.RMSE_r).abs() > TOL)
        | ((m.R2 - m.R2_r).abs() > TOL)]
if len(bad):
    fail.append(f"recompute mismatches: {len(bad)}")
print(f"1. independent recompute ({len(s)} rows): mismatches={len(bad)}")

# 2. row-set parity vs the Round 6 L0 dump
a = d[d.arm == "L0"].groupby(["pool", "seed", "cell"]).size()
b = l06.groupby(["pool", "seed", "cell"]).size()
j = pd.concat([a.rename("new"), b.rename("old")], axis=1)
if not (j.new == j.old).all():
    fail.append("row-set parity vs 6B dump")
print(f"2. row-set parity vs 6B dump ({len(j)} groups): {'OK' if (j.new == j.old).all() else 'FAIL'}")

# 3. held-out integrity
ho = s[s.arm != "L0"].apply(lambda r: r.test_cell in str(r.subset).split("|"), axis=1).sum()
if ho:
    fail.append(f"held-out violations: {ho}")
cells_u = set(s.test_cell.unique())
f_ok = s[s.arm == "FULL"].apply(
    lambda r: set(str(r.subset).split("|")) == cells_u - {r.test_cell}, axis=1).all()
if not f_ok:
    fail.append("FULL subset != 7 non-test cells")
print(f"3. held-out integrity: violations={ho}; FULL subset exact: {'OK' if f_ok else 'FAIL'}")

# 4. degenerate CAL identity fallback must equal L0 exactly
l0m = s[s.arm == "L0"].set_index(["pool", "seed", "test_cell"]).MAE
cal = s[s.arm.str.startswith("CAL")]
deg = cal[cal.cal_degenerate == True]  # noqa: E712
bad_deg = deg.apply(lambda r: abs(r.MAE - l0m.loc[(r.pool, r.seed, r.test_cell)]) > 1e-6,
                    axis=1).sum()
if bad_deg:
    fail.append(f"degenerate CAL fallback != L0: {bad_deg}")
print(f"4. degenerate CAL ({len(deg)}/{len(cal)}) fallback == L0 exact: violations={bad_deg}")

# 5. L0 backbone reproduction vs the Round 6 dump (per-row, all cycles)
a0 = d[d.arm == "L0"].sort_values(["pool", "seed", "cell", "cycle"]).reset_index(drop=True)
b0 = l06.sort_values(["pool", "seed", "cell", "cycle"]).reset_index(drop=True)
if not a0[["pool", "seed", "cell", "cycle"]].equals(b0[["pool", "seed", "cell", "cycle"]]):
    fail.append("L0 key alignment vs 6B dump")
mx = float((a0.yhat - b0.yhat).abs().max())
if mx > L0_TOL:
    fail.append(f"L0 reproduction |diff| {mx:.4f} > {L0_TOL}")
print(f"5. L0 vs Round 6 dump: max |yhat diff| = {mx:.4f} (tol {L0_TOL})")

print("\n=== LOOP CHECK:", "ALL PASS" if not fail else f"FAILURES: {fail}", "===")
sys.exit(0 if not fail else 1)
