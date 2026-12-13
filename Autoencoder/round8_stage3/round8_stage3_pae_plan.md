# Round 8 / Stage 3 PAEV Plan — Frequency-Domain SOH Branch (APPROVED by Dom, 2026-12-13)

Status: **APPROVED** (Dom, 2026-12-13). Step 0.1b DECIDED: raw arm = `Battery_impedance`
(48 pts), `Rectified_Impedance` (39 pts) = labelled calibrated comparison.
Step status tracker (updated as work progresses):

| Step | Status | Evidence |
|---|---|---|
| 0.1 Measurements audit | **DONE** (fallback 0.00%; Re/Rct complete; A6 divergence 52/887 = 5.86% disclosed) | `precheck_report.md` + `precheck_spectra_*.csv` |
| 0.1b Raw-array rebuild + verify (Battery_impedance 48 pts) | **DONE** — layer1: re-extracted rect matches NASA CSV 34,593/34,593 (max diff 5e-16, PASS) → pipeline trusted; layer2 raw all-finite; `eis_raw48_dataset.csv` (887×99) built | `eis_raw48_dataset.csv`, `precheck_raw_consistency.csv` |
| 0.2 Conditions | **DONE** (24 °C all; monotonic 887/887; campaign dates measured) | `precheck_monotonic.csv` |
| 0.3 SOH label mapping re-verify | **DONE (corrected)** — direct distance computation: dist {1:452, 2:25, 3:409, none:1}; primary set = tol≤3 → **886 rows (99.89%, causal, LabelDist stored)**; sensitivity subset dist≤2 = 477 | `eis_soh_886.csv`, `check_tol.py` |
| 0.4 Frequency grid disclosure | **DONE** (0.1 Hz–5 kHz nominal 39 pts; NASA never published per-point freq — dataset limitation) | README.txt + probe |
| 1 Raw EIS features | **DONE** (2026-12-13) — nested LOBO, RF/GBR fold-internal selection, 3 seeds; per-fold R²: B0005 0.188 / B0006 0.585 / B0007 0.360 / B0018 −0.788; pooled MAE 6.02 / RMSE 7.39 / R² 0.392; fallback 0.00% | `step1_raw_eis_lobo_results.csv`, `step1_raw_eis_lobo_preds.npz` |
| 2 PCA-reduced EIS | **DONE** (2026-12-13) — same rows/folds/seeds; PCA + n_components fold-internal; per-fold R²: 0.341 / 0.613 / 0.267 / −0.870; pooled MAE 5.72 / RMSE 7.19 / R² 0.424 — slightly better than raw (Step 1) on 3 of 4 folds | `step2_pca_eis_lobo_results.csv`, `step2_pca_eis_lobo_preds.npz` |
| 3 Physical impedance features | **DONE** (2026-12-13) — 15 frequency-free descriptors (Re, Rct, Rtot, |Z| stats, arc proxy, low-freq slope); per-fold R²: 0.497 / 0.322 / 0.641 / **−0.106**; pooled MAE 5.54 / RMSE 7.00 / R² 0.455; per-fold R² median 0.409 = best of 3 arms; B0018 much improved vs raw/PCA | `step3_phys_eis_lobo_results.csv`, `step3_phys_features_887.csv` |
| 4 TD matched comparison | **DONE** (2026-12-13) — TD-Clean-8 features (Clean-6 + t_40_41 + ic_peak_V) from the label-source discharge cycle (CapCycle, causal); 6 rows with NaN ic_peak_V discarded (fallback 0.68%) → **all 4 arms re-run on the identical 880-row set** (matched rule); same RF/GBR grid + seeds as S1–S3. **Matched table (880 rows): TD8 pooled R² 0.884 / MAE 2.53 — dominates all frequency arms (RAW48 0.430, PCA48 0.470, PHYS 0.453); TD8 is the only arm positive on B0018 (0.515)**. Historical BPNN TD numbers = context only (different model family) | `step4_td_matched_results.csv`, `step4b_matched_880_results.csv`, `step4b_matched_880_preds.npz`, `verify_step4b.py` ALL PASS |
| 5 Per-battery + mean/median | **DONE (corrected 2026-12-13)** — no retraining; slices from saved preds. TD8 wins EVERY battery slice. **Cycle blocks use RAW .mat cycle positions; R² on small/near-constant slices is unstable — MAE is the reliable view**: A6 zone (raw cycles 41–83, n=72): TD8 2.45 / RAW48 2.56 / PCA48 2.44 / **PHYS 6.61 (genuinely bad)**; early ≤40 (n=11): all arms poor (PHYS 10.0); late >83 (n=797): TD8 2.47 vs PHYS 5.37 (best freq arm). Campaign split: within B0005-07 freq arms MAE ~5.2–5.6 but B0018 alone 8.1–10.0 — campaign confound confirmed as freq-arm failure driver. Complementarity probe: PHYS residual |e| uncorrelated with TD8 on B0006 (−0.05) and B0007 (0.00) — weak non-redundancy signal, accuracy gap dwarfs it. **Correction: an earlier version of this row used sequence-order blocks + raw-R² — wrong; superseded.** Also fixed: `precheck_spectra_*.csv` had 0-based cycle labels (cosmetic; authoritative numbering = 1-based per NASA CSV; `precheck_raw_consistency.csv` was always correctly aligned — S3 results unchanged after re-verification) | `step5_slices_results.csv`, `step5_slices_fix.py`, `fix_numbering*.py` |
| 6 Representation choice / verdict | **DONE** (2026-12-13) — **documented negative result for fusion**: TD8 dominates every slice; blending PHYS into TD8 at any weight degrades pooled R² (0.884→0.876 @w=0.1→0.836 @w=0.3) → no measurable non-redundant benefit; if revisited, PHYS is the justified frequency choice (best median 0.410, least-bad B0018, partially uncorrelated residuals). Recommended: do NOT proceed to Round 9 fusion on this evidence | `step6_verdict.md`, `step6_arm_summary.csv`, `step6_verdict.py` |
Location: `Autoencoder/round8_stage3/` (moved from `advisor_rounds/` on Dom's instruction,
2026-12-13; roadmap defines Round 8 = **Stage 3**).
Sources (both originals read this session):

