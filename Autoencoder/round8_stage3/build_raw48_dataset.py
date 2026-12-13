# Step 0.1b — rebuild 48-pt Battery_impedance dataset + verification + 886-row SOH mapping
import scipy.io as sio, numpy as np, pandas as pd

BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]

# --- verification layer 1: re-extract rectified, compare ALL rows vs NASA's own export ---
nasa = pd.read_csv(f"{BASE}\\NASA_Impedance_Data.csv")
nasa["Battery_ID"] = nasa["Battery_ID"].astype(int); nasa["Cycle"] = nasa["Cycle"].astype("int64")
mine = []
for b, batt in enumerate(BATTS, start=1):
    cyc = sio.loadmat(f"{BASE}\\{batt}.mat", struct_as_record=False, squeeze_me=True)[batt].cycle
    for i, c in enumerate(cyc, start=1):
        if str(c.type) == "impedance":
            zr = np.atleast_1d(c.data.Rectified_Impedance).astype(complex)
            for p, z in enumerate(zr, start=1):
                mine.append((b, i, p, z.real, -z.imag))
mine = pd.DataFrame(mine, columns=["Battery_ID", "Cycle", "Point", "Re_Z", "Neg_Im_Z"])
# NASA CSV has no Point column (row order = point order); align positionally after sorting
nasa_s = nasa.sort_values(["Battery_ID", "Cycle"]).reset_index(drop=True)
mine_s = mine.sort_values(["Battery_ID", "Cycle", "Point"]).reset_index(drop=True)
# sanity: same multiset of (Battery, Cycle) groups and same per-cycle point counts
gc_n = nasa_s.groupby(["Battery_ID", "Cycle"]).size()
gc_m = mine_s.groupby(["Battery_ID", "Cycle"]).size()
aligned = (gc_n.index.equals(gc_m.index)) and (gc_n.values == gc_m.values).all()
if not aligned:
    raise SystemExit("ALIGNMENT FAIL: cycle/point structure differs from NASA CSV")
dmax = max(np.abs(mine_s.Re_Z.values - nasa_s.Re_Z.values).max(),
           np.abs(mine_s.Neg_Im_Z.values - nasa_s.Neg_Im_Z.values).max())
print(f"layer1: rect re-extraction vs NASA CSV — {len(mine_s)}/{len(nasa_s)} rows aligned, "
      f"max abs diff = {dmax:.3e} ({'PASS' if dmax < 1e-9 else 'CHECK'})")

# --- verification layer 2: raw internal consistency + Re/Rct relationship ---
raw_rows, label_rows = [], []
for b, batt in enumerate(BATTS, start=1):
    cyc = sio.loadmat(f"{BASE}\\{batt}.mat", struct_as_record=False, squeeze_me=True)[batt].cycle
    for i, c in enumerate(cyc, start=1):
        if str(c.type) != "impedance":
            continue
        d = c.data
        zb = np.atleast_1d(d.Battery_impedance).astype(complex)
        re_s = float(np.atleast_1d(d.Re)[0]); rct_s = float(np.atleast_1d(d.Rct)[0])
        remin = float(zb.real.min())
        raw_rows.append(dict(Battery=batt, Cycle=i, N=len(zb),
                             Re_scalar=re_s, Rct_scalar=rct_s, Zreal_min=remin,
                             Re_minus_Zreal_min=re_s - remin,
                             Zmax=float(np.abs(zb).max())))
        label_rows.append((b, i))
df_chk = pd.DataFrame(raw_rows)
df_chk.to_csv(f"{OUT}\\precheck_raw_consistency.csv", index=False)
print(f"layer2: Re - min(Re(Z)) — median={df_chk.Re_minus_Zreal_min.median():.4f} Ohm, "
      f"p5={df_chk.Re_minus_Zreal_min.quantile(.05):.4f}, p95={df_chk.Re_minus_Zreal_min.quantile(.95):.4f} "
      f"(property, not an assertion)")
print(f"layer2: |Z|max range {df_chk.Zmax.min():.3f}..{df_chk.Zmax.max():.3f} Ohm; all finite: "
      f"{bool(df_chk[['Re_scalar','Rct_scalar','Zreal_min']].notna().all().all())}")

# --- build 48-pt raw dataset (wide: Re_p1..Im_p48) + 886-row SOH mapping (tol<=3, causal) ---
rows = []
for b, batt in enumerate(BATTS, start=1):
    cyc = sio.loadmat(f"{BASE}\\{batt}.mat", struct_as_record=False, squeeze_me=True)[batt].cycle
    for i, c in enumerate(cyc, start=1):
        if str(c.type) == "impedance":
            zb = np.atleast_1d(c.data.Battery_impedance).astype(complex)
            rec = dict(Battery=batt, Battery_ID=b, Cycle=i)
            for p, z in enumerate(zb, start=1):
                rec[f"Re_p{p}"] = z.real; rec[f"Im_p{p}"] = z.imag
            rows.append(rec)
df48 = pd.DataFrame(rows)
df48.to_csv(f"{OUT}\\eis_raw48_dataset.csv", index=False)
print("raw48 dataset:", df48.shape, "-> eis_raw48_dataset.csv")

cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int); cap["Cycle"] = cap["Cycle"].astype("int64")
lab = df48[["Battery", "Battery_ID", "Cycle"]].copy()
lab["Cycle"] = lab["Cycle"].astype("int64")
# NOTE (2026-12-13): tolerance decided by DIRECT distance computation (check_tol.py):
# dist distribution = {1: 452, 2: 25, 3: 409, none: 1} -> tol=3 retains 886/887 (99.89%).
# The earlier merge_asof table (tol=2 -> 886) was wrong; superseded by direct computation.
out = []
for b in [1, 2, 3, 4]:
    bl = lab[lab.Battery_ID == b].sort_values("Cycle")
    bc = cap[cap.Battery_ID == b].sort_values("Cycle")
    mm = pd.merge_asof(bl, bc[["Cycle", "Capacity_Ah"]], on="Cycle", direction="backward", tolerance=3)
    mm["LabelDist"] = mm["Cycle"] - mm["Cycle_y"] if "Cycle_y" in mm else np.nan
    out.append(mm)
mapped = pd.concat(out).dropna(subset=["Capacity_Ah"])
mapped = mapped.rename(columns={"Cycle_y": "CapCycle"})
mapped["SOH_pct"] = mapped["Capacity_Ah"] / 2.0 * 100.0  # SOH = capacity / rated 2.0 Ah (NASA EOL = 30% fade)
mapped = mapped.merge(df48.drop(columns=["Battery_ID"]), on=["Battery", "Cycle"], how="left")
mapped.to_csv(f"{OUT}\\eis_soh_886.csv", index=False)
print(f"mapped labeled set: {mapped.shape} -> eis_soh_886.csv "
      f"(fallback {len(df48)-len(mapped)} spectrum, {100*(len(df48)-len(mapped))/len(df48):.2f}%)")
print("LabelDist distribution:", mapped.LabelDist.value_counts().sort_index().to_dict())
print("SOH_pct range:", round(mapped.SOH_pct.min(), 2), "-", round(mapped.SOH_pct.max(), 2),
      "| per battery:", mapped.Battery.value_counts().to_dict())
