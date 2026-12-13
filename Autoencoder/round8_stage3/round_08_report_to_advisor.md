# Round 8: Frequency-Domain SOH Estimation (Stage 3)

Dear Advisor,

This report covers Round 8: the pre-model EIS consistency check, the three
frequency-domain representations, and the comparison with the current time-domain
estimator. All files are on `github.com/DomIncham/soh-thesis-ae-bpnn`. The links point to
one fixed commit, so every number can be checked again from the same files.

## 1. Pre-model check: EIS consistency

I checked all 887 impedance spectra of B0005, B0006, B0007 and B0018 from the .mat files.

- **Measurements:** every spectrum has the 48-point raw array and the 39-point rectified
  array. There are no missing or non-physical values (fallback rate 0.00%). The NASA Re and
  Rct estimates are present in all 887 spectra.
- **Conditions:** the ambient temperature is 24 °C in every impedance cycle of all four
  batteries. The measurement timestamps are in order within each battery.
- **SOH labels:** each impedance cycle gets its SOH label from the discharge cycle before
  it (causal mapping, no future information). With raw cycle indices, this mapping keeps
  886 of 887 spectra (99.89%). The one spectrum that cannot be mapped is disclosed. I also
  note one point about numbering: earlier rounds used the interpolation-grid cycle
  numbering, which is different from the raw .mat numbering. So the old "~51%" mapping
  figure and the current 99.89% are both correct, each under its own definition.
- **One finding I did not expect:** B0005, B0006 and B0007 were measured from 2008-04-18
  to 2008-05-27, but B0018 was measured in a separate campaign, from 2008-07-07 to
  2008-08-20. This split matters for the results below.
- **Frequency grid:** the NASA files do not contain the frequency value of each point. The
  files only state the sweep range, 0.1 Hz to 5 kHz. So I use a nominal grid and I label it
  as an assumption in every result table. This is a limit of the dataset, not a choice I
  made in processing.

Pre-check report: [precheck_report.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/precheck_report.md).
Labeled row set: [eis_soh_886.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/eis_soh_886.csv).

## 2. The three frequency representations

I ran the three representations you listed under nested LOBO with rotated battery-wise
validation. All scaling, PCA and feature selection were fitted only inside the training
folds. Model selection and final training use the same preprocessing. The regressors are
Random Forest and Gradient Boosting with a small grid, and I averaged three final seeds.
The row set is 886 spectra with causal SOH labels.

| Representation | Pooled MAE | Pooled RMSE | Pooled R² |
|---|---|---|---|
| 1. Raw EIS (48 measured points) | 6.02 | 7.39 | 0.392 |
| 2. PCA-reduced EIS | 5.72 | 7.19 | 0.424 |
| 3. Physical impedance features | 5.54 | 7.00 | 0.455 |

The three arms are much weaker under unseen-battery evaluation than same-battery analyses
suggested before. So the protocol, more than the representation, drives the difference from
published numbers. This agrees with our earlier proxy and protocol audits.

Result tables per arm: [step1_raw_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step1_raw_eis_lobo_results.csv),
[step2_pca_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step2_pca_eis_lobo_results.csv),
[step3_phys_eis_lobo_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step3_phys_eis_lobo_results.csv).
Pipeline code: [step1_raw_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step1_raw_eis_lobo.py),
[step2_pca_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step2_pca_eis_lobo.py),
[step3_phys_eis_lobo.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step3_phys_eis_lobo.py).

## 3. Matched comparison with the time-domain estimator

To compare the representations and not the model families, I ran the time-domain feature
set through the same pipeline: same regressors, same folds, same seeds, same rows. Six rows
had a missing charge-side feature, so I removed them (fallback 0.68%, disclosed). The
matched comparison uses 880 rows for all four arms.

| Arm | Pooled MAE | Pooled RMSE | Pooled R² | B0018 R² |
|---|---|---|---|---|
| Time-domain (Clean-8 features) | 2.53 | 3.21 | 0.884 | +0.515 |
| PCA-reduced EIS | 5.48 | 6.85 | 0.470 | −0.821 |
| Physical impedance features | 5.53 | 6.96 | 0.453 | −0.110 |
| Raw EIS | 5.83 | 7.11 | 0.430 | −0.612 |

The time-domain model is better in every battery and in every cycle-life block I checked.
It is also the only arm that stays positive on B0018, the battery from the separate
campaign. All three frequency arms are negative there. This matches the campaign split:
the impedance spectra do not transfer between the two campaigns as well as the
discharge-behavior features do.

Matched table: [step4b_matched_880_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step4b_matched_880_results.csv).
Per-battery and cycle-block slices: [step5_slices_results.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step5_slices_results.csv).
Mean and median summary: [step_summary_mean_median.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step_summary_mean_median.csv).

## 4. Verdict: a documented negative result for fusion

Your roadmap accepts a documented negative result at this decision point. The evidence in
this round supports one:

- The time-domain estimator is better in every slice I measured. No battery and no
  life-stage block favors any frequency representation.
- I also tested redundancy in a direct way. I blended the physical-impedance predictions
  into the time-domain predictions. Any blend weight makes the pooled R² worse: 0.884 with
  no blend, 0.876 at a 10% blend, 0.836 at a 30% blend.
- If the frequency branch is studied again later, the physical-impedance features would be
  the reasonable choice. Their median fold R² is at the same level as PCA (0.4098 vs
  0.4093), they degrade least on B0018, and their errors do not line up with the
  time-domain errors on two batteries. But today the accuracy gap (about 0.43 R²) is larger
  than this possible benefit.

**My recommendation:** do not start time–frequency fusion in Round 9 with this evidence.
Keep the time-domain model as the main estimator. Full reasoning:
[step6_verdict.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step6_verdict.md).
Per-arm summary: [step6_arm_summary.csv](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/step6_arm_summary.csv).

## 5. Disclosures

- **Model-selection and training budgets (your Round 7B caution):** all arms in this round
  used the same small Random Forest / Gradient Boosting grid, the same three seeds, and
  selection inside the training folds, on CPU. I quote the historical BPNN time-domain
  numbers only as background, because they come from a different model family. I do not use
  them for the matched claims above.
- **Row-set change:** earlier rounds used a different cycle numbering for the EIS-aligned
  rows. In this round I rebuilt the mapping on the raw .mat indices (886 rows), and then I
  matched all arms on 880 rows. So the old numbers are not comparable with these tables,
  and I do not mix them.
- **Proxy features:** the time-domain arm uses the accepted Clean-6 proxy-free set, plus
  the two borderline charge-duration features (cc_dur, cv_dur) and the two charge-side
  features from point 5.1. I state this next to every result table. The frequency arms have
  no discharge-duration or cycle-number-style features.
- The CS2_21 FULL-reference R² is corrected to positive 0.26 wherever Round 7B numbers are
  quoted. This report does not use CS2 numbers in its claims.

Verification scripts that recompute every number in this report from the stored prediction
files: [verify_step4b.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/verify_step4b.py)
and [verify_all_steps.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/0063f13413c3f514cb5fe65e9dd47f3fb03f07c8/Autoencoder/round8_stage3/verify_all_steps.py).
All checks pass.