- `Comment Prof and Report/Comment Prof/Round 8 Advisor Comment.txt` (2026-12-11, unmodified)
- `Comment Prof and Report/Comment Prof/Dom_Research_Roadmap_After_Round6.pdf` — Stage 3
  (Round 8 — Frequency-Domain SOH Branch) + Research Rules for All Remaining Stages
- `advisor_directives.md` R8-C1 transcription

Verified grounding (2026-12-13, real probes on ALL FOUR .mat files + the verified CSV):

- **All 4 batteries (B0005/B0006/B0007/B0018)**: impedance struct has **no `freq` field**;
  per spectrum only `Battery_impedance` (48 complex points), `Rectified_Impedance`
  (39 points), `Re`, `Rct` (scalars), current arrays (48), `ambient_temperature`, `time`.
- Spectrum counts: 278 + 278 + 278 + 53 = **887 spectra** (matches the verified CSV exactly).
- **Conditions verified**: `ambient_temperature` = 24 °C constant in every impedance cycle
  of all four batteries; measurement dates: B0005/06/07 = 2008-04-18→05-27,
  **B0018 = 2008-07-07→08-20 (separate campaign)** — a measured, not assumed, explanation
  candidate for the known B0018 anomaly.
- `eis_verify/EIS_Verified_Dataset.csv` = 34,593 rows = 887 × 39, built from
  **Rectified_Impedance only** (`build_verified_dataset.py`), with
  `Freq_nominal_assumed_Hz` = `logspace(log10(0.1), log10(5000), 39)` — **0.1 Hz → 5 kHz,
  39 points, explicitly declared "nominal assumption, not measured"**. The 48-point
  `Battery_impedance` arrays are NOT in this CSV (see Step 0.1b decision).
- NCA/NCM EIS companion zip: EIS for only **one representative cell per condition**
  (own description file) → battery-wise LOBO impossible there; CALCE `.txt` has no EIS.
  ⇒ Round 8 scope = NASA dataset (B0005/B0006/B0007/B0018) — measured feasibility, not assumption.

## Objective (Stage 3 wording)

Determine whether frequency-domain information provides **complementary degradation
information beyond the current time-domain features**, under unseen-battery evaluation.

## Step ↔ source cross-check (every step maps to the comment and/or Stage 3)

