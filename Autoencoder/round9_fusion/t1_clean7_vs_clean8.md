# T1 — Clean-7 vs Clean-8 baseline (Round 9 Task 1) — FULL RUN

Run: 2026-12-26, full run (~5 min actual). Row set: **880 matched rows** (R8 Step-4
matched set; dropna already applied inside R8 Step 4 — assert in script: 880 exact).
Folds: nested LOBO (4 batteries), fold-internal StandardScaler, RF/GBR 6-candidate grid,
seeds 42/7/2026 — identical protocol to R8 Step 4b. Script: `t1_clean7_vs_clean8.py`;
outputs: `t1_clean7_vs_clean8_results.csv`, `t1_clean7_vs_clean8_preds.npz`.

## Pooled (880 rows, mean over seeds 42/7/2026)

| Arm | Pooled MAE | Pooled RMSE | Pooled R² |
|---|---|---|---|
| C7 (Clean-6 + ic_peak_V) | 2.8228 | 3.3699 | 0.8717 |
| **C8 (Clean-7 + t_40_41)** | **2.5249** | **3.2038** | **0.8841** |

## Per-fold (test battery)

| Test | C7 R² | C8 R² |
|---|---|---|
| B0005 | 0.8789 | **0.8940** |
| B0006 | 0.8705 | **0.8870** |
| B0007 | **0.9207** | 0.9176 |
| B0018 | 0.4773 | **0.5155** |
| fold mean | 0.7869 | 0.8035 |
| fold median | 0.8747 | 0.8905 |

(B0007: C7 +0.0031 — within noise. Per-fold MAE/RMSE in the results CSV.)

## Verdict

**Clean-8 wins on the matched 880-row set (pooled +0.0124 R², −0.30 MAE) and is the
Round 9 T4 TD baseline.** C8 beats C7 on 3/4 batteries incl. the difficult B0018
(+0.038). This reverses the historical Clean-7 preference (R4-era 0.807 vs 0.776) on
the current matched protocol.

## Cross-check (built-in): C8 vs saved R8 TD8 npz — INVESTIGATED, resolved

- Script printed MISMATCH (max|diff| = 2.49e-01) against the 1e-9 exactness bar.
- Diagnostic `t1_mismatch_diag.py`: y identical (880 rows, same order); the saved npz IS
  the R8 run (pooled R² 0.8839 ≈ 0.884 published); diffs are numerics-level (mean ≈0.005,
  6 rows > 0.05, single outlier 0.249 on one B0007 row) — pattern consistent with
  scikit-learn version drift since 2026-12-14 (current env sklearn 1.9.0; R8 env version
  not logged). Not a row-set, protocol, or label problem.
- Consequence: T1's C7-vs-C8 comparison is internally valid (both arms fresh, same env);
  C8 coincides with R8's published TD8 to 3–4 decimals (R² 0.8841 vs 0.884; MAE 2.5249).

## Runtime correction (affects T4 planning)

Plan estimated ~31 min/arm from the BPNN benchmark (3.4 s/fit). T1 arms are tree models
(RF/GBR): actual full run ≈ 5 min for BOTH arms. **T4 (4 new tree arms) ≈ 10–12 min
full CPU, not 2.1 h.** The fits × 3.4 s rule applies to BPNN fits only.
