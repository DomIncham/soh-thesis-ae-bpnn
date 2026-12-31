# Round 9: Controlled Feature-Level (Early) Fusion (Stage 4)

Dear Advisor,

This report covers Round 9: the baseline decision between Clean-7 and Clean-8, the
label-mapping sensitivity check, the B0018 distribution probe, the controlled early-fusion
comparison, and the per-cell breakdown that decides whether frequency features earn a
place in the final estimator. All runs use the matched 880-row set from Round 8 under the
same nested validation protocol, the same Random Forest / Gradient Boosting candidate
grid, and three fixed seeds (42, 7, 2026). Every file is on
`github.com/DomIncham/soh-thesis-ae-bpnn`, and every link in this report points to one
fixed commit, so each number can be re-checked from the same files.

Plan and step tracker:
[round9_pae_plan.md](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/round9_pae_plan.md)

## 1. Task 1: Clean-7 vs Clean-8 baseline

I compared the two proxy-audited time-domain sets on the matched rows instead of assuming
either one. Clean-8 wins on both pooled metrics and on three of the four batteries.

| TD set | Pooled MAE | Pooled R² |
|---|---|---|
| Clean-7 (Clean-6 + ic_peak_V) | 2.8228 | 0.8717 |
| Clean-8 (Clean-7 + t_40_41) | 2.5249 | 0.8841 |

Per-fold R², Clean-8: B0005 0.8940, B0006 0.8870, B0007 0.9176, B0018 0.5155 (Clean-7:
0.8789, 0.8705, 0.8173, 0.4773). This reverses the historical Clean-7 preference from the
Round 4-era protocols, so Clean-8 is the time branch for everything below. A re-run of
Clean-8 gives the same pooled R² to three decimals (0.884) and stays within a few
thousandths on typical rows; one B0007 row moves by about 0.25, and a diagnostic script
traces that drift to a scikit-learn numeric change between library versions.

Task 1 script and outputs:
[t1_clean7_vs_clean8.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t1_clean7_vs_clean8.py),
[results](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t1_clean7_vs_clean8_results.csv),
[summary](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t1_clean7_vs_clean8.md),
[numeric-drift diagnostic](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t1_mismatch_diag.py).

## 2. Task 2: label-mapping sensitivity, closed from both sides

The slicing view (no retraining) says tighter label mapping does not unmask a frequency
advantage: on the ==1, <=2 and <=3 subsets, TD8 stays at 0.881 to 0.884 pooled while PHYS
stays at 0.410 to 0.453, with the ranking unchanged. To make sure this is not an artifact
of evaluating models trained on looser labels, I also retrained the frequency arms inside
the <=2 subset (474 rows) with the same nested protocol and seeds. Retraining did not
recover anything: PHYS falls from 0.4125 (sliced) to 0.3228 (retrained), PCA-EIS from
0.3769 to 0.3665.

| Arm (trained and tested inside the <=2 subset) | Pooled R² | [seed spread] |
|---|---|---|
| PHYS, retrained | 0.3228 | [0.3200–0.3240] |
| PCA-EIS, retrained | 0.3665 | [0.3423–0.3798] |

With TD8 at 0.8813 on the same 474 rows, the label-mapping question is closed as a
negative result from both the evaluation side and the retraining side.

Task 2 slicing:
[t2_labeldist_sensitivity.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t2_labeldist_sensitivity.py),
[table](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t2_labeldist_sensitivity.csv).
Task 2b retrained check:
[t2b_retrain_le2.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t2b_retrain_le2.py),
[table](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t2b_retrain_le2_results.csv).

## 3. Task 3: B0018 impedance distributions (diagnostic only)

Within comparable SOH ranges, B0018 differs from B0005/06/07: 23 of 34 feature-level
tests exceed the large-shift threshold, with the largest effects on Rct
(effect size +0.87/+1.00) and Rtot (+0.74/+0.99). The separate measurement campaign
remains a possible explanation, not an established cause, as you framed it in the Round 8
letter. This diagnostic is kept separate from the performance results below.

Task 3 files:
[t3_b0018_domain_shift.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t3_b0018_domain_shift.py),
[table](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t3_b0018_domain_shift.csv).

## 4. Task 4: controlled early fusion, five arms

All five arms share the same matched rows, the same nested folds, the same grid, and the
same three seeds; the number of PCA components for the PCA arm is selected fold-internally,
which I disclose as a slightly larger selection budget. The frequency partner is the
physical impedance set (17 descriptors), which was the best validated frequency
representation in Round 8.

