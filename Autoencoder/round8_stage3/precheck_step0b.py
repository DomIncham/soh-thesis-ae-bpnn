# Step 0 fix: dtype fix for tolerance table + identify the A6 outlier spectrum
import scipy.io as sio, numpy as np, pandas as pd

BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]

df_rect = pd.read_csv(f"{OUT}\\precheck_spectra_rect.csv")
worst = df_rect.nsmallest(5, "A6_corr_abs_vs_raw")
print("worst A6 corr spectra:")
print(worst[["Battery", "Cycle", "A6_corr_abs_vs_raw"]].to_string(index=False))

# verify the worst one manually
b0, c0 = worst.iloc[0]["Battery"], int(worst.iloc[0]["Cycle"])
cyc = sio.loadmat(f"{BASE}\\{b0}.mat", struct_as_record=False, squeeze_me=True)[b0].cycle
imp = [c for c in cyc if str(c.type) == "impedance"]
d = imp[c0-1].data
zb = np.atleast_1d(d.Battery_impedance).astype(complex)
zr = np.atleast_1d(d.Rectified_Impedance).astype(complex)
print(f"\n{b0} imp-cycle {c0}: raw |Z| min/max = {np.abs(zb).min():.4f}/{np.abs(zb).max():.4f}; "
      f"rect |Z| min/max = {np.abs(zr).min():.4f}/{np.abs(zr).max():.4f}")
print("first 5 raw:", np.round(zb[:5], 4))
print("first 5 rect:", np.round(zr[:5], 4))

# tolerance table with dtype fix
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int)
cap["Cycle"] = cap["Cycle"].astype("int64")
df_raw = pd.read_csv(f"{OUT}\\precheck_spectra_raw.csv")
eis = df_raw[["Battery", "Cycle"]].copy()
eis["Battery_ID"] = eis["Battery"].map({"B0005": 1, "B0006": 2, "B0007": 3, "B0018": 4})
eis["Cycle"] = eis["Cycle"].astype("int64")
tol_rows = []
for tol in [0, 1, 2, 3, 5, 10]:
    matched = 0; per = {}
    for b_id in [1, 2, 3, 4]:
        be = eis[eis.Battery_ID == b_id].sort_values("Cycle")
        bc = cap[cap.Battery_ID == b_id].sort_values("Cycle")
        m = pd.merge_asof(be, bc[["Cycle", "Capacity_Ah"]], on="Cycle", direction="backward",
                          tolerance=tol if tol > 0 else None).dropna(subset=["Capacity_Ah"])
        matched += len(m); per[BATTS[b_id-1]] = len(m)
    tol_rows.append(dict(Tolerance=tol, Matched=matched, Total=len(eis),
                         Retention=f"{matched/len(eis):.2%}",
                         **{f"n_{k}": v for k, v in per.items()}))
df_tol = pd.DataFrame(tol_rows)
df_tol.to_csv(f"{OUT}\\precheck_tolerance.csv", index=False)
print("\ntolerance table:")
print(df_tol.to_string(index=False))
