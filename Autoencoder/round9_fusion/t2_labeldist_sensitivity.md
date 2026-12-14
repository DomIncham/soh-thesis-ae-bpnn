# Round 9 Task 2 — EIS Label-Mapping Sensitivity (LabelDist ≤2 vs ≤3)

Executed 2026-12-14 (`t2_labeldist_sensitivity.py` → `t2_labeldist_sensitivity.csv`).
**No retraining** — slices of the saved Round 8 Step 4b matched predictions (npz) by
LabelDist stored per row in `eis_soh_886.csv`. Row identity/order verified
(npz `y` == 880-row SOH_pct, assertion PASS). Coverage: 880/880 rows labelled
(fallback 0.00%). Subset sizes labelled next to every metric.

Matched-set LabelDist distribution: {1: 449, 2: 25, 3: 406}.

## Pooled metrics (saved predictions, no new fitting)

| Subset (n) | Arm | R² | MAE | RMSE |
|---|---|---|---|---|
| ≤3, primary (n=880) | TD8 | 0.8839 | 2.528 | 3.207 |
| ≤3, primary (n=880) | PCA48 | 0.4702 | 5.477 | 6.849 |
| ≤3, primary (n=880) | PHYS | 0.4533 | 5.527 | 6.958 |
| ≤3, primary (n=880) | RAW48 | 0.4296 | 5.828 | 7.107 |
| ≤2 (n=474) | TD8 | 0.8813 | 2.558 | 3.221 |
| ≤2 (n=474) | PCA48 | 0.3769 | 5.871 | 7.380 |
| ≤2 (n=474) | PHYS | 0.4125 | 5.618 | 7.167 |
| ≤2 (n=474) | RAW48 | 0.3609 | 6.050 | 7.475 |
| ==1, tol=1 exact (n=449) | TD8 | 0.8818 | 2.547 | 3.232 |
| ==1, tol=1 exact (n=449) | PCA48 | 0.4233 | 5.714 | 7.137 |
| ==1, tol=1 exact (n=449) | PHYS | 0.4100 | 5.640 | 7.219 |
| ==1, tol=1 exact (n=449) | RAW48 | 0.3969 | 5.910 | 7.299 |

## Interpretation

- **TD8 is essentially insensitive to label tolerance** (R² 0.881–0.884 across all three
  subsets) — expected: TD features come from the same label-source discharge cycle.
- **Frequency arms degrade slightly when restricted to tighter (≤2 / ==1) label sets**
  (PHYS 0.453 → 0.413 → 0.410; PCA 0.470 → 0.377 → 0.423; RAW 0.430 → 0.361 → 0.397).
  Direction: looser tolerance does NOT mask a hidden frequency advantage — the tighter,
  cleaner label mapping is if anything slightly *worse* for frequency arms. No evidence
  that the Round 8 negative result for frequency representations is an artifact of the
  tol≤3 mapping.
- Per-battery MAE slices (TD8 vs PHYS within each subset) are in the CSV.
- Caveat: subsets are not independent batteries-stratified refits — this is a slicing
  of fixed predictions; per-fold R² on small slices unstable, MAE is the reliable view.

Verdict: **LabelDist ≤2 vs ≤3 does not change the ranking — TD8 dominates frequency
arms under every mapping** (Round 9 R9-C1 Task 2 answer).
