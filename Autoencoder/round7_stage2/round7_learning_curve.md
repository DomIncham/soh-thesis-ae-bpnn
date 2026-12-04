# Round 7 (Stage 2): How Many Labeled Target Cells Does Warm Fine-Tuning Need?

## 1. Question and design

This report answers the question from the Round 6B review: how much labeled target-domain
data does the model need? I kept the model, the feature set, and the validation protocol
fixed. I changed one factor: the number of labeled target cells (0, 1, 2, 3, and all 7).

- Target data: 8 CALCE cells, 4,922 cycles. Source data: NASA (pools "room" and "all13").
- Arms:
  - 0 cells: zero-shot transfer (frozen NASA model, no target labels).
  - 1, 2, 3 cells: warm fine-tuning, 30 epochs, source normalisation frozen. This is the
    method selected after the Round 6B review.
  - 7 cells: training from scratch on the 7 cells that are not the test cell. This is the
    reference upper bound.
  - output calibration (y = a*yhat + b on the same labeled cells, no weight change): kept
    as a reference at every level, per the roadmap document.
- For each test cell I drew 3 random subsets of the other 7 cells (multi-split), so the
  result does not rest on one convenient calibration cell.
- The test cell never enters fitting, selection, or calibration. A loop check over all
  1,560 runs found 0 violations of this rule.
- FULL training uses CALCE data alone, so it does not depend on the source pool. I computed
  it once per (seed, test cell) and used the same value for both pools.
- Total: 1,560 runs = 80 zero-shot + 3 x 240 fine-tuning + 3 x 240 calibration + 40 FULL.
  Units: 4,922 unique cycles; 959,790 prediction rows across the dumps.

## 2. Learning curve (main result, MAE in %SOH, run level)

| Level | Labels used | Weights updated | MAE mean | MAE median | MAE reduction vs zero-shot (median) | Gap closed toward FULL (median) |
|---|---|---|---|---|---|---|
| 0 (zero-shot) | 0 cells | no | 24.640 | 20.988 | (reference) | (reference) |
| 1 | 1 cell | yes | 13.949 | 10.221 | 41.7% | 50.5% |
| 2 | 2 cells | yes | 6.380 | 3.911 | 76.6% | 90.1% |
| 3 | 3 cells | yes | 4.378 | 3.180 | 81.4% | 95.7% |
| FULL | 7 cells | yes (from scratch) | 2.674 | 2.538 | (upper bound) | (upper bound) |

RMSE and R2 for the same runs: L0 25.546 / -28.281 (mean); FT-2 7.502 / -7.248; FT-3 5.518 /
-4.868; FULL 3.253 / 0.208. Mean and median are both given because some folds are unstable.

Figure: [phase7_fig_learning_curve.png](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_fig_learning_curve.png)

## 3. Effect size and consistency (primary evidence, R7-C5)

Per the review rule, the primary evidence is effect size plus agreement across cells and
seeds. The p-value is read as paired evidence from repeated combinations, not as a sample
of independent batteries.

| Level | Median paired MAE change vs zero-shot | Runs better than zero-shot | Cells | Seeds | Median paired MAE change vs FULL | Runs better than FULL |
|---|---|---|---|---|---|---|
| 1 | -9.057 | 224 of 240 | 8 of 8 | 5 of 5 | +6.792 | 10 of 240 |
| 2 | -13.089 | 221 of 240 | 8 of 8 | 5 of 5 | +1.394 | 19 of 240 |
| 3 | -13.736 | 224 of 240 | 8 of 8 | 5 of 5 | +0.727 | 33 of 240 |

With 2 labeled cells the median error drops by 13.089 %SOH against zero-shot, and all 8
test cells and all 5 seeds agree in direction. Wilcoxon signed-rank, paired at run level:
level 1 p = 6.5e-38, level 2 p = 1.3e-38, level 3 p = 3.2e-39.

## 4. Per-cell detail and the two hard cells

Median gap closed toward FULL, per test cell:

- 2 cells: CS2_33 89.7, CS2_34 90.2, CS2_35 94.2, CS2_36 96.1, CS2_37 91.1, CS2_38 93.2,
  CS2_8 64.1, CS2_21 36.0 (percent).
- 3 cells: CS2_8 rises to 81.5 and CS2_21 to 46.8.

