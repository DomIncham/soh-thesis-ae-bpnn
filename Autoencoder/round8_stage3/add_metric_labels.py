# Add advisor-required labels to every metric table (row-set, protocol, units, fallback)
# Rule: "Preserve row-set, unit, protocol, feature set, and proxy labels next to every metric."
import pandas as pd
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
META = dict(
    RowSet="eis_soh_886 (raw .mat indices, causal tol<=3, LabelDist stored)",
    Protocol="nested LOBO rotated battery-wise; scaler/PCA/selection fit inside training folds only",
    Seeds="42,7,2026 (final refit averaged)",
    Units="MAE/RMSE in SOH percentage points; R2 unitless",
    FallbackRate="0.00% (0 of 887 spectra excluded; 1 spectrum unmapped by design)",
    ProxyPolicy="no discharge-duration/cycle-number-style proxy features in EIS arms",
)
for f in ["step1_raw_eis_lobo_results.csv", "step2_pca_eis_lobo_results.csv",
          "step3_phys_eis_lobo_results.csv"]:
    df = pd.read_csv(f"{OUT}\\{f}")
    for k, v in META.items():
        df[k] = v
    df.to_csv(f"{OUT}\\{f}", index=False)
    print(f, "->", len(df.columns), "cols (metadata appended)")
