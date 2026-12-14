# Round 9 Record — Controlled Feature-Level Fusion (Stage 4)

Status: **PLANNING** — advisor comment received 2026-12-13, transcribed as R9-C1 in
`advisor_directives.md`. No PAEV plan drafted yet; no Round 9 work executed.
Next session: draft the Round 9 PAEV plan covering all five tasks, present for approval.

Source: `Comment Prof and Report/Comment Prof/Round 9 Advisor Comment .txt`
(received 2026-12-13, 33 lines, unmodified).

## Required-items table (R9-C1)

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | TD baseline: Clean-7 vs Clean-8 on the same matched dataset, current protocol | ⬜ NOT STARTED | — |
| 2 | EIS label-mapping sensitivity: LabelDist ≤ 2 vs ≤ 3 | ⬜ NOT STARTED | — |
| 3 | EIS domain shift: B0018 impedance distributions vs others, within comparable SOH ranges (campaign = possible explanation, NOT established cause) | ⬜ NOT STARTED | — |
| 4 | Feature-level (early) fusion, 5 arms: TD only / freq only / TD+Re,Rct / TD+phys / TD+PCA-EIS; identical rows, folds, preprocessing, comparable budgets; prioritize frequency-free physical features | ⬜ NOT STARTED | — |
| 5 | Incremental contribution of EIS (complementarity for weak batteries/life stages); no consistent improvement = accepted documented negative result | ⬜ NOT STARTED | — |

## Binding context from Round 8 (carried in)

- Matched row set: 880 rows (886 EIS-labeled minus 6 NaN ic_peak_V); LabelDist stored
  per row in `Autoencoder/round8_stage3/eis_soh_886.csv` → Task 2 can slice directly.
- Round 8 verified artifacts (commit 0063f13): TD8 R² 0.884 on 880 rows; PHYS/PCA/RAW
  0.43–0.47; late-fusion blend degrades TD8 at any weight.
- Phys features: `step3_phys_features_887.csv`; raw48 dataset: `eis_raw48_dataset.csv`.
- Standing bans (reiterated R9-C1): no complex NN architectures, no AE optimization.
- Standing duties: fallback-rate disclosure (R6-C4), matched rows/folds/seeds/budgets,
  mean+median reporting, compact progression report format (R6-C5).

## Decisions pending (for the PAEV plan)

- Task 1 outcome gates Task 4's TD baseline choice (Clean-7 vs Clean-8).
- Task 4 frequency-arm scope: which freq feature sets join TD (advisor lists Re/Rct,
  phys, PCA-EIS — raw EIS not listed as a fusion partner).
- Session that plans Round 9 must read: R9-C1 (this file + advisor_directives.md),
  `active_experiment.md` §1–2, and the Round 8 artifacts listed above.