| Arm | Pooled MAE | Pooled R² | [seed spread] | fold-MAE mean / median |
|---|---|---|---|---|
| TD only (Clean-8) | 2.5249 | 0.8841 | [0.8839–0.8842] | 2.7497 / 2.8023 |
| TD + phys (17 descriptors) | 2.4054 | 0.8922 | [0.8920–0.8925] | 2.5797 / 2.8154 |
| TD + Re, Rct only | 2.6446 | 0.8727 | [0.8718–0.8739] | 2.7573 / 2.8407 |
| TD + PCA-reduced EIS | 3.3716 | 0.7821 | [0.7807–0.7828] | 4.0533 / 3.4742 |
| Phys only (no TD) | 5.5268 | 0.4533 | [0.4484–0.4565] | 6.0528 / 6.2272 |
| PCA-EIS only (reference) | 5.4771 | 0.4702 | [0.4639–0.4742] | 6.3910 / 5.3319 |

The strict ablation you asked for is the first three rows: time-only, frequency-only,
time-plus-frequency. Concatenating the full physical set with the time features is the
only fusion arm that improves on time-only (about 0.008 R² pooled, outside the seed
spread of time-only). Adding just Re and Rct also lands below time-only (0.8727 vs
0.8841), and PCA-reduced EIS falls well short (0.7821). Phys-only lands at 0.4533, close
to the 0.455 Round 8 reported on its 886-row set, which I read as a check that the
protocol did not drift.

Task 4 script and outputs:
[t4_early_fusion.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t4_early_fusion.py),
[results](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t4_early_fusion_results.csv),
[summary](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t4_early_fusion.md).

## 5. Task 5: per-cell breakdown and the verdict

Because a pooled mean can hide one-cell effects, I sliced the saved predictions per
battery and per SOH band, reporting MAE first and flagging any slice with fewer than 13
rows as weak evidence.

Where fusion wins beyond the seed spread: B0007 (MAE 1.384 vs 1.761, a 0.38 gain),
B0018 (3.265 vs 3.633, 0.37), the 90 to 95 SOH band (2.069 vs 2.232, 0.16), and the bulk
of the data outside the weak early region (2.351 vs 2.471). Where it loses: B0006 as a
whole battery (3.304 vs 3.227) and the higher-SOH bands, including 85 to 90 (1.798 vs
1.720) and 95 to 100 (4.238 vs 4.031, a 12-row slice). Residual correlations say the same
thing in a different way: the fused arm's errors track the time-only errors (r = 0.97),
so the pooled gain is thin, and a reference arm whose residuals are close to
uncorrelated (r = 0.15) still hurts when fused, which tells me complementarity by
itself is not enough; the added features must also carry usable signal.

On your Task 5 wording: the improvement is not consistent, so this is a
documented negative result for early fusion, and the time-domain model remains the final
estimator. The fused arm is kept as evidence, not as the deliverable.

Task 5 slicing script and outputs:
[t5_slices_verdict.py](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t5_slices_verdict.py),
[table](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t5_slices_results.csv),
[verdict](https://github.com/DomIncham/soh-thesis-ae-bpnn/blob/6e0ef84421b86448e90c5c9384e34193e9c533bc/Autoencoder/round9_fusion/t5_verdict.md).

## 6. Why I did not re-run late fusion

Your Round 8 letter already tested prediction-level fusion: blending the frequency arm
into the time-domain prediction degraded the time model at every blending weight, and the
new per-cell breakdown does not overturn that. The one region where frequency features
looked complementary, early life and B0018, is where the diagnostic in Task 3 found the
impedance distributions shifted, so I read those gains as the frequency channel
compensating for a distribution the time features do not cover there, not as a generic
fusion effect. I kept the protocol at early fusion, as your letter asked.

## 7. Disclosures

- One grid deviation (a random-forest leaf parameter and a candidate count) was caught
  during a smoke test before the full runs and corrected; after the fix, the time-only
  arm reproduced the Round 8 pooled numbers to three decimals (0.884).
- Two slices in the per-cell table have fewer than 13 rows and are labeled weak evidence
  rather than results.
- The matched 880-row set discloses its 0.00% fallback rate in every script run; the
  physico-chemical join is asserted complete (880/880) in code.
- A runtime correction on my side: my earlier estimate for these tree-based runs was
  about an hour per arm; the actual cost is minutes per arm, which is why the whole
  matrix was rerun rather than sampled.

All files cited above are pinned to commit
`6e0ef84421b86448e90c5c9384e34193e9c533bc`.

Dom
