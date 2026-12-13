# Round 8 — Frequency-Domain SOH Estimation (Stage 3)

Dear Advisor,

This report covers Round 8: the pre-model EIS consistency check you asked for, the three
frequency-domain representations, and the matched comparison against the current
time-domain estimator. All files are on `github.com/DomIncham/soh-thesis-ae-bpnn`; links
point to a fixed commit so every number is reproducible.

## 1. Pre-model check — EIS consistency (your requirement before model development)

We audited all 887 impedance spectra of B0005/B0006/B0007/B0018 directly from the .mat files.

- **Measurements:** 48-point raw and 39-point rectified arrays present in every spectrum;
  no missing or non-physical values (fallback rate 0.00%); the NASA-provided Re and Rct
  estimates are present in all 887 spectra.
- **Conditions:** ambient temperature 24 °C in every impedance cycle of all four batteries;
  measurement timestamps strictly monotonic within each battery.
- **SOH labels:** each impedance cycle was mapped to the capacity of the preceding discharge
  cycle (causal — no future information). With raw cycle indices the mapping retains
  886 of 887 spectra (99.89%); the one unmapped spectrum is disclosed. We also document
  a numbering subtlety: the interpolation-grid cycle numbering used in earlier rounds is
  different from the raw .mat numbering, which is why our historical "~51%" mapping figure
  and the current 99.89% are both correct under their own definitions.
- **One measured finding we did not expect:** B0005/B0006/B0007 were measured
  2008-04-18 → 05-27, but B0018 was measured in a separate campaign, 2008-07-07 → 08-20.
  This campaign split turns out to matter for the results below.
- **Frequency grid disclosure:** the NASA files contain no per-point frequency values — only
  the declared sweep range 0.1 Hz–5 kHz. We use a declared nominal grid and label it as an
  assumption everywhere; this is a dataset limitation, not a processing choice.

Pre-check report: [precheck_report.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/precheck_report.md) · labeled row set:
[eis_soh_886.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/eis_soh_886.csv)

## 2. The three frequency representations (your list, unchanged)

Under nested LOBO with rotated battery-wise validation, all scaling, PCA, and feature
selection fitted only inside training folds; model selection and final training use the same
preprocessing. Regressors are Random Forest / Gradient Boosting with a small grid (three
final seeds averaged). Row set: 886 spectra with causal SOH labels.

| Representation | Pooled MAE | Pooled RMSE | Pooled R² |
|---|---|---|---|
| 1. Raw EIS (48 measured points) | 6.02 | 7.39 | 0.392 |
| 2. PCA-reduced EIS | 5.72 | 7.19 | 0.424 |
| 3. Physical impedance features | 5.54 | 7.00 | 0.455 |

Per-battery results and mean/median values are in the linked tables. All three arms are
markedly weaker under unseen-battery evaluation than same-battery analyses had suggested —
the protocol, not the representation, drives most of the published-number variation, which
is consistent with our earlier proxy and protocol audits.

Per-arm result tables: [step1_raw_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step1_raw_eis_lobo_results.csv) ·
[step2_pca_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step2_pca_eis_lobo_results.csv) · [step3_phys_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step3_phys_eis_lobo_results.csv) ·
pipeline code: [step1_raw_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step1_raw_eis_lobo.py) / [step2_pca_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step2_pca_eis_lobo.py) /
[step3_phys_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step3_phys_eis_lobo.py)

## 3. Matched comparison with the time-domain estimator (roadmap requirement)

To isolate the representation (not the model family), we ran the time-domain feature set
through the identical pipeline: same regressors, same folds, same seeds, same rows. Six
rows had a missing charge-side feature and were discarded (fallback 0.68%, disclosed), so
the fully matched comparison uses 880 rows for all four arms.

| Arm | Pooled MAE | Pooled RMSE | Pooled R² | B0018 R² |
|---|---|---|---|---|
| Time-domain (Clean-8 features) | 2.53 | 3.21 | **0.884** | **+0.515** |
| PCA-reduced EIS | 5.48 | 6.85 | 0.470 | −0.821 |
| Physical impedance features | 5.53 | 6.96 | 0.453 | −0.110 |
| Raw EIS | 5.83 | 7.11 | 0.430 | −0.612 |

The time-domain model wins in every battery and in every cycle-life block we examined.
It is also the only arm that stays positive on B0018 — the battery measured in the separate
campaign — while all three frequency arms go negative there. This is consistent with the
campaign split: impedance spectra do not transfer across the two measurement campaigns as
cleanly as discharge-behavior features do.

Matched table: [step4b_matched_880_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step4b_matched_880_results.csv) · per-battery and cycle-block
slices: [step5_slices_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step5_slices_results.csv) · mean/median summary:
[step_summary_mean_median.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step_summary_mean_median.csv)

## 4. Verdict — a documented negative result for time–frequency fusion

Your roadmap accepts a documented negative result at this decision point, and that is what
the evidence supports:

- The time-domain estimator dominates every slice we measured; no battery or life-stage
  block favors any frequency representation.
- As a direct redundancy test, blending the physical-impedance predictions into the
  time-domain predictions at any weight makes the pooled R² worse (0.884 → 0.876 at a 10%
  blend, 0.836 at 30%).
- If the frequency branch is ever revisited, the physical-impedance features would be the
  defensible choice: statistically tied with PCA on median fold R² (0.4098 vs 0.4093), least
  degraded on B0018, and with error patterns partially uncorrelated with the time-domain
  model on two batteries. Today, however, the accuracy gap (≈0.43 R²) outweighs this.

**Recommendation:** do not proceed to time–frequency fusion in Round 9 on this evidence;
retain the time-domain model as the primary estimator. Full reasoning:
[step6_verdict.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step6_verdict.md) · per-arm summary: [step6_arm_summary.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step6_arm_summary.csv)

## 5. Disclosures

- **Model-selection and training budgets (your Round 7B caution):** all arms in this round
  used the same small Random Forest / Gradient Boosting grid, the same three seeds, and
  fold-internal selection on CPU. Historical BPNN time-domain numbers are quoted only as
  context — they come from a different model family and are never used for the matched
  claims here.
- **Row-set change:** earlier rounds' EIS-aligned analyses used a different cycle numbering;
  this round re-grounded the mapping on raw .mat indices (886 rows), then matched all arms
  on 880 rows. Historical numbers are not directly comparable and are never mixed into the
  matched tables above.
- **Proxy features:** the time-domain arm uses the accepted Clean-6 proxy-free set plus the
  two borderline charge-duration features (cc_dur, cv_dur) and the two charge-side features
  you approved in 5.1; this composition is labeled next to every result table. The
  frequency arms contain no discharge-duration or cycle-number-style features.
- The CS2_21 FULL-reference R² is corrected to positive 0.26 wherever Round 7B numbers are
  quoted; no CS2 numbers are used in this round's claims.

Verification scripts that recompute every number in this report from the stored prediction
files: [verify_step4b.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/verify_step4b.py) and [verify_all_steps.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/verify_all_steps.py) — all checks pass.
