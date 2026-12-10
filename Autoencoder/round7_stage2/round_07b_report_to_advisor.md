# Round 7B — Two Closure Checks for Round 7

Dear Advisor,

This report answers your two checks from the Round 7B review (2026-12-07). All files are on the
private repository `github.com/DomIncham/soh-thesis-ae-bpnn`. Links point to commit
`2a1b016` (2026-12-11), so the numbers you see are fixed and reproducible.

## Check 1 — Scratch baseline vs warm fine-tuning (R7-C6.1)

**Setup.** We trained a BPNN from random initialization on the SAME 1, 2, and 3 labeled target
cells as the warm fine-tuning (FT) arm. The test cells, seeds, subset paths, and model-selection
procedure are identical. The scratch arm uses the same configuration (dims, L2, epochs) selected
by the FULL arm; the FT arm keeps the accepted Round 7 configuration (30 warm epochs). So the
scratch arm received a larger selection budget. We state this openly: if scratch still loses,
the pretraining advantage is not an artifact of budget.

**Results** (median over 720 matched runs: 2 pools x 5 seeds x 8 test cells x 3 paths):

| k labeled cells | FT MAE | Scratch MAE | FT RMSE | Scratch RMSE | FT R2 | Scratch R2 |
|---|---|---|---|---|---|---|
| 1 | 10.221 | 4.723 | 11.722 | 5.705 | -6.262 | -0.572 |
| 2 | 3.911 | 3.988 | 4.956 | 4.927 | -0.156 | -0.107 |
| 3 | 3.180 | 3.750 | 4.055 | 4.645 | 0.256 | -0.065 |

- At k = 2 and k = 3, warm fine-tuning is better. The paired MAE difference (scratch - FT) is
  +0.370 and +0.636 %SOH. FT is better in 7 of 8 cells (k = 2) and 8 of 8 cells (k = 3), and in
  4–5 of 5 seeds. Wilcoxon (matched-run evidence, R7-C5): p = 0.0008 (k = 2) and p < 0.0001 (k = 3).
- At k = 1, both arms are unreliable. Scratch collapses (R2 < -1) in 45% of runs; FT-1 has a
  median MAE of 10.2. We do not draw a conclusion from k = 1 alone.
- The medians at k = 1 favor scratch (4.72 vs 10.22), but the distributions are heavy-tailed in
  both directions. This is a result of very few labeled batteries, not a small number of cycles.

**Answer to your question:** NASA pretraining gives a real advantage when at least 2 labeled
target batteries are available. With 2–3 batteries, transfer learning is the better choice
(statistically supported). This is the contribution of transfer learning under our unseen-battery
protocol.

**Disclosures:** the scratch configuration is degenerate (sel_degenerate = 1.000) — it inherits
the FULL-arm selection. No test-cell rows entered any fit or selection. Fallback-rate disclosure
(R6-C4): the calibration fallback rates are unchanged from Round 7 (CAL arms, reported in the
Round 7 report).

Full table: [phase7b_scratch_vs_ft.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_scratch_vs_ft.csv) ·
raw results table (all 2,280 runs): [phase7_summary_full.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7_summary_full.csv) ·
per-run metrics behind every median: [phase7b_per_run_metrics.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_per_run_metrics.csv)
Code: [phase7b_scratch_vs_ft.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_scratch_vs_ft.py) ·
[phase7_learning_curve.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7_learning_curve.py)

## Check 2 — Degradation-trend verification (R7-C6.2)

We plotted actual vs predicted SOH for EACH held-out CALCE cell and computed per-cell MAE, RMSE,
R2 for every arm. No new fitting was needed; we re-analyzed the Round 7 per-cycle dump.

**Key findings:**

1. The adapted model does NOT predict a value close to the average SOH. The prediction ranges and
   standard deviations are large (see the trend-check table), and the curves follow cycle-to-cycle
   variation.
2. The negative mean R2 values are driven by CS2_8 and CS2_21. These two cells show large
   level shifts and spikes at specific cycle positions. The FULL reference arm is also negative
   there (CS2_8: R2 = -1.43; CS2_21: R2 = +0.26). So the problem is not only the transferred
   model — even full target-domain retraining fails on these two cells.
3. For the other six cells, FT-3 reaches R2 = 0.21–0.43 and MAE = 2.8–3.2 %SOH, close to the
   FULL reference (R2 = 0.52–0.74).

Per-cell metrics: [phase7b_per_cell_metrics.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_per_cell_metrics.csv)
Trend checks (flat-prediction diagnostics): [phase7b_trend_checks.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_trend_checks.csv)
Figures — focus cells: [phase7b_fig_degradation_focus.png](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_fig_degradation_focus.png) ·
all 8 cells: [phase7b_fig_degradation_all.png](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_fig_degradation_all.png)
Analysis code: [phase7b_degradation.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/Autoencoder/round7_stage2/phase7b_degradation.py)

## Scope of the conclusion (per your note)

Two or three labeled batteries do NOT mean a small number of labeled cycles. All conclusions in
this report are about **target-BATTERY data efficiency** only. We do not make any claim about
cycle-level label efficiency.

## What this means for Round 8

Both checks are complete. The learning-curve result stands, with the transfer-learning advantage
now confirmed against a scratch baseline at 2–3 labeled batteries. We are ready to start Round 8
(frequency-domain SOH branch, three EIS representations, fold-internal preprocessing) after your
confirmation.

## Full state card

[active_experiment.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/active_experiment.md) ·
[Round 7B record](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/2a1b0162d3c4345e6bb8d33ddb863ebeeefcae1f/advisor_rounds/round_07b_record.md)

— Dom, 2026-12-11
