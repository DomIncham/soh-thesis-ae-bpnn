# T2b — Retrained-on-≤2 check (Round 9 amendment A2) — FULL RUN

Run: 2026-12-31, full. Row set: **LabelDist≤2 subset of the matched 880 → 474 rows**
(LabelDist counts {1: 449, 2: 25}; per-battery n A5: B0005/06/07 = 142, B0018 = 142→48
— every battery ≥5 rows, per-battery view allowed). Protocol: nested LOBO within the
subset (3 inner folds over remaining batteries), same RF/GBR grid + seeds 42/7/2026;
PCA96 n_comp fold-internal (A6 disclosure). Outputs `t2b_retrain_le2_results.csv`,
`_preds.npz`.

## Pooled (474 rows, in-subset LOBO, seed-mean; per-seed spread A3)

| Arm | Pooled R² | [spread] | fold-MAE mean/median | fold-R² mean/median |
|---|---|---|---|---|
| PHYS17 retrained-≤2 | 0.3228 | [0.3200–0.3240] | — | 0.2074 / 0.2923 |
| PCA96 retrained-≤2 | 0.3665 | [0.3423–0.3798] | — | 0.1376 / 0.3166 |

Per-fold R²: PHYS17 = B0005 .3703, B0006 .2142, B0007 .5056, B0018 −.2607;
PCA96 = B0005 .1967, B0006 (not printed per-fold here — CSV), B0007 .4366, B0018 −.6255.

## Verdict — Task 2 now closed from BOTH sides

- Evaluation side (T2): slicing saved R8 preds, TD8 0.881–0.884 vs PHYS 0.410–0.453
  across ==1/≤2/≤3 — tighter label mapping does NOT unmask a frequency advantage.
- Retraining side (T2b, this run): retraining the frequency arms on ≤2 data only still
  gives PHYS17 0.3228 / PCA96 0.3665 pooled — below their ≤3-trained sliced values
  (PHYS ≤2 slice was 0.413), and far below TD8 (0.882 on the same subset). Retraining
  made the frequency arms slightly worse, not better.
- **Conclusion: LabelDist ≤2 vs ≤3 sensitivity is negative for a frequency advantage
  from both the evaluation and retraining sides. R9-C1 Task 2 CLOSED (negative).**
