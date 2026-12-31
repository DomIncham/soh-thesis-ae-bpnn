# Round 9 / Stage 4 PAEV Plan — Controlled Feature-Level (Early) Fusion

Status: **DRAFT — awaiting Dom's approval.** No Round 9 execution before approval.
Location: `Autoencoder/round9_fusion/` (new dir).
Sources: `advisor_directives.md` R9-C1 (2026-12-13, unmodified original in
`Comment Prof and Report/Comment Prof/Round 9 Advisor Comment .txt`),
`advisor_rounds/round_09_record.md`, `active_experiment.md` §1–2.
Round 8 artifacts carried in (commit 0063f13): matched 880-row set; TD8 R² 0.884;
PHYS/PCA/RAW 0.43–0.47; LabelDist per row in `eis_soh_886.csv`;
`step3_phys_features_887.csv`, `eis_raw48_dataset.csv`, saved R8 preds (npz).

## Objective (advisor wording)

Test whether **feature-level (early) fusion** adds SOH information that the time-domain
model lacks — Round 8 only ruled out prediction-level (late) fusion. Five tasks under the
standing protocol; objective is NOT to force fusion to win: no consistent improvement =
accepted documented negative result, TD model retained as final estimator.

## Step tracker (updated as work progresses)

| Step | Task | Status | Evidence |
|---|---|---|---|
| T1 | Clean-7 vs Clean-8 baseline | ✅ DONE (2026-12-26, full ~5 min): C8 pooled R² 0.8841 / MAE 2.5249 beats C7 0.8717 / 2.8228 → **C8 = T4 TD baseline**; C8 reproduces R8 TD8 npz to 3–4 dp (max row diff 0.249, 1 row, sklearn 1.9.0 drift — diagnosed `t1_mismatch_diag.py`); runtime correction: tree arms ≈ min-scale, not BPNN 3.4 s/fit | `t1_clean7_vs_clean8.py/.md/.csv/.npz`, `t1_mismatch_diag.py` |
| T2 | LabelDist ≤2 vs ≤3 sensitivity | ✅ DONE (slicing verdict negative; T2b retrained check added below) | `t2_labeldist_sensitivity.*` |
| T2b | Retrained-on-≤2 check (PHYS, PCA) | ✅ DONE (2026-12-31): retrained-≤2 PHYS 0.3228 / PCA 0.3665 pooled — below their ≤3-trained slices; far below TD8 0.882 → Task 2 CLOSED negative from BOTH sides | `t2b_retrain_le2.{py,csv,md}` |
| T3 | B0018 domain shift (campaign = hypothesis only) | ✅ DONE — 23/34 large-shift flags; cause left open | `t3_b0018_domain_shift.*` |
| T4 | 5-arm early fusion | ✅ DONE (2026-12-30): TD8+PHYS17 pooled **0.8922** > TD8 0.8841 (+0.0081, outside seed spread → counts as win per A3); TD8+Re/Rct 0.8727 and TD8+PCA96 0.7821 both HURT; PHYS-only 0.4533 == R8 published (protocol check ✓) | `t4_early_fusion.{py,csv,md,npz}` |
| T5 | Incremental contribution / verdict | ✅ DONE (2026-12-31): NOT consistent → **TD-only retained as final estimator** (pre-authorized negative result); localized wins beyond spread on B0007/B0018/90–95 band/early-life vs losses on B0006 + high-SOH; details `t5_verdict.md` | `t5_slices_verdict.py`, `t5_slices_results.csv`, `t5_verdict.md` |

## 4-Rule check

| Rule | Application here |
|---|---|
| Do not assume — compare | T1 measures Clean-7 vs Clean-8 on the same rows instead of assuming either; T4 runs all 5 arms under one identical protocol |
| PCA variance ≠ SOH relevance | PCA-EIS arm is tested, not assumed better; PHYS features prioritized per advisor (frequency-free) |
| No proxy leakage | No discharge-duration/cycle-number features in any EIS arm; TD feature sets keep their audited Clean-6/7/8 definitions; scaling/PCA fold-internal only |
| Forbidden claims | No AE optimisation, no complex architectures; no "early fusion helps" claim unless measured; B0018 campaign split stays a hypothesis until T3 quantifies it |

