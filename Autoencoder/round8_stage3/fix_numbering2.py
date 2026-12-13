# Rebuild precheck_raw_consistency.csv (1-based) from the regenerated spectra_raw
import pandas as pd, numpy as np
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
r = pd.read_csv(f"{OUT}\\precheck_spectra_raw.csv")
c = r[["Battery", "Cycle", "Re_scalar", "Rct_scalar", "Zmin", "Zmax"]].copy()
c["Re_minus_Zmin"] = c.Re_scalar - c.Zmin
c.to_csv(f"{OUT}\\precheck_raw_consistency.csv", index=False)
df48 = pd.read_csv(f"{OUT}\\eis_raw48_dataset.csv")
mrg = df48.merge(c[["Battery", "Cycle", "Re_scalar"]], on=["Battery", "Cycle"], how="left")
z1 = np.array([complex(a, b) for a, b in zip(mrg.Re_p1, mrg.Im_p1)])
print("rows:", len(mrg), "| Re_scalar missing:", int(mrg.Re_scalar.isna().sum()))
print("sanity corr(Re_scalar, Re(Z)@p1):", round(np.corrcoef(mrg.Re_scalar.values, z1.real)[0, 1], 4))
div = pd.read_csv(f"{OUT}\\precheck_spectra_rect.csv")
low = div[div.A6_corr_abs_vs_raw < 0.5]
print("divergence rows:", len(low), "| B0005 cycles:", sorted(low[low.Battery == 'B0005'].Cycle.tolist())[:6], "...")
print("median A6 corr:", round(div.A6_corr_abs_vs_raw.median(), 4))