| Step | Round 8 comment (2026-12-11) | Stage 3 roadmap |
|---|---|---|
| 0. Pre-check (measurements / conditions / SOH labels; 0.1b raw-array decision) | "Before model development, please verify the consistency of the EIS measurements, measurement conditions, and corresponding SOH labels" | Research rules: nothing fitted on held-out battery — pre-check is audit only, no fitting |
| 1. Raw EIS features | representation 1 | "Evaluate raw EIS inputs" |
| 2. PCA-reduced EIS | representation 2 + "PCA fitting… exclusively within the appropriate training folds" | "PCA-reduced EIS features"; "Fit PCA, scalers, and all feature-selection steps only inside the training folds" |
| 3. Physical impedance features | representation 3 | "a compact set of physically meaningful impedance features" |
| 4. **TD matched comparison** (NEW vs earlier draft) | objective: "reliable SOH information under unseen-battery evaluation" | "Compare frequency-only performance with the current time-domain estimator using matched cells and metrics" |
| 5. **Per-battery evidence + mean/median** (NEW) | nested LOBO maintained | "Per-battery results showing where frequency information helps and where it fails"; rules: "Report mean and median results together when outliers or unstable folds are present" |
| 6. **Representation choice for fusion** (NEW) | fusion deferred to Round 9 | "A justified choice of one frequency-domain representation for fusion"; decision point: fuse only if non-redundant; **a documented negative result is acceptable** |

## 4-Rule check

| Rule | Application here |
|---|---|
| Do not assume — compare | 3 representations + TD baseline compared under one identical protocol; no claim without measurement |
| PCA variance ≠ SOH relevance | PCA-EIS (rep. 2) is tested, not assumed better; physical features (rep. 3) are the counter-hypothesis |
| No proxy leakage | No discharge-duration/cycle-number-style features in EIS feature sets |
| Forbidden claims | No AE optimisation, no complex architectures, no fusion in Round 8, no novelty overclaim |

## Step 0 — EIS consistency pre-check (advisor-mandated, BEFORE model development)

Deliverable: `Autoencoder/round8_stage3/precheck_report.md` + CSV evidence, fallback rate recorded.

- **0.1 Measurements:** per-spectrum point counts (48 complex vs 39 rectified) — already
  verified uniform across all four batteries (2026-12-13 probe); remaining work: missing/NaN
  audit, |Z|>0 sanity, Re(Z) ordering sanity, cross-battery comparability of spectra;
  count any spectrum excluded and why (fallback-rate duty).
