# Round 7 (Stage 2) - Target-Data-Efficient Transfer Learning: Learning-Curve Report

- Advisor sources: `Round 7 Advisor Comment.txt` (2026-11-17) + roadmap PDF STAGE 2;
  transcribed as R7-C2/R7-C5 in `advisor_directives.md`.
- Work plan: `round7_stage2_work_plan.md` (PAEV, approved by Dom 2026-11-17; decision A at P7-2).
- Script: `phase7_learning_curve.py`; run log: `full_run.log`; loop check: `phase7_verify.py`
  (ALL PASS 2026-12-04, commit `449ca74`); analysis: `phase7_analysis.py`.

## 1. Protocol (fixed; the only changing factor is the amount of target-domain data)

- Feature set: Clean-5T `{dis_V_slope, cc_dur, cv_dur, cv_I_slope, ic_peak_V}`; BPNN cfg grid and
  5 seeds identical to Round 5/6; pools room/all13 (NASA source); 8 CALCE cells as the target domain.
- Arms per (pool, seed, held-out test cell): L0 zero-shot (frozen NASA backbone); FT-k = warm
  fine-tuning (30 epochs, frozen source normalisation) on k labeled target cells (k = 1, 2, 3),
  3 random subset paths per test cell (multi-split, R = 3); FULL = from-scratch supervised training
  on the 7 non-test cells with the phase5 within-arm selection protocol (reference upper bound).
- Held-out rule: test-cell rows never enter adaptation, selection, or calibration (loop-checked,
  0 violations). Calibration-only (y = a*yhat + b on the same k labeled cells, 0 NN fits) is
  carried as a labeled reference arm per the roadmap PDF; FT is the primary strategy per the
  advisor letter of 2026-11-17.
- Run count: 1,560 runs = 80 L0 + 3 x 240 FT + 3 x 240 CAL + 40 FULL. Statistics are run-level;
  runs are repeated combinations of pools, seeds, and cells, NOT independent batteries (R7-C5).
- Data units: 4,922 unique battery cycles; 959,790 prediction instances across dumps.

## 2. Learning curve (MAE %SOH; mean and median reported; run-level)

| Arm | Labels used | Weights updated | MAE mean | MAE median | RMSE mean | RMSE median | R2 mean | R2 median | MAE reduction vs matched L0 (median) | Gap closed toward FULL (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 0 cells | no | 24.640 | 20.988 | 25.546 | 21.323 | -48.760 | -28.281 | (reference) | (reference) |
| FT-1 | 1 cell | yes | 13.949 | 10.221 | 14.966 | 11.722 | -21.464 | -6.262 | 41.7% | 50.5% |
| FT-2 | 2 cells | yes | 6.380 | 3.911 | 7.502 | 4.956 | -7.248 | -0.156 | 76.6% | 90.1% |
| FT-3 | 3 cells | yes | 4.378 | 3.180 | 5.518 | 4.055 | -4.868 | 0.256 | 81.4% | 95.7% |
| FULL | 7 cells (all non-test) | yes (trained from scratch) | 2.674 | 2.538 | 3.253 | 2.972 | 0.208 | 0.581 | (upper bound) | (upper bound) |

Figure: `phase7_fig_learning_curve.png` (median curve + per-cell spaghetti + recovery panel).

## 3. Effect size and consistency (R7-C5 rule; run-level, n = 240 per level)

| Arm | Median delta MAE vs L0 | Improved vs L0 | Cells improved | Seeds improved | Median delta MAE vs FULL | Runs beating FULL |
|---|---|---|---|---|---|---|
| FT-1 | -9.057 | 224/240 | 8/8 | 5/5 | +6.792 | 10/240 |
| FT-2 | -13.089 | 221/240 | 8/8 | 5/5 | +1.394 | 19/240 |
| FT-3 | -13.736 | 224/240 | 8/8 | 5/5 | +0.727 | 33/240 |

The improvement over zero-shot is large in magnitude and consistent across all 8 test cells and
all 5 seeds at every level. Warm fine-tuning rarely beats full target-domain retraining
(10-33 of 240 runs), which is the expected order of things: FULL is the reference upper bound.

## 4. Answer to the target-data question

- At the run-median level, 2 labeled target cells (FT-2) close 90.1% of the gap toward full
  target-domain retraining and 3 cells close 95.7%. The advisor's 80-90% band is reached at
  level 2 by the median statistic.
- This median statement is NOT uniform across cells. Per-cell median gap closed toward FULL:
  FT-2: CS2_33 89.7, CS2_34 90.2, CS2_35 94.2, CS2_36 96.1, CS2_37 91.1, CS2_38 93.2,
  CS2_8 64.1, CS2_21 36.0. FT-3 lifts CS2_8 to 81.5 and CS2_21 to 46.8. The two hard cells
  (CS2_21, CS2_8) are the same cells with the smallest zero-shot support overlap documented in
  Round 6; their remaining gap is a data-support limitation, not a protocol artifact.
- Decision point (roadmap STAGE 2): the best balance of target-data demand, stability, and
  accuracy is warm fine-tuning with 2-3 labeled target cells. FT-2 already sits in the 80-90%
  band on 6 of 8 cells; FT-3 is the safer choice if the deployed fleet contains cells like
  CS2_21 or CS2_8. Zero cells is not viable (L0 median MAE 20.988), and full retraining of every
  cell is unnecessary on this pool.

## 5. Calibration reference (roadmap PDF bullet; 0 NN fits; FT remains the primary method)

| Arm | Runs | MAE median | MAE mean | Degenerate rate |
|---|---|---|---|---|
| CAL-1 | 240 | 14.269 | 17.598 | 60.8% |
| CAL-2 | 240 | 4.329 | 9.699 | 29.2% |
| CAL-3 | 240 | 3.963 | 9.040 | 19.2% |

Calibration-only improves as labeled cells increase and degeneracy falls, but it stays at or
behind the warm-FT arm at every level (FT-2 median 3.911 vs CAL-2 4.329; FT-3 3.180 vs CAL-3
3.963) and its degenerate rate remains high at 1 cell. This replicates the Round 6B verdict:
warm fine-tuning carries the gain.

## 6. Disclosures

- FULL is pool-invariant by construction (trained only on CALCE data; no NASA input enters its
  selection or fitting), so it is computed once per (seed, test cell) with pool = "shared" and
  joined to both pools at analysis time (decision A, P7-2 2026-11-17).
- Backbone reproduction: the in-script L0 predictions match the Round 6 dump at max
  |yhat diff| = 0.0000 over all 49,220 rows (tolerance 0.0219-0.05; a probe run measured 0.0027,
  attributable to CPU multithread float non-determinism, within the disclosed tolerance).
- Backbone selection degeneracy (sel_degenerate) affects 80.5% of runs (1,256/1,560; FULL 100%),
  the same phenomenon recorded in Rounds 5/6; per the standing rule it is disclosed, not filtered.
- Warm-FT diverged runs: 0 of 720. CAL degenerate runs fall back to identity (a = 1, b = 0) and
  then equal L0 exactly (loop-checked, 0 violations).
- Statistics are run-level on repeated combinations (R7-C5): direction counts and median paired
  deltas are the primary evidence; no p-value is sold as evidence from independent batteries.
- All fitting is free of test-cell rows (asserted in-script and loop-checked); the validation
  protocol, feature set, and model are identical across levels.
