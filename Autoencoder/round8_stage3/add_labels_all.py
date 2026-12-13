# Fix: advisor-required labels on ALL results CSVs (per-arm proxy labels correct)
import pandas as pd
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
COMMON = dict(
    Protocol="nested LOBO rotated battery-wise; scaler/PCA/selection fit inside training folds only",
    Seeds="42,7,2026 (final refit averaged)",
    Units="MAE/RMSE in SOH percentage points; R2 unitless",
    FallbackRate="see per-file notes below",
)
LABELS = {
    "step1_raw_eis_lobo_results.csv": dict(RowSet="eis_soh_886 (raw .mat indices, label tol<=3, causal)",
        FallbackRate="0.00% (0 of 887 spectra excluded)",
        ProxyLabels="EIS arm: no discharge-duration/cycle-number-style proxy features"),
    "step2_pca_eis_lobo_results.csv": dict(RowSet="eis_soh_886 (raw .mat indices, label tol<=3, causal)",
        FallbackRate="0.00% (0 of 887 spectra excluded)",
        ProxyLabels="EIS arm: no discharge-duration/cycle-number-style proxy features"),
    "step3_phys_eis_lobo_results.csv": dict(RowSet="eis_soh_886 (raw .mat indices, label tol<=3, causal)",
        FallbackRate="0.00%",
        ProxyLabels="EIS arm: no proxy features; Re/Rct from NASA-estimated scalars (disclosed)"),
    "step4_td_matched_results.csv": dict(RowSet="880 rows (886 minus 6 with NaN ic_peak_V, fallback 0.68%)",
        FallbackRate="0.68% (6 of 886 rows discarded, disclosed)",
        ProxyLabels="TD-Clean-8 = proxy-free Clean-6 (dis_duration & dis_mean_V EXCLUDED) + BORDERLINE cc_dur/cv_dur (R2(cap) 0.55-0.65, disclosed) + charge features t_40_41/ic_peak_V (advisor 5.1 SAFE)"),
    "step4b_matched_880_results.csv": dict(RowSet="880 rows identical across all 4 arms (matched rule)",
        FallbackRate="0.68% (6 rows dropped before matching; identical for all arms)",
        ProxyLabels="TD8: Clean-6 proxy-free + BORDERLINE cc_dur/cv_dur (disclosed) + t_40_41/ic_peak_V; RAW48/PCA48/PHYS: no proxy features"),
    "step5_slices_results.csv": dict(RowSet="880 rows, slices of step4b matched predictions (no retraining)",
        FallbackRate="0.68% (as step4b)",
        ProxyLabels="per-arm as step4b: TD8 has borderline cc_dur/cv_dur (disclosed); freq arms proxy-free"),
    "step6_arm_summary.csv": dict(RowSet="880 rows matched (from step4b)",
        FallbackRate="0.68% (as step4b)",
        ProxyLabels="per-arm as step4b"),
}
for f, lab in LABELS.items():
    d = pd.read_csv(f"{OUT}\\{f}")
    for k, v in {**COMMON, **lab}.items():
        d[k] = v
    d.to_csv(f"{OUT}\\{f}", index=False)
    print(f, "->", len(d.columns), "cols")
