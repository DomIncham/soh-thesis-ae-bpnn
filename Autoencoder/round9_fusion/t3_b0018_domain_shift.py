# Round 9 Task 3 — B0018 impedance-feature domain shift probe
# Descriptive only: compare the 15 physical impedance descriptors of B0018 vs the other
# three batteries WITHIN comparable SOH bins. Campaign split is a possible explanation,
# NOT an established cause (R9-C1 wording). No model, no exclusion.
# Stats per feature per bin: two-sample KS test + Cliff's delta (B0018 vs pooled others).
import numpy as np, pandas as pd
from scipy.stats import ks_2samp

R8 = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
R9 = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"

F = pd.read_csv(f"{R8}\\step3_phys_features_887.csv")
print("feature columns:", [c for c in F.columns if c not in
      ("Battery", "Battery_ID", "Cycle", "SOH_pct")][:20])

feats = [c for c in F.columns if c not in
         ("Battery", "Battery_ID", "Cycle", "SOH_pct", "LabelDist") and
         pd.api.types.is_numeric_dtype(F[c])]
print(f"using {len(feats)} numeric features")

# SOH/LabelDist from the verified 886-row label file (Battery+Cycle keys); 887 -> 886,
# 1 unlabeled spectrum excluded from binning (disclosed, fallback 1/887 = 0.11%)
L = pd.read_csv(f"{R8}\\eis_soh_886.csv")[["Battery", "Cycle", "SOH_pct"]]
n0 = len(F)
F = F.merge(L, on=["Battery", "Cycle"], how="left")
print(f"merge: {n0} -> {F.SOH_pct.notna().sum()} rows with SOH (1 excluded, fallback 0.11%)")

# SOH bins comparable across batteries
bins = [(80, 90, "80-90"), (90, 100, "90-100"), (100, 200, ">100 (early)")]
F["SOH_bin"] = pd.cut(F.SOH_pct, [80, 90, 100, 200], labels=["80-90", "90-100", ">100"], right=False)

def cliffs_delta(a, b):
    a, b = np.asarray(a), np.asarray(b)
    gt = sum((x > b).sum() for x in a); lt = sum((x < b).sum() for x in a)
    return (gt - lt) / (len(a) * len(b))

out, flagged = [], []
for bin_name in ["80-90", "90-100", ">100"]:
    sub = F[F.SOH_bin == bin_name]
    b18 = sub[sub.Battery == "B0018"]; oth = sub[sub.Battery != "B0018"]
    n18, noth = len(b18), len(oth)
    for f in feats:
        a, b = b18[f].values, oth[f].values
        a, b = a[np.isfinite(a)], b[np.isfinite(b)]
        if len(a) < 5 or len(b) < 5:
            continue
        ks = ks_2samp(a, b)
        d = cliffs_delta(a, b)
        # standardized mean difference for scale context
        sd = np.sqrt((a.var() + b.var()) / 2) or 1.0
        smd = (a.mean() - b.mean()) / sd
        out.append(dict(SOH_bin=bin_name, n_B0018=n18, n_others=noth, Feature=f,
                         KS_D=ks.statistic, KS_p=ks.pvalue, Cliff_delta=d, StdMeanDiff=smd))
        if ks.pvalue < 0.01 and abs(d) >= 0.474:  # large effect threshold
            flagged.append((bin_name, f, ks.statistic, ks.pvalue, d, smd))

res = pd.DataFrame(out)
res.to_csv(f"{R9}\\t3_b0018_domain_shift.csv", index=False)
print(f"\nrows: {len(res)}; B0018 n per bin:", F[F.Battery=='B0018'].SOH_bin.value_counts().to_dict())
print("\n=== LARGE SHIFT flags (KS p<0.01 AND |Cliff's delta|>=0.474) ===")
for row in flagged:
    print(f"  SOH {row[0]:>6} {row[1]:<14} D={row[2]:.3f} p={row[3]:.2e} delta={row[4]:+.3f} smd={row[5]:+.2f}")
print(f"\nflagged: {len(flagged)}/{len(res)} feature-bin tests")
top = res.reindex(res.KS_p.abs().argsort()).head(12)
print("\ntop-12 by KS p:\n", top.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