CS2_21 and CS2_8 stay behind. These are the same two cells with the smallest zero-shot
feature-support overlap recorded in Round 6. With 3 labeled cells, CS2_8 reaches the
80 to 90 percent band; CS2_21 does not. I read this as a data-support limit, not a
protocol error.

## 5. Answer to the Round 7 question

- 2 labeled target cells close 90.1 percent of the gap between zero-shot and full training
  (median). This is inside the 80 to 90 percent band. 3 cells close 95.7 percent.
- Decision point: warm fine-tuning with 2 to 3 labeled cells. 2 cells give the best
  balance of data cost and accuracy on 6 of 8 cells; 3 cells are the safer choice when the
  set contains cells like CS2_21 or CS2_8. Zero-shot is not viable (median MAE 20.988), and
  full retraining of every cell is not needed.

## 6. Calibration reference (roadmap item; 0 NN fits; FT stays the primary method)

| Arm | Runs | MAE median | MAE mean | Degenerate rate |
|---|---|---|---|---|
| CAL-1 | 240 | 14.269 | 17.598 | 60.8% |
| CAL-2 | 240 | 4.329 | 9.699 | 29.2% |
| CAL-3 | 240 | 3.963 | 9.040 | 19.2% |

Calibration gets better with more cells, but warm fine-tuning stays ahead at every level
(2 cells: 3.911 vs 4.329; 3 cells: 3.180 vs 3.963) and has no degenerate runs, while
60.8 percent of 1-cell calibrations are degenerate and fall back to the zero-shot line.
This matches the Round 6B result with the fixed strategy.

## 7. Data cost

| Level | Labeled cells | Labeled cycles (per run, median) | Fit time (total) |
|---|---|---|---|
| 1 | 1 | 468 | 0.04 h |
| 2 | 2 | 945 | 0.09 h |
| 3 | 3 | 1,422 | 0.24 h |
| FULL | 7 | 4,186 to 4,454 | 7.97 h |

## 8. Fallback and stability disclosure (R6-C4)

- Backbone selection degeneracy (a flag carried since Round 5) affects 1,256 of 1,560 runs
  (80.5 percent). Per the standing rule it is disclosed here, not filtered.
- Warm fine-tuning diverged runs: 0 of 720. Degenerate calibrations fall back to the
  identity line (a = 1, b = 0) and then equal the zero-shot result (262 of 262 cases
  checked, 0 violations).
- FULL is pool-invariant by construction: it trains on CALCE data alone, so no source-pool
  input enters its selection or fitting. It is computed once per (seed, test cell) and
  joined to both pools.

## 9. Checks I ran

- Loop check over the full run (6 checks): run structure, metric recompute from the
  per-cycle dump (0 of 1,560 rows differ), row-set parity with the Round 6 dump (80 of 80
  groups), held-out rule (0 violations), calibration fallback exactness, and backbone
  reproduction: the zero-shot predictions match the Round 6 dump with a max difference of
  0.0000 over all 49,220 rows. One earlier probe run showed a difference of 0.0027 %SOH
  from CPU float noise; this is inside the 0.0219 tolerance stated in Round 6B.
- Report verifier: every number in this report was re-derived from the result CSVs and
  asserted. Status: PASS.

## 10. Files and evidence (GitHub)

- [round7_learning_curve.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_learning_curve.py) (experiment script),
- [phase7_analysis.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_analysis.py) (analysis),
- [phase7_verify.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_verify.py) (loop check),
- [phase7_report_verify.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_report_verify.py) (report verifier),
- [phase7_learning_curve_table.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_learning_curve_table.csv) (learning-curve table),
- [phase7_consistency.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_consistency.csv) (effect size and consistency),
- [phase7_cal_reference.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_cal_reference.csv) (calibration reference),
- [phase7_summary_full.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_summary_full.csv) (run summary, 1,560 rows),
- [phase7_preds_dump_full.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/phase7_preds_dump_full.csv) (per-cycle predictions),
- [full_run.log](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/full_run.log) (run log),
- [round7_stage2_work_plan.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/Autoencoder/round7_stage2/round7_stage2_work_plan.md) (PAEV plan),
- [round_07_record.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/main/advisor_rounds/round_07_record.md) (round record).

## 11. Next step

If this result is acceptable, the next step is Stage 3 (Round 8, the frequency-domain
branch) under the same validation rules, starting with simple representations (raw EIS,
PCA-reduced EIS, compact impedance features). A negative result there is acceptable and
will be reported as it is.