- **0.1b Raw-array decision (settled in-principle 2026-12-13, pending Dom's confirmation):**
  NASA's own data description defines `Battery_impedance` as "computed from raw data" and
  `Rectified_impedance` as "**calibrated and smoothed**" — so the advisor's "Raw EIS
  features" (representation 1) must use **`Battery_impedance` (48 pts)**, rebuilt from the
  .mat files with the Round 2 verification discipline; the verified CSV
  (`Rectified_Impedance`, 39 pts) becomes the **secondary calibrated comparison**, labelled
  exactly per NASA's definition. Calling the smoothed array "raw" would repeat the
  interpolation-naming error (Forbidden #7). The A6 rectified-vs-raw comparison quantifies
  the gap; both labels are disclosed with the fallback-rate duty.
- **0.2 Conditions:** temperature already verified = 24 °C constant across all impedance
  cycles of all four batteries (2026-12-13 probe); remaining work: timestamp monotonicity
  re-run on the verified CSV, and **document the B0018 campaign split** (B0005/06/07 measured
  2008-04-18→05-27; B0018 measured 2008-07-07→08-20) as a measured batch difference — carry
  it into Step 5's per-battery interpretation of the B0018 anomaly instead of assuming a
  model-side cause.
- **0.3 SOH labels:** EIS-cycle → nearest-discharge-capacity mapping re-verified against
  `verify_eis_capacity_mapping.py` logic; label distribution per battery; tolerance stated
  explicitly; B0018 known amplitude-shift issue documented.
- **0.4 Frequency grid:** VERIFIED this session — the nominal grid is
  `logspace(log10(0.1), log10(5000), 39)` = **0.1 Hz → 5 kHz, 39 points**, generated in
  `build_verified_dataset.py` and explicitly declared "nominal assumption, not measured".
  Cross-check with NASA's own data description (2026-12-13): the published impedance
  structure never contained a per-point frequency field — only the sweep range
  "0.1 Hz to 5 kHz" — so this is a **dataset limitation, not an extraction error**;
  requesting per-point frequencies from the authors is therefore low-yield (still askable
  via the advisor in the Round 8 report, R3-C8 channel, as a non-blocking note). Each
  representation handles it as: raw/PCA = grid-index features on the declared nominal
  grid; physical = Re, Rct + frequency-free descriptors. Disclosed everywhere — never
  silently assumed.

Gate: pre-check passes (or gaps disclosed with fallback rate) before Steps 1–4.

## Steps 1–3 — the three frequency representations

- **Step 1 (raw EIS):** features from measured points only (Re/Im at the nominal grid, from
  the Round 2 verified dataset). **Step 2 (PCA-EIS):** PCA fitted inside each training fold;
  component count selected fold-internally. **Step 3 (physical):** frequency-free descriptors —
  Re (ohmic), Rct (charge-transfer), |Z| summary statistics, Nyquist-arc descriptors computable
  without exact frequencies.
- Protocol for all: nested LOBO with rotated battery-wise validation (R5-C1), same
  unseen-battery discipline as the time-domain branch; all scaling/PCA/feature selection
  fold-internal; model selection and final training use consistent preprocessing; simple
  regressors only (RF/GB/XGB-class, as in prior rounds).
- Matched discipline (research rules): identical cells, seeds, and row sets whenever a
  quantitative comparison is made; mean and median reported together.

## Step 4 — Matched comparison vs the current time-domain estimator

- **Row-set rule (added 2026-12-13 after Step 0):** the frequency arms run on the NEW
  886-row EIS–SOH set (raw .mat indices, tol≤3). Historical TD numbers came from different
  row sets (interpolation-grid numbering, ~51% EIS-aligned / 636 discharge rows) — they are
  NOT comparable. The TD baseline must be RE-RUN on the identical 886-row set with the same
  folds and seeds; any comparison against historical numbers is reported as context only,
  never as the matched comparison.
- Time branch = the current proxy-audited TD feature set (Stage 4 requirement: this same
  set is the Round 9 fusion partner — choose the exact frozen TD feature set now).
- Same nested LOBO folds, same cells, same seeds, same row sets, same metrics
  (MAE/RMSE/R²); table: TD-only vs each frequency representation.

## Step 5 — Per-battery evidence and stability

- Per-battery table: where frequency information helps and where it fails (B0006/B0018
  known problem cells get explicit attention).
- **Cycle-block split (added 2026-12-13 after Step 0):** report results per block —
  cycle ≤ 40 / 40–82 / > 82 — because 52/887 spectra (5.86%) in the 40–82 block show
  large raw-vs-rectified divergence (Step 0 finding); if the raw and calibrated arms
  separate in that block, that is a smoothing-effect finding, reported as such (no ground
  truth exists to call either side "correct").
- B0018: interpret its anomaly with the measured campaign split (2008-07→08 vs 2008-04→05)
  as a candidate data-side cause before any model-side explanation.
- Pooled mean AND median; fold-level values shown whenever spread is non-trivial.

## Step 6 — Justified representation choice + Round 8 verdict

- Select ONE frequency representation for Round 9 fusion, with written justification, or
  document a negative result (acceptable per roadmap).
- Explicit redundancy/complementarity check vs the TD branch (e.g. error correlation,
  per-battery complementarity) — this is the Stage 3 decision point; fusion proceeds only
  if non-redundant.

## Standing requirements applied to every step

- Fallback-rate disclosure (R6-C4) in every result table.
- Preserve row-set, unit, protocol, feature-set, proxy labels next to every metric.
- Ablation-log entry per step; commit+push verified work with explicit paths.
- Report = compact progression format (R6-C5); three R7B cautions respected — no 2-cell
  overclaim, disclose model-selection/training budgets, correct CS2_21 FULL-R² to
  positive 0.26 wherever quoted.

## Risks / open items

1. Per-point measured frequency unknown — now VERIFIED across all four .mat files
   (2026-12-13 probe); limits interpretation of rep. 3 features; disclosed as limitation,
   not silently fixed by assumption.
2. ~887 spectra over 4 batteries (278/278/278/53, counts verified) → few outer folds and
   an unbalanced B0018; per-fold numbers always reported.
3. B0018 campaign split (measured 2008-07→08 vs 2008-04→05 for the others) is a data-side
   batch difference — Step 5 must not attribute the B0018 anomaly to the model without
   checking this confound.
4. Raw-array choice (0.1b): NASA README labels `Battery_impedance` "computed from raw
   data" and `Rectified_impedance` "calibrated and smoothed" → raw arm = Battery_impedance
   (needs rebuild + verification); disclosed, decided in-principle, confirmed by Dom
   before Step 1.
5. GPU probe owed (R7-C6 pruning) — not needed for CPU regressors; flag if a step needs
   Dom's GPU.

## Execution order

0 → 1 → 2 → 3 → 4 → 5 → 6 → compact report draft → commit/push per verified step.
Dom approves this plan (or amends) before Step 0 runs.
