# Round 8 PAEV Plan — Frequency-Domain SOH Estimation (DRAFT for Dom's approval)

Status: DRAFT — awaiting Dom's approval. No Round 8 execution before approval (PAEV).
Advisor basis: R8-C1 (`advisor_directives.md`), Round 8 comment 2026-12-11.
Verified grounding (2026-12-13, this session, real probes on files):

- `B0005.mat` impedance struct has **no `freq` field**: per spectrum only
  `Battery_impedance` (48 complex points), `Rectified_Impedance` (39 points),
  `Re`, `Rct` (scalars), `Battery_current`/`Sense_current`/`Current_ratio` (48),
  `ambient_temperature`, `time`.
- `eis_verify/EIS_Verified_Dataset.csv` = 34,593 rows / 887 spectra, with
  `Freq_nominal_assumed_Hz` — a **nominal assumed grid**, not measured frequencies.
- `Impedance raw data and fitting data.zip` (NCA/NCM companion) contains EIS for only
  **one representative cell per cycling condition** (per its own description file) —
  battery-wise LOBO is not possible there. CALCE `.txt` files have no EIS.
  ⇒ Round 8 scope is the NASA dataset (B0005/B0006/B0007/B0018); this is a
  data-feasibility fact, not an assumption.

## Objective

Determine whether frequency-domain features provide reliable SOH information under
unseen-battery (nested LOBO) evaluation, using exactly the three advisor-specified
representations.

## 4-Rule check

| Rule | Application here |
|---|---|
| Do not assume — compare | All three representations compared under one identical protocol; no claims without measurement |
| PCA variance ≠ SOH relevance | PCA-reduced EIS (rep. 2) is tested, not assumed better; physical features (rep. 3) are the counter-hypothesis |
| No proxy leakage | No discharge-duration/cycle-number-style features in the EIS feature sets |
| Forbidden claims | No AE optimisation, no complex architectures, no fusion (Round 9), no novelty overclaim |

## Step 0 — EIS consistency pre-check (advisor-mandated, BEFORE model development)

Deliverable: `Autoencoder/round8/precheck_report.md` + CSV evidence, fallback rate recorded.

- **0.1 Measurements:** per-spectrum point counts (48 complex vs 39 rectified),
  missing/NaN audit, |Z|>0 sanity, Re(Z) ordering sanity, cross-battery
  comparability of spectra; count any spectrum excluded and why (fallback-rate duty).
- **0.2 Conditions:** `ambient_temperature` and `time` per impedance cycle;
  timestamp monotonicity per battery (A4 already verified once — re-run cheaply on
  the verified CSV); document measurement settings available in the .mat.
- **0.3 SOH labels:** EIS-cycle → nearest-discharge-capacity mapping re-verified
  against `verify_eis_capacity_mapping.py` logic; label distribution per battery
  (B0005/B0006/B0007/B0018); tolerance choice stated explicitly; B0018 known
  amplitude-shift issue documented.
- **0.4 Frequency grid:** document the nominal-assumed grid (0.1 Hz–5 kHz region) and
  the measured-frequency gap as an open limitation; state how each representation
  handles it (raw/PCA = grid-index features; physical = Re, Rct + frequency-free
  descriptors).

Gate: pre-check passes (or gaps disclosed with fallback rate) before Steps 1–3.

## Step 1 — Representation A: raw EIS features

Features from measured points only (Re/Im at the nominal grid, as in Round 2 verified
dataset). Nested LOBO (rotated battery-wise validation, R5-C1), fold-internal scaling
and selection. Simple regressors only (RF/GB/XGB-class, as in prior rounds).

## Step 2 — Representation B: PCA-reduced EIS

Same spectra, PCA fitted **inside each training fold**; component count selected
fold-internally; same protocol, same regressors.

## Step 3 — Representation C: physically meaningful impedance features

Frequency-free physical descriptors: Re (ohmic), Rct (charge-transfer), |Z| summary
statistics, Nyquist-arc descriptors computable without exact frequencies. Same
protocol. Explicit comparison table vs A and B (MAE/RMSE/R², labeled-cell count,
per-fold and pooled).

## Standing requirements applied to every step

- Fallback-rate disclosure (R6-C4) in every result table.
- Preserve row-set, unit, protocol, feature-set, proxy labels next to every metric.
- Ablation-log entry per step; commit+push verified work with explicit paths.
- Report = compact progression format (R6-C5); respect the three R7B cautions —
  no 2-cell overclaim, disclose model-selection/training budgets, correct CS2_21
  FULL-R² to positive 0.26 wherever quoted.

## Risks / open items

1. Per-point measured frequency unknown (verified above) — limits interpretation of
   rep. 3 features; disclosed as limitation, not silently fixed by assumption.
2. NASA EIS–SOH pairing density (~887 spectra over 4 cells) is small; nested LOBO
   on 4 batteries gives few outer folds — report per-fold numbers, not only pooled.
3. GPU probe owed (R7-C6 pruning) — not needed here if regressors are CPU-based;
   flag if any step needs Dom's GPU.

## Execution order

0 → 1 → 2 → 3 → comparison table → report draft → commit/push per verified step.
Dom approves this plan (or amends) before Step 0 runs.
