# Fix numbering bug: regenerate step0 artifacts with 1-based cycle positions
# (precheck_step0.py used enumerate(cyc) 0-based; authoritative = 1-based, matches
#  NASA_Impedance_Data.csv [first impedance = cycle 41] and eis_raw48_dataset.csv)
import scipy.io as sio, numpy as np, pandas as pd
BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
BATTS = ["B0005", "B0006", "B0007", "B0018"]

rows_raw, rows_rect, rows_time = [], [], []
for b, batt in enumerate(BATTS, start=1):
    cyc = sio.loadmat(f"{BASE}\\{batt}.mat", struct_as_record=False, squeeze_me=True)[batt].cycle
    t_prev = None
    for i, c in enumerate(cyc, start=1):          # FIX: 1-based, consistent with NASA CSV
        if str(c.type) != "impedance":
            continue
        d = c.data
        zb = np.atleast_1d(d.Battery_impedance).astype(complex)
        zr = np.atleast_1d(d.Rectified_Impedance).astype(complex)
        tv = np.atleast_1d(c.time).astype(float)
        t_num = tv[0]*5359 + tv[1]*44641 + tv[2]*1440 + tv[3]*60 + tv[4] + tv[5]/60
        mono = "" if t_prev is None else ("OK" if t_num > t_prev else "NON_MONOTONIC")
        t_prev = t_num
        rows_time.append(dict(Battery=batt, Cycle=i, Date=str(tv[:3].astype(int)),
                              Monotonic=mono, Ambient=int(c.ambient_temperature)))
        drepr = np.diff(zb.real)
        rows_raw.append(dict(Battery=batt, Cycle=i, N=len(zb),
                             N_finite=int(np.isfinite(zb.real).sum() & np.isfinite(zb.imag).sum()),
                             N_nonzero=int((np.abs(zb) > 0).sum()),
                             NonMonotonicRe=int((drepr > 0).sum()),
                             Zmin=float(np.abs(zb).min()), Zmax=float(np.abs(zb).max()),
                             Re_scalar=float(np.atleast_1d(d.Re)[0]),
                             Rct_scalar=float(np.atleast_1d(d.Rct)[0])))
        drepr2 = np.diff(zr.real)
        corr = np.corrcoef(np.abs(zb[:39]), np.abs(zr))[0, 1] if np.isfinite(zr).all() else np.nan
        rows_rect.append(dict(Battery=batt, Cycle=i, N=len(zr),
                              N_finite=int(np.isfinite(zr.real).sum() & np.isfinite(zr.imag).sum()),
                              NonMonotonicRe=int((drepr2 > 0).sum()), A6_corr_abs_vs_raw=corr))
pd.DataFrame(rows_raw).to_csv(f"{OUT}\\precheck_spectra_raw.csv", index=False)
pd.DataFrame(rows_rect).to_csv(f"{OUT}\\precheck_spectra_rect.csv", index=False)
pd.DataFrame(rows_time).to_csv(f"{OUT}\\precheck_monotonic.csv", index=False)
chk = pd.DataFrame(rows_raw)[["Battery", "Cycle", "Re_scalar", "Rct_scalar", "Zreal_min",
                              "Re_minus_Zreal_min" if False else "Zmax"]]
chk["Re_minus_Zreal_min"] = chk.Re_scalar - chk.Zreal_min
chk.to_csv(f"{OUT}\\precheck_raw_consistency.csv", index=False)

# A6 divergence list with CORRECT cycles
div = pd.DataFrame(rows_rect)
low = div[div.A6_corr_abs_vs_raw < 0.5]
print("divergence rows:", len(low), "| B0005 cycles:", sorted(low[low.Battery=='B0005'].Cycle.tolist())[:6], "...")
# sanity: Re alignment — correlation of Re_scalar with the spectrum's low-freq real part
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
mrg = df48.merge(chk[["Battery","Cycle","Re_scalar"]], on=["Battery","Cycle"], how="left")
z1 = np.array([complex(r[f"Re_p1"], r[f"Im_p1"]) for _, r in mrg.iterrows()])
print("sanity corr(Re_scalar, Re(Z)@p1) after fix:", round(np.corrcoef(mrg.Re_scalar.values, z1.real)[0,1], 4))
print("monotonic violations:", int((pd.DataFrame(rows_time).Monotonic=="NON_MONOTONIC").sum()))
print("fallback candidates:", int(((pd.DataFrame(rows_raw).N_finite < pd.DataFrame(rows_raw).N) | (pd.DataFrame(rows_raw).N_nonzero < pd.DataFrame(rows_raw).N)).sum()))