## Step T1 — TD baseline: Clean-7 vs Clean-8 (Task 1)

- Build Clean-7 and Clean-8 TD feature sets on the **identical matched 880-row set**
  (same join rule as Round 8 Step 4: label-source discharge cycle via CapCycle, causal;
  NaN fallback count disclosed — R6-C4 duty).
- Nested LOBO, fold-internal StandardScaler, same RF/GBR candidate grid + 3 seeds
  (42/7/2026) as Round 8 → directly comparable.
- Deliverable: pooled + per-fold R²/MAE/RMSE, mean AND median (standing duty).
  **Outcome gates T4:** the stronger TD set becomes the T4 TD baseline.
- Cost: 2 arms ≈ 2× the R8 Step-4 arm cost (~540 fits/arm → ~31 min/arm on Dom's CPU;
  ~62 min total full). Capi smoke-tests on a subset first.

## Step T2 — EIS label-mapping sensitivity: LabelDist ≤2 vs ≤3 (Task 2)

- No retraining needed: slice the **saved Round 8 predictions** (npz) by LabelDist from
  `eis_soh_886.csv` (≤2: 477 rows → ~473 of the 880 matched; ≤3: 886 → 880 matched).
- Report freq arms (PHYS/PCA/RAW) AND TD8 per subset, pooled R²/MAE + per-fold where
  n permits; row-set labels next to every metric (subset sizes differ — never compare
  raw numbers without the n's).
- Deliverable: `t2_labeldist_sensitivity.csv` + short `.md`.
- Cost: minutes (CPU, no fits). If a slice is too small for stable R², report MAE as
  the reliable view (Round 8 Step 5 lesson) and say so.

## Step T3 — B0018 domain shift probe (Task 3)

- Compare B0018 vs B0005/06/07 **phys-feature distributions** (15 descriptors from
  `step3_phys_features_887.csv`) within comparable SOH ranges (SOH-binned; report bin n's).
- Tests: per-feature two-sample KS + effect size (Cliff's delta), per bin; no model, no
  exclusion — descriptive only.
- Framing (advisor): separate campaign is a **possible explanation, not an established
  cause** — wording must reflect that.
- Deliverable: `t3_b0018_domain_shift.csv` + short `.md`.
- Cost: minutes.

## Step T4 — Feature-level (early) fusion, 5 arms (Task 4)

Runs AFTER T1 fixes the TD baseline. Identical matched rows, identical nested LOBO
folds, preprocessing, and model-selection budget (same RF/GBR grid, fold-internal
scaling; PCA fit fold-internal only).

| Arm | Features |
|---|---|
| (a) TD only | T1 winner (Clean-7 or Clean-8) |
| (b) Freq only | PHYS 15 descriptors (Round 8 justification: best median fold R², least-bad B0018; PCA-EIS kept as reference in the pooled table, not a 6th fusion arm) |
| (c) TD + Re/Rct | TD + the two scalars Re, Rct |
| (d) TD + PHYS | TD + all 15 phys descriptors |
| (e) TD + PCA-EIS | TD + PCA components (n selected fold-internally, same grid as R8 Step 2) |

- Priority on frequency-free physical features per advisor (frequency-grid uncertainty).
- Deliverable: pooled + per-fold table (mean AND median per the standing duty), all
  five arms, matched rows; per-seed spread (A3); fallback rate
  disclosed; verified by recompute script from saved npz (verify-step pattern).
- Cost: 4 new arms beyond TD ≈ 4×~31 min ≈ ~2.1 h full on Dom's CPU (estimate = fits ×
  3.4 s; exact fit count confirmed at smoke-test time).

## Step T5 — Incremental contribution + verdict (Task 5)

- No retraining: slices from T4 saved predictions — per-battery, campaign split,
  SOH bins, and the known weak regions (A6 zone cycles 41–83 raw; early life).
  Question: do frequency features consistently improve any difficult battery/life-stage,
  or does TD+X never beat TD-only beyond noise?
- Complementarity check (same as R8 Step 6): residual correlation TD-only vs freq arms.
- Verdict file `t5_verdict.md`: if no consistent improvement → documented negative
  result, TD model retained as final estimator (advisor pre-authorized this outcome).
- Deliverable: verdict `.md` + arm/slice summary CSVs.

## Execution order & gates

1. T2, T3 (cheap, independent) → T1 → T4 (gated on T1) → T5. Commit + push after each
   verified step (working rule 2026-10-05); explicit paths only, never `git add -A`.
2. Capi writes + smoke-tests (small subset) on CPU; Dom runs the full T1/T4 jobs.
3. Compact progression report (R6-C5) after T5, `.md` for Antigravity.

## Amendments (2026-12-14, Dom-approved — weakness closure pass)

- **A1 — T1 feature definitions PINNED** (verified against real files): TD-All 8 =
  `dis_duration, dis_mean_V, dis_mean_T, dis_V_slope, cc_dur, cv_dur, cv_I_slope,
  ch_mean_T` (`nested_lobo/time_domain_features.csv` — columns confirmed on disk);
  Clean-6 = TD-All − `dis_duration` − `dis_mean_V` (thesis_ch4_protocol_draft.md §4.3);
  **Clean-7 = Clean-6 + `ic_peak_V`**; **Clean-8 = Clean-7 + `t_40_41`**
  (`nested_lobo/charge_features.csv` has both — confirmed). Historical context: under the
  R4-corrected protocol Clean-7 0.807 > Clean-8 0.776, so the advisor's "Clean-7 was
  previously the stronger set" is grounded — T1 re-decides on the matched 880-row set.
- **A2 — T2b retrained check:** T2 (done) was slicing of fixed predictions — it answers
  evaluation-side sensitivity only. Add T2b: retrain PHYS + PCA arms on the ≤2 subset
  (474 rows, nested LOBO, same grid/seeds; ~15–20 min CPU) to close the retraining-side
  interpretation of R9-C1 Task 2. Both views reported; if retrained ≤2 also shows no
  frequency advantage, Task 2 is closed from both sides.
- **A3 — per-seed spread duty (T4):** every arm reports pooled R²/MAE as mean over the 3
  seeds PLUS per-seed spread (min–max). A fusion-arm win counts only if it exceeds the
  TD-only arm's seed spread — otherwise reported as "within seed noise".
- **A4 — T5 B0018 separation:** because T3 measured a large impedance domain shift on
  B0018 (23/34 flags), T5's verdict is reported separately for (i) B0005/06/07 and
  (ii) B0018; fusion is never judged on pooled numbers alone, and B0018 outcomes are
  interpreted through the T3 shift, not as a generic fusion failure.
- **A5 — T2b per-battery n disclosure:** the ≤2 subset's battery composition is printed
  and reported next to every T2b metric; if a battery has <5 rows in the subset its
  per-battery view is omitted (n too small), stated explicitly.
- **A6 — T4 budget asymmetry disclosure:** arm (e) (TD+PCA-EIS) has a slightly larger
  selection budget (PCA n_components chosen fold-internally from the same 6-value grid
  as R8 Step 2); all other arms use the fixed 4-candidate RF/GBR grid. Disclosed in the
  report so "comparable budgets" (R9-C1) is honest rather than silently unequal.
- **A7 — T3 multiple comparisons note:** 34 tests at p<0.01 ⇒ ~0.3 expected false flags
  under the null; the 23 observed flags include values at p~1e-13 (far beyond any
  Bonferroni threshold 0.01/34 ≈ 3e-4 for the top features) — stated in the T3 report.
- **A8 — T5 slice methodology (carried R8 Step 5 lesson):** cycle blocks use RAW .mat
  cycle positions (not sequence order); R² on small/near-constant slices is unstable —
  MAE is the reliable view and is reported first.

## Risk / open decisions

- Freq-only arm scope: PHYS primary; PCA-EIS reported as reference only —
  **CONFIRMED by Dom 2026-12-26** (explicit choice, not silence).
- T1 tie between Clean-7 and Clean-8: if pooled metrics are within noise, prefer the
  simpler set and state it (both fully reported either way).
- T2's ≤2 slice (~473 matched rows) still supports pooled estimates; per-fold slices
  may be unstable → MAE-first reporting.

*Drafted 2026-12-14 from R9-C1 + round_09_record.md; no numbers above are results —
all pending execution.*
