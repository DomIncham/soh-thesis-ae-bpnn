# Round 8 Step 0 — EIS consistency pre-check (measurements/conditions/SOH labels)
# Outputs: precheck_spectra_raw.csv, precheck_spectra_rect.csv, precheck_tolerance.csv,
#          precheck_monotonic.csv, precheck_report.md (summary written separately)
import scipy.io as sio, numpy as np, pandas as pd

BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]

rows_raw, rows_rect, rows_time = [], [], []
for b, batt in enumerate(BATTS, start=1):
    cyc = sio.loadmat(f"{BASE}\\{batt}.mat", struct_as_record=False, squeeze_me=True)[batt].cycle
    imp_idx = [i for i, c in enumerate(cyc) if str(c.type) == "impedance"]
    t_prev = None
    for k, i in enumerate(imp_idx, start=1):
        d = cyc[i].data
        zb = np.atleast_1d(d.Battery_impedance).astype(complex)
        zr = np.atleast_1d(d.Rectified_Impedance).astype(complex)
        tv = np.atleast_1d(cyc[i].time).astype(float)
        t_num = tv[0]*5359 + tv[1]*44641 + tv[2]*1440 + tv[3]*60 + tv[4] + tv[5]/60  # datevec -> minutes
        mono = "" if t_prev is None else ("OK" if t_num > t_prev else "NON_MONOTONIC")
        t_prev = t_num
        rows_time.append(dict(Battery=batt, ImpCycle=k, Date=str(tv[:3].astype(int)), Monotonic=mono,
                              Ambient=int(cyc[i].ambient_temperature)))
        # raw 48-pt audit
        n_finite_raw = int(np.isfinite(zb.real).sum() & np.isfinite(zb.imag).sum())
        nz_raw = int((np.abs(zb) > 0).sum())
        drepr = np.diff(zb.real)
        rows_raw.append(dict(Battery=batt, Cycle=i, N=len(zb), N_finite=n_finite_raw,
                             N_nonzero=nz_raw, NonMonotonicRe=int((drepr > 0).sum()),
                             Zmin=float(np.abs(zb).min()), Zmax=float(np.abs(zb).max()),
                             Re_scalar=float(np.atleast_1d(d.Re)[0]), Rct_scalar=float(np.atleast_1d(d.Rct)[0])))
        # rectified 39-pt audit (first 39 points of raw for A6 comparison)
        n_finite_r = int(np.isfinite(zr.real).sum() & np.isfinite(zr.imag).sum())
        drepr2 = np.diff(zr.real)
        corr = np.corrcoef(np.abs(zb[:39]), np.abs(zr))[0, 1] if np.isfinite(zr).all() else np.nan
        rows_rect.append(dict(Battery=batt, Cycle=i, N=len(zr), N_finite=n_finite_r,
                              NonMonotonicRe=int((drepr2 > 0).sum()), A6_corr_abs_vs_raw=corr))

df_raw, df_rect, df_time = pd.DataFrame(rows_raw), pd.DataFrame(rows_rect), pd.DataFrame(rows_time)
df_raw.to_csv(f"{OUT}\\precheck_spectra_raw.csv", index=False)
df_rect.to_csv(f"{OUT}\\precheck_spectra_rect.csv", index=False)
df_time.to_csv(f"{OUT}\\precheck_monotonic.csv", index=False)

# --- 0.1 summary stats + fallback rates ---
tot = len(df_raw)
bad_raw = int(((df_raw.N_finite < df_raw.N) | (df_raw.N_nonzero < df_raw.N)).sum())
bad_rect = int((df_rect.N_finite < df_rect.N).sum())
print(f"spectra: {tot} (raw) / {len(df_rect)} (rect)")
print(f"raw fallback candidates (non-finite or zero-|Z|): {bad_raw} ({bad_raw/tot:.2%})")
print(f"rect fallback candidates (non-finite): {bad_rect} ({bad_rect/tot:.2%})")
print("raw N distribution:", df_raw.N.value_counts().to_dict())
print("A6 corr |Z| raw vs rect (first 39 pts): mean=%.4f min=%.4f" % (
    df_rect.A6_corr_abs_vs_raw.mean(), df_rect.A6_corr_abs_vs_raw.min()))
print("Re/Rct scalar coverage: missing =", int(df_raw.Re_scalar.isna().sum() + df_raw.Rct_scalar.isna().sum()))
print("monotonic violations:", int((df_time.Monotonic == "NON_MONOTONIC").sum()))
print("ambient temps:", df_time.Ambient.unique().tolist())

# --- 0.3 SOH label mapping (tolerance sensitivity, causal backward) ---
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int)
cap["Cycle"] = cap["Cycle"].astype(int)
eis = df_raw[["Battery", "Cycle"]].copy()
eis["Battery_ID"] = eis["Battery"].map({"B0005": 1, "B0006": 2, "B0007": 3, "B0018": 4})
eis = eis.rename(columns={"Battery": "Batt_name"})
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
                         Retention=f"{matched/len(eis):.2%}", **{f"n_{k}": v for k, v in per.items()}))
df_tol = pd.DataFrame(tol_rows)
df_tol.to_csv(f"{OUT}\\precheck_tolerance.csv", index=False)
print("\ntolerance table:")
print(df_tol.to_string(index=False))
