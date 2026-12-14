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
| T1 | Clean-7 vs Clean-8 baseline | ⬜ | — |
| T2 | LabelDist ≤2 vs ≤3 sensitivity | ⬜ | — |
| T3 | B0018 domain shift (campaign = hypothesis only) | ⬜ | — |
| T4 | 5-arm early fusion | ⬜ | — |
| T5 | Incremental contribution / verdict | ⬜ | — |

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
- Deliverable: pooled + per-fold table, all five arms, matched rows; fallback rate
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

## Risk / open decisions

- Freq-only arm scope: PHYS primary; PCA-EIS reported as reference only — **please
  confirm or override**.
- T1 tie between Clean-7 and Clean-8: if pooled metrics are within noise, prefer the
  simpler set and state it (both fully reported either way).
- T2's ≤2 slice (~473 matched rows) still supports pooled estimates; per-fold slices
  may be unstable → MAE-first reporting.

*Drafted 2026-12-14 from R9-C1 + round_09_record.md; no numbers above are results —
all pending execution.*
