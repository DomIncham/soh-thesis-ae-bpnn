# Round 9 Record — Controlled Feature-Level Fusion (Stage 4)

Status: **EXECUTING** — PAEV plan APPROVED (Dom, 2026-12-14, batch coverage incl.
state-changing steps). T2 + T3 executed and pushed (commit 46b91cd). Next: T1.

Source: `Comment Prof and Report/Comment Prof/Round 9 Advisor Comment .txt`
(received 2026-12-13, 33 lines, unmodified).

## Required-items table (R9-C1)

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | TD baseline: Clean-7 vs Clean-8, matched 880 rows, current protocol | ✅ DONE (2026-12-26, full ~5 min) — C8 pooled R² 0.8841 / MAE 2.5249 vs C7 0.8717 / 2.8228 → **Clean-8 = T4 TD baseline**; C8 reproduces saved R8 TD8 npz to 3–4 dp (1e-9 bar flagged MISMATCH → diagnosed `t1_mismatch_diag.py` as sklearn 1.9.0 numerics drift, y identical) | `t1_clean7_vs_clean8.py`, `_results.csv`, `_md`, `t1_mismatch_diag.py` |
| 2 | EIS label-mapping sensitivity: LabelDist ≤ 2 vs ≤ 3 | ✅ DONE BOTH SIDES — eval-side (2026-12-14): TD8 R² 0.881–0.884 across ==1/≤2/≤3, freq arms slightly worse, ranking unchanged; retrain-side T2b (2026-12-31): PHYS 0.3228 / PCA 0.3665 on the 474-row ≤2 subset (in-subset LOBO) — below their ≤3-trained slices → **negative, Task 2 closed** | `round9_fusion/t2_labeldist_sensitivity.{py,csv,md}`, `round9_fusion/t2b_retrain_le2.{py,csv,md}` |
| 3 | EIS domain shift: B0018 impedance distributions vs others, within comparable SOH ranges (campaign = possible explanation, NOT established cause) | ✅ DONE (2026-12-14) — 23/34 feature-bin tests large shift (Rct delta +0.87/+1.00, Rtot +0.74/+0.99); cause attribution left open | `round9_fusion/t3_b0018_domain_shift.{py,csv,md}` |
| 4 | Feature-level (early) fusion, 5 arms: TD only / freq only / TD+Re,Rct / TD+phys / TD+PCA-EIS; identical rows, folds, preprocessing, comparable budgets; prioritize frequency-free physical features | ✅ DONE (2026-12-30, ~25 min, 880 matched rows): **TD8+PHYS17 pooled R² 0.8922 > TD8 0.8841 (+0.0081 — outside TD8 seed spread ±0.0002, counts per A3)**; TD8+Re/Rct 0.8727 and TD8+PCA96 0.7821 hurt; PHYS-only 0.4533 == R8 published (protocol check); REF_PCA96 0.4702 (reference only) | `t4_early_fusion.{py,csv,md,npz}` |
| 5 | Incremental contribution of EIS (complementarity for weak batteries/life stages); no consistent improvement = accepted documented negative result | ✅ DONE (2026-12-31) — MAE-first slices (A8) of T4 preds, alignment verified: wins beyond seed spread on B0007 (+0.38), B0018 (+0.37), 90–95 band (+0.16), bulk region (+0.12); losses on B0006 (−0.08) and high-SOH bands; residual r: PHYS-only +0.545, REF_PCA96 +0.147 (complementary errors ≠ useful arm) → **NOT consistent → TD-only retained as final estimator** | `t5_slices_verdict.py`, `t5_slices_results.csv`, `t5_verdict.md` |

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
