# Advisor Directives — Live

> This file contains active rules and current constraints only. Historical detail is kept in `advisor_rounds/advisor_directives_archive.md` and the round records in `advisor_rounds/`.

---

## Advisor's Core Principles (Apply to All Decisions)

### The 4-Rule Justification Framework
Every design choice — method, parameter, network structure, preprocessing technique, or evaluation strategy — must be defended with:

1. **Options considered:** What alternatives were evaluated?
2. **Suitability:** Why is the selected method appropriate for this problem?
3. **Quantitative evidence:** What metrics/experiments support the choice?
4. **Side-effect check:** Does the choice affect data leakage, generalization, or real-time implementation?

These justifications must appear in the Methodology and Experimental Setup sections of the final paper — not only in presentations.

### Cardinal Rule: Do Not Assume — Compare
> **"Do not first decide that a method is correct and then find a reason to support it. Every important design choice should be supported by comparison, validation, or quantitative evidence."**

### Critical Principle: PCA Variance ≠ SOH Relevance
> **"High PCA variance does not necessarily mean high relevance to SOH. A component with large variance may not be important for battery degradation, while a component with smaller variance may still contain useful SOH information."**  
> PCA variance retention is a **data compression metric**, not a **feature relevance metric**. The final bottleneck must be selected by downstream SOH prediction performance, not by PCA explained variance alone.

---

### Permanently Forbidden (Advisor has rejected these — never repeat)

| # | Forbidden Claim/Action | Correct Alternative |
|---|---|---|
| 1 | "AE bottleneck = 9 because PCA retains 99% variance" — PCA ≠ AE; different dimensionality-reduction mechanisms | Bottleneck selected via inner-validation on downstream SOH metrics |
| 2 | "Cubic Spline preserves the true physical shape" — Cubic Spline can produce overshoot; does not guarantee physical correctness | "PCHIP was selected because it avoided the overshoot observed with Cubic Spline and better preserved the local shape of measured EIS points" |
| 3 | "Moving Average causes data leakage" — only true for centered (future-peeking) MA; causal MA does not leak | "Any smoothing method using future-cycle information would compromise real-time prediction" |
| 4 | "Perfect reconstruction" without quantitative evidence | Report MSE/RMSE/MAE for train/val/unseen-test, with mean ± std |
| 5 | "The AE is the root cause of the correlation flip" — causality not proven | "AE latent representation exhibits instability under unseen battery domain" (latent feature instability / cross-battery domain shift) |
| 6 | "Mean Prediction Trap" (informal terminology) | "Prediction collapse toward a near-constant value" or "regression toward the mean" |
| 7 | PCHIP interpolated curves are "ground truth" | Only raw measured EIS points are experimental reference; PCHIP = fewer interpolation artifacts relative to measured points |
| 8 | Locking bottleneck at 17 based on PCA 95% variance alone | PCA provides an initial candidate; final bottleneck selected by inner-validation performance |
| 9 | 300 epochs = no overfitting | Implement EarlyStopping with ModelCheckpoint based on inner-validation loss |
| 10 | "Capacity fluctuations are caused by rest-time recovery or sensor error" — unless NASA documentation confirms | "Capacity fluctuations **may be associated with** recovery effects, measurement variability, or other experimental factors" |
| 11 | B0018 as permanent held-out test set without rotation → turns it into development data | Complete 4-fold LOBO: B0005, B0006, B0007, B0018 each serve as unseen test in turn |
| 12 | Tolerance=3 selected based on data retention rate only (99.89%) | Compare Tolerance=1,2,3 using **downstream SOH metrics** (MAE, RMSE, R²) |
| 13 | "Shallow Network + L2 Regularization will force smooth monotonic degradation" — L2 prevents large weights, not non-monotonicity | Select architecture and L2 coefficient through validation experiments |
| 14 | EIS is assumed to be the best input for SOH | Must establish time-domain baseline and compare under identical protocol |
| 15 | Smoothing applied to make Nyquist plots "look better" | Smoothing an incorrectly processed signal only produces a smoother incorrect signal |
| 16 | "EIS + discharge features + cross-battery evaluation" claimed as our novelty — already published: Sardar et al. 2026, *Batteries* 12(8):291, DOI 10.3390/batteries12080291 (admits proxy leakage itself, no proxy-free version) | Target the proxy-free, partial-window, unseen-battery gap (R3-C4) |

### Style & Language Rules

- **English level:** A2-B1. Short sentences (Subject-Verb-Object). Remove all unnecessary adverbs.
- **No overclaiming.** Every statement must be supported by quantitative evidence.
- **Never treat interpolation outputs as physical ground truth.** Only raw measured points are experimental reference.
- **When evidence is insufficient:** use "may be associated with" / "potentially related to" / "suggests the possibility of."
- **Confidence language:** "is observed," "the results indicate," NOT "proves," "confirms," "guarantees."
- **Standard metrics required for all experiments:** MAE, RMSE, R².
- **For AE reconstruction:** add Re(Z) RMSE, Im(Z) RMSE, Normalized RMSE, and relative error (Mean ± Std).

---

## Round 1–2 Historical Archive

The resolved Round 1–2 record is maintained in `advisor_rounds/advisor_directives_archive.md`. It is not loaded during normal sessions.

## Round 3 Historical Record

Round 3 is resolved. Its detailed record is `advisor_rounds/round_03_literature_gap_audit.md`.

The active consequences are: nested LOBO for unseen-battery evaluation; explicit target-proxy auditing; row-set discipline; full-paper citation verification; and reporting the AE as a documented negative result unless new evidence or an explicit advisor directive changes the direction.

## Round 3 (Historical Detail — retained below for traceability; load the separate round record for normal historical review)
**Source:** `Comment Prof and Report/Literature_Gap_Audit_NASA_SOH.pdf` — Advisor's audit, basis: Round 2 Progress Report (2026-09-25) + 2022–2026 literature search.
**Status:** ⏳ NOT YET ADDRESSED
**Advisor's verdict:** No data-processing error found in our pipeline (capacity data matches original NASA files: 168/168/168/132 cycles; min SOH 69.9/57.2/74.4/72.9%). Our lower scores come from a **stricter protocol and different inputs, not mistakes**. Core message: convert our strictness into novelty.

### The 7 Score-Gap Factors (ordered by expected impact)
| # | Factor | Typical high-score papers | Us | Effect |
|---|---|---|---|---|
| 1 | Train/test split | Random or chronological split inside one battery | Nested LOBO — test battery never seen | **Largest.** Random → battery-wise dropped R² 0.979 → 0.786 [11] |
| 2 | Capacity-proxy inputs | Q(k−1) [3]; previous-cycle maximum capacity [4]; cycle number, discharge duration [11]; accumulated charge, cycle index [10] | TD feature list not yet audited | **Very large** — CC discharge: Capacity = I × t, model is given the answer |
| 3 | Training batteries | 34 NASA cells, 24 for training [13] | 4 batteries; final model may train on only 2 | Two batteries cannot represent cell-to-cell variation |
| 4 | Extrapolation | Not an issue with same-battery splits | B0006 falls to 57 %SOH (others stop 70–74%) | Chen et al. [9] (physics-consistent monotone LightGBM + covariance alignment + conformal; LOCO 2-train/1-test — closest to our conditions): B0006 only R² 0.25→0.53 |
| 5 | R² computation | One R² pooled over many batteries | Per battery (narrow SOH range, std 8–12 %SOH), then averaged | Pooling adds between-battery variance to the denominator → inflates R² at the same RMSE |
| 6 | SOH definition/units | Q/2.0 Ah nominal, Q/Q₀, or 0–1 fraction | Q/Qref (first 5 cycles), %SOH | RMSE 0.02 looks small but = only 1–2 %SOH; unify units first |
| 7 | Discharge cut-off voltages | No effect with same-battery splits | B0005 2.7 V / B0006 2.5 V / B0007 2.2 V / B0018 2.5 V | min-voltage, voltage-drop, duration features have different scales → domain shift |

### R3-C1: Evaluation Protocol Fixes (within 1 week; may improve scores without changing the model)
- **Advisor's Directive:** After inner validation selects hyperparameters, **re-fit the final model on ALL THREE training batteries** before testing. Alternative: make the inner loop a 3-fold LOBO. Expected to help the B0006 fold most.
- **Reporting standard:** R² both as per-fold mean AND pooled; RMSE in both %SOH and Ah; **add MAPE**. Unify units before any literature comparison.
- **Repository checks required (from audit):**
  - Does the TD model use all 636 discharge cycles, or only EIS-aligned cycles (tolerance=1 keeps ~51%)?
  - TD-Ridge RMSE 4.35 suggests full discharge duration is NOT an input — but every feature must still be listed and checked (R3-C3).
  - Confirm whether the model is re-fitted on all three training batteries after inner selection.

### R3-C2: Protocol-Gap Experiment (directly becomes a thesis section)
- With identical features and model, run three splits: (i) random, (ii) chronological within each battery, (iii) nested LOBO.
- Expected: random split reaches R² > 0.97 — quantifies how much published accuracy comes from the protocol alone.

### R3-C3: Target-Proxy Audit (MOST IMPORTANT scientific question)
- List every TD feature; label each `safe` or `proxy`. Proxies include: discharge duration, end-of-discharge time, ∫I dt (accumulated Ah), cycle index, previous-cycle capacity.
- Run three settings under the same nested LOBO × 3 seeds:

| Setting | Purpose |
|---|---|
| **TD-All** | Current feature set (for comparison) |
| **TD-Proxy-Free** | Honest unseen-battery capability |
| **Oracle-proxy** (I × t only) | Should reach R² ≈ 1 — explains where high published scores come from |

### R3-C4: Novelty Constraint — Closest Published Paper (Verified)
- **Sardar S. A. et al. 2026**, "Multi-Source Impedance and Discharge Feature Learning for Cross-Battery SOH Estimation of Lithium-Ion Batteries," *Batteries*, 12(8):291, DOI 10.3390/batteries12080291 (2026-08-06).
- NASA 34 cells / 1,830 EIS–SOH pairs; RF/ET/GB/HGB/XGBoost. Random: R² 0.979 / RMSE 2.18%. Strict battery-wise (7 unseen): R² 0.786 / RMSE 7.37%. Repeated battery-wise (5 partitions): R² 0.881 / RMSE 3.22% (RF).
- **Their features (audit Section 3 table):** EIS = Re/Im statistics, slopes, Nyquist area, resampled points, NASA-provided Re and Rct. TD = mean voltage, voltage drop, discharge duration, current/temperature, cycle number, EIS index. Stated limitations: discharge duration + cycle number act as indirect SOH proxies; EIS resampling not frequency-aligned.
- **Benchmark positioning (audit summary):** under a strict unseen-battery protocol with only B0005/06/07/18, recent 2026 papers report R² ≈ 0.53–0.88 and RMSE ≈ 4–7 %SOH; our TD-BPNN (R² ≈ 0.85, RMSE 3.59 %SOH) is at the same level or slightly better. However, R² 0.85 is NOT yet a novelty claim because: (1) TD features have not been audited for capacity proxies; (2) the final model may be trained on only two batteries; (3) [11] already combines EIS + discharge features + cross-battery evaluation.
- **They admit proxy leakage themselves** (discharge duration + cycle number) and do NOT report a proxy-free version → **this is the gap we target.**
- Conclusion: "EIS + discharge features + cross-battery evaluation" is already published — cannot be our novelty. Interim strengths (stricter nested protocol, PCHIP/frequency-assumption analysis, evidence EIS-only fails unseen batteries) show research quality but are not yet a new contribution.
- **Suggested thesis title:** *Proxy-Controlled, Cross-Battery SOH Estimation from Partial Charge/Discharge Windows: Quantifying the Protocol Gap on the NASA Dataset* ("Cross-Dataset" if cross-dataset validation succeeds).
- **Three claimable contributions:** (1) quantify how much published accuracy comes from protocol + capacity proxies (protocol-gap + oracle proxy); (2) unseen-battery accuracy under proxy-free, partial-window conditions; (3) cross-dataset validation.

### Literature Pattern — Comparison Table Digest (audit Section 4, 2022–2026)
Yellow rows in the audit = strict unseen-battery (LOBO/LOCO) protocol; green row = this thesis. Values below are transcribed from the audit PDF — verify against full texts per R3-C9 before citing.

| # | Study (journal, year) | Validation | Key reported result | Notes |
|---|---|---|---|---|
| 1 | Zhang D., TCN (Front. Energy Res., 2022) | Same battery, chronological (start cycle 90) | RMSE ≤1.80 %, MAE ≤1.46 % | NASA B5/7/18; temperature-variation-rate HI |
| 2 | Dong H., improved GPR (IJES, 2022) | Not stated | RMSE <1.5 % | dQ/dV, dV/dT; abstract-level info only |
| 3 | Xu G., STL-LSTM (PLOS ONE, 2024) | Same battery, first 50/70 % | RMSE ~0.016–0.019 Ah | Charge-time windows 3.9–4.0/4.0–4.1 V + Q(k−1) proxy |
| 4 | Giuliano A., Transformer TL (Energies, 2025) | Pre-train NASA → 1-epoch fine-tune Oxford | RMSE 0.0146 | NASA 34 cells; previous-cycle capacity proxy |
| 5 | Salem N., short-term discharge (Energy Reports, 2026) | Chronological 80/20, same battery | R² 0.90 (full) / 0.94 (10-min); RMSE 0.023–0.030 | 10/20/30-min partial windows; no cross-battery test |
| 6 | Okour M., limited voltage (JLPEA, 2026) | Random 80/20 | R² 0.92–0.96; RMSE 1.28–2.87 %SOH | Only 5 early-discharge voltage points (1-min sampling) |
| 7 | Zhao Y., GAF-CNN-LSTM (Sci. Rep., 2025) | Same battery, 50 % training | R² ~0.995; RMSE ≤0.004 | IC curves from CC charging; NASA 4 + Oxford |
| 8 | Mohamud N., BiLSTM–RF (Batteries, 2026) | LOBO-CV | RMSE 0.0229 (B0007) | Wavelet-denoised V/I/T, ICA, PCA; only partial results listed |
| 9 | Chen B., physics-consistent (Batteries, 2026) | LOCO (2 train, 1 test) | B0006 R² 0.25→0.53; mean RMSE 0.0499→0.0425 | 13 charge-side HIs + cycle index; closest to our conditions |
| 10 | Zhao J., EWDC (Energies, 2026) | LOBO within each dataset | R² 0.975; RMSE 1.21 %; MAE 0.65 % | 17 CC-CV charge HIs incl. cycle index + accumulated charge; ΔSOH recursion from ŷ₁ = 1 |
| 11 | Sardar S. A. (Batteries, 2026) | Random / battery-wise (7 unseen) / repeated | R² 0.979 / 0.786 / 0.881; RMSE 2.18 / 7.37 / 3.22 % | Closest to this thesis; admits proxy leakage |
| 12 | Meng Y., HSSA-Mamba (Batteries, 2026) | Not detailed; out-of-sample B28 | MAE 0.89 / 1.46 / 2.71 % (11/5/4-cell scales) | Mamba + Q-former fusion; discharge V/I/T + EIS |
| 13 | Shi X., DS-Transformer (Sci. Rep., 2026) | Battery-wise 24/5/5 cells | R² 0.978 (pooled); RMSE 1.67 %; MAE 1.24 %; MAPE 1.51 % | NASA 34 cells / 2,794 pairs; full-discharge sequence implicitly contains discharge time |
| — | **This thesis: TD-BPNN** | Nested 4-fold LOBO × 3 seeds | R² 0.85; RMSE 3.59 %SOH | Strictest protocol in the table |

**Pattern in the table:**
- Same-battery split or random split → R² 0.90–0.995 (rows 1, 3, 5, 6, 7)
- Strict cross-cell, only 3–4 cells, no capacity-proxy inputs → R² 0.53–0.88, RMSE 4–7 %SOH (row 9)
- LOBO but proxy-laden features → still very high (EWDC 0.975; DS-Transformer 0.978)
- This thesis: strictest protocol → R² 0.85
- MAPE: most papers do not report it (only DS-Transformer: 1.51 %) — so it was not a separate column in the audit; we must add MAPE to our own results (R3-C1)
- Journal quartiles are not listed in the audit — check JCR/SJR before citing (R3-C9)

### R3-C5: Proxy-Free Accuracy Improvements (ordered by expected benefit / effort)
1. **Charging-segment features:** all 4 batteries share the same charge protocol (CC 1.5 A → 4.2 V → CV); only discharge cut-offs differ. Use CC-charge time in fixed voltage windows (3.9–4.0 V, 4.0–4.1 V), CV-phase time, IC-peak voltage/height. Naturally aligned across batteries; partial-window by design (approach of audit refs [9],[10]).
2. **Fixed voltage window for discharge features:** e.g. 4.0 → 3.6 V (all batteries pass through it) instead of whole-cycle minimum voltage / total time.
3. **Self-referenced normalization:** divide/subtract each feature by the same battery's first-cycle value. No label needed at deployment; removes initial cell-to-cell offsets (B0006 starts at 2.035 Ah vs ~1.86 Ah for others). Low cost, potentially large gain.
4. **Monotonic / physical prior:** predict degradation increment ΔSOH and accumulate it (as EWDC [10]), or add a monotonicity penalty to the BPNN.
5. **Window-length curve:** RMSE vs window length (5/10/20/30 min, or ΔV = 0.1/0.2/0.3 V) — answers "how little data is enough?"; key figure for the partial-cycle contribution.

### R3-C6: Wider Validation
- **Within NASA:** add B0025–B0056 (similar conditions) → training grows from 3 to 10+ batteries; show a learning curve of LOBO performance vs number of training batteries.
- **Cross-dataset:** develop and freeze the model on NASA, then test directly on CALCE CS2 (dataset used by EWDC [10] → directly comparable); Oxford later if time allows.

### R3-C7: Role of EIS and the Autoencoder
- Replace the 256-dim interpolated spectrum with a few scalars (NASA-provided Re and Rct, \|Z\| range, arc height) as auxiliary fusion features.
- Keep fusion in the main method ONLY if it clearly beats TD-only.
- **Move the AE to the ablation / negative-result section** (AE-TD R² 0.43 vs raw TD 0.85). Do not keep the AE just to match the old thesis title.

### R3-C8: Information to Send Back to Advisor
1. Complete definition of every TD feature (code path and formula).
2. Whether the model is re-fitted on three batteries after inner selection.
3. Number of TD samples, and whether only EIS-aligned cycles are used.
4. Per-fold R² / RMSE, and pooled R².

### R3-C9: Citation Verification Rules (before using ANY number from the audit)
1. Open the full paper; confirm the value, unit, and split protocol yourself.
2. Cite the original paper, not this audit summary.
3. Convert all compared numbers to the same unit (%SOH) and note the protocol next to each value.
4. Check journal quartile (JCR/SJR).
- The literature comparison table (13 studies, 2022–2026) and IEEE reference list [1]–[14] live in the audit PDF, written for direct reuse in Ch. 2.
- One Sci. Rep. 2025 paper ("Cycle based state of health estimation of lithium ion cells using deep learning architectures") was not accessible (rate-limited) — not yet included.

### Thesis Chapter Mapping (audit Section 6)
| Chapter | What to include from the audit |
|---|---|
| Ch. 1 Introduction | Research gap: EIS + discharge + cross-battery exists [11]; open problem = proxy-free, partial-window, unseen-battery SOH. State contributions (R3-C4). |
| Ch. 2 Literature Review | Comparison table extended to 20–30 papers; group by (A) time-domain (B) EIS (C) fusion (D) cross-battery (E) cross-dataset (F) partial-cycle; use the pattern table to explain why published R² varies so much. |
| Ch. 3 Methodology | Justify nested LOBO, fold-train-only normalization, leakage probes, SOH definition, proxy-feature definitions (R3-C3); cite weaker protocols as motivation. |
| Ch. 4 Results | Protocol-gap experiment (random vs chronological vs LOBO); TD-All vs TD-Proxy-Free vs oracle; window-length curve; final table vs literature in unified units. |
| Ch. 5 Discussion & Limitations | The 7 score-gap factors; EIS frequency assumption; cycle-level vs real-time estimation. |
| Appendix | Negative results: AE on EIS and TD features; interpolation ablation; tolerance ablation. |

---

*Last updated: 2026-09-29 — Round 2 marked resolved (Steps 1–18, 2026-09-25); Round 3 (Literature Gap Audit, 2026-09-26) appended as R3-C1…C9; Forbidden Claim #16 added.*
*Next update: Append Round 4 as new section.*
---

## R3-C7 Outcome (Historical Detail — Appended 2026-10-06 — Phase 5, item 7.4)

### The AE Is Demoted to a Documented Negative Result (measured, not assumed)

Per the advisor's R3-C7 directive ("move the AE to the ablation / negative-result section"), the
evidence below is complete and the demotion is now a standing directive:

| Evidence | Numbers |
|---|---|
| AE-on-TD vs raw TD features (BPNN, same LOBO) | R² 0.43 vs **0.85** — AE features strictly worse |
| AE on EIS vs PCA on EIS (R² gain over raw) | AE **+0.08** vs PCA **+0.61** — AE loses to a linear projection |
| AE reconstruction target | the interpolated 256-dim input, not the measurement (+0.1 mΩ offset; B0006 anomaly is AE-specific) |
| E_fusion (EIS latent anchored by TD) | R² +0.73 < TD-only 0.85 — the EIS latent adds nothing once TD features are present |

**Claim (approved phrasing for the thesis):** "the autoencoder bottleneck adds no measurable value
on either modality; its latent space reconstructs the interpolation grid rather than the impedance
measurement; PCA is the stronger EIS reducer. The AE is reported as a negative result and the
pipeline proceeds without it."

**Consequences:**
1. Thesis direction = **proxy-audited, partial-window, unseen-battery SOH estimation** (TD-BPNN main pipeline). The title no longer needs "Autoencoder".
2. AE material goes to the Appendix / negative-results section: AE on EIS, AE on TD, interpolation ablation, tolerance ablation.
3. Advisor email (2 questions: EWDC [10] reference; title qualification) blocks **citations/title only** — Ch. 4–5 drafting proceeds without it.
4. Chapter 2 literature numbers must not be quoted until R3-C9 verification is done.

### R3-C9 Resolution Part 1 — EWDC [10] identified and verified (Historical Detail — 2026-10-06)

**Source verified:** Zhao, J.; Qian, X.; et al. "Unseen-Cell SOH Prediction via Energy-Aware
Warm-Up and Degradation-Consistency Constraints." *Energies* 2026, 19, 4326.
DOI 10.3390/en19184326. Local PDF: `Journal Discovery/Journal Prof Recommend/`.

Verified facts (read from the full paper, not the audit summary):
1. **The 0.975 is NOT a random-split number.** Protocol = within-dataset, source-only LOBO
   (3 source cells train, 1 held out), same batteries as ours: B0005/06/07/18 + CS2-35..38.
   Average R2 0.975 / RMSE 1.21% / MAE 0.65% over the 8 held-out cells, 10 runs.
2. **But the comparison to our proxy-free numbers is still not direct**, for three reasons:
   (a) Feature set = 17 charge-segment HIs **including the cycle index** and cumulative charged
       quantity - proxy-laden by our R3-C3 standard (comparable arm is our TD-All, not Clean-6/8).
   (b) SOH definition = Q/Q0 with y1 = 1 by definition, and the recursive predictor is
       **anchored at yhat1 = 1**. Our 5.4 dSOH test was rejected (0.810 -> -4.785) under Q/Qref
       without that anchor - the anchor, not the recursion, is the difference.
   (c) Their ablation "None" (graph + dSOH recursion, no warm-up/constraints) = R2 0.934,
       worse than the direct GNN baseline 0.950 - the recursion alone is not the win.
3. Per-cell: B0018 fold R2 0.946 (no B0018 collapse - consistent with cycle-index + anchor
   features carrying per-battery scale).
4. **Consequence for the thesis:** compare EWDC 0.975 against our TD-All 0.927 (same LOBO
   protocol), noting (a)-(c). Never against Clean-8 0.810 as if like-for-like.
5. Advisor question 1 is now ANSWERED locally - the email question reduces to the title
   question only. Citation usable in Ch.2 after journal-quartile check (Energies).

### R3-C9 Resolution Part 2 — all 13 studies verified (Historical Detail — 2026-10-06)

Full table: `Autoencoder/round3_phase1/r3c9_citation_verification.md`. Summary of verified facts:

1. [11] Sardar: random ET R2 0.9788 -> battery-wise 0.7855 CONFIRMED verbatim from the PDF.
2. [9] Chen: B0006 LOCO R2 0.2464 -> 0.5286 CONFIRMED (audit said 0.25 -> 0.53). They use 3 cells,
   SOH = Q(c)/Q(1), and cycle index as an explicit input; conformal intervals self-declared
   "not fully calibrated under severe domain shift".
3. [10] EWDC 0.975 = within-dataset LOBO (Part 1 above); compare only with our TD-All 0.927.
4. [3] Q(k-1) explicit input; [4] previous-cycle capacity + cycle number inputs; [9]/[10] cycle
   index. Every strong unseen-battery claim in the list is proxy-laden -> supports Clean-8 framing.
5. [7] is the only cross-battery R2 ~0.98 result (Oxford, 1-train/rest-test, per-cell capacity
   ratio) — smallest, cleanest scope; annotate in Ch.2.
6. B0006 is the common wall across [9], us, and (softly) [10] B0018.

**Ch.2 citation table is UNBLOCKED.** Advisor email now has one question left (title phrasing).
Quartiles: confirm on JCR/SJR before finalising the thesis PDF (approximate list in the file).

---

## Round 5 (Source: `Comment Prof and Report/Comment Prof/Round 5 Advisor Comment.txt`, received 2026-10-15)

**Status:** ⏳ ACTIVE. Advisor's verdict on Round 4: the corrected nested LOBO results are much
clearer; **Clean-7 replaces Clean-8 as the current strongest proxy-audited feature set** (agreed).
The domain-shift/range-alignment direction is named as the next research direction — NOT further
AE optimization or broad model expansion — but only after the two consistency checks below.

### R5-C1: CALCE selection must use rotated battery-wise validation (answers the report §3 question)
"Yes, please also use rotated battery-wise validation for the CALCE-related selection stages, so
that the model-selection protocol is consistent throughout the study. The outer test battery/cell
must remain untouched, and the validation score should be aggregated across the available
source-training batteries before the final refit."
→ Change: CALCE selection stages (within / transfer / adapt1 / adapt2) rotate the inner validation
over the available source-training batteries (like NASA lobo3), aggregate the validation score,
then refit on the full pool and test on the untouched battery. Rerun all CALCE arms.

### R5-C2: Test Clean-5T (new feature set) vs Clean-6T on cross-dataset transfer
"Since Clean-7 is now stronger than Clean-8, the corresponding CALCE-compatible feature set should
also be tested. Please evaluate **Clean-5T = Clean-7 minus the two unavailable temperature
features** (dis_mean_T, ch_mean_T), and compare it directly with the current Clean-6T. This will
tell us whether t_40_41, which no longer improves the corrected NASA result, also affects
cross-dataset transfer."
→ Clean-5T = {dis_V_slope, cc_dur, cv_dur, cv_I_slope, ic_peak_V} — a NEW 5-feature set
(Clean-6T minus t_40_41; Clean-6T = Clean-7 − temps + t_40_41). S4 proxy-ban still applies.

### R5-C3: Revise the transfer-failure interpretation
"The residual transfer failure is consistent with domain/range shift, but it has not yet been
proven to be caused by domain shift. Also note that removing the two proxy-equivalent features
greatly improved the transfer result, so they appear to have amplified the cross-domain mismatch
even though they were not necessary for within-CALCE performance."
→ Report wording must use "consistent with", not "caused by"; add the proxy-amplification
observation (transfer median −37 → −2.8 when the two proxies were removed, while within-CALCE
median stayed 0.589 → 0.573).

### R5-C4: Correct the B0006 inner-fold description in report §1.1
"When B0006 is the outer test battery, B0006 must not appear in any inner training or validation
fold." The report §1.1 currently describes the B0006 outer fold with a single inner validation
battery (B0005) and says B0006 "is one of the three training batteries in the other two inner
folds" — that is an incorrect description of a rotated inner loop. Verify the implementation and
the recorded CSV, fix the description, and add a structural check that the outer battery is absent
from every inner train/val set.

### R5-C5: Deliverable and next direction
"After these final consistency checks, send me the updated comparison only. If the cross-dataset
gap remains, the next research direction will focus on domain-shift/range-alignment analysis,
rather than additional AE optimization or broad model expansion."
→ Report = updated comparison table only (Clean-5T vs Clean-6T, rotated-selection CALCE results,
B0006 correction). If the gap remains → domain-shift/range-alignment direction (start with the
target-range observation, report §6 point 2).

*Last updated: 2026-10-15 — Round 5 appended (2 rerun items + 2 text corrections + deliverable).*---

## Round 6 (Source: `Comment Prof and Report/Comment Prof/Round 6 Advisor Comment.txt`, received 2026-10-20)

**Status:** ⏳ ACTIVE. Advisor's verdict on Round 5: the protocol and feature-set comparison are
sufficiently consistent; move to the next research question. Round 6 = **Domain-Shift Diagnosis
and Range-Alignment Analysis**.

### R6-C0: Feature-set policy for the zero-shot cross-dataset analysis
- **Clean-5T = primary proxy-audited feature set** for the main zero-shot cross-dataset analysis.
- **Clean-6T remains as an ablation**, especially for adaptation experiments — t_40_41 still helps
  the warm-adaptation case (adapt2: C6T better on all 8 cells) even though it is not needed for
  within-CALCE estimation.

### R6-C1: Wording correction — range overlap
The report must NOT say "the target ranges do not overlap." NASA SOH 57–101% and CALCE 87–113%
**partially overlap at approximately 87–101%**. Correct phrasing: "a substantial range mismatch
with partial overlap." Applies wherever the range-mismatch claim appears.

### R6-C2: Diagnosis BEFORE adaptation (ordered, the Round 6 core)
1. **Feature distribution comparison** — NASA vs CALCE per Clean-5T feature: range overlap,
   distribution shift, and % of CALCE samples outside the NASA training range.
2. **Common-SOH-range diagnostic** — evaluate only on the ~87–101% overlap band. NOT a final
   performance result; purpose = how much of the transfer failure is SOH-range extrapolation.
3. **Feature-support split** — CALCE samples inside vs outside the NASA feature support;
   compare prediction errors per group → is feature-range extrapolation driving the failure?
4. **Simple deterministic baseline** — Ridge on exactly the same Clean-5T features and protocol.
   Only to check whether the failure is BPNN-specific instability or a broader domain-shift
   problem. **Do not expand into a large model-comparison study.**
5. **Range/domain alignment in increasing levels of target information:**
   (a) source-only scaling alternatives first;
   (b) unsupervised target-domain feature alignment — target TRAINING cells only, never the
       held-out test cell;
   (c) simple one-cell output calibration before any additional NN fine-tuning.

### R6-C3: Protocol invariants (unchanged)
- Rotated battery-wise validation and outer-test isolation stay exactly as in Round 5.
- Keep the estimator configuration as controlled as possible.

### R6-C4: Fallback-rate disclosure (new standing requirement)
The selection fallback rate is still relatively high, including within-CALCE runs. Therefore:
- do NOT attribute divergence/fallback behavior only to NASA→CALCE domain shift;
- record the fallback rate in every Round 6 experiment;
- keep selection instability from becoming a confounding factor.

### R6-C5: Report format — compact progression
raw transfer → common-range diagnosis → feature-support diagnosis → simple baseline →
range/domain alignment. Purpose: identify WHY transfer fails, then how much of the gap the
simplest defensible alignment method recovers. Do not return to AE optimization or broad
feature/model expansion at this stage.

*Last updated: 2026-10-21 — Round 6 appended (R6-C0…C5: Clean-5T primary, overlap wording,
diagnosis-first sequence, fallback-rate requirement, progression report format).*
## Round 7 (Source: `Comment Prof and Report/Comment Prof/Round 6B Advisor Comment.txt` +
`Round 6B _Dom_Research_Roadmap_After_Round6.pdf`, received 2026-11-13)

**Status:** ⏳ ACTIVE — Stage 2 (Round 7 target-data-efficiency) now UNLOCKED. Advisor's verdict on
the Round 6B report (received 2026-11-17, `Round 7 Advisor Comment.txt`): comparison clear; warm
fine-tuning alone is the primary adaptation method going forward; **Round 6B and Round 6 are
COMPLETE** (see R7-C5). Original diagnosis from the Round 6 report stands: feature-space domain
shift is the leading explanation for NASA→CALCE transfer failure. Round 7 proper = Stage 2
(target-data-efficient transfer learning) — PAEV plan required before any experiment runs.

### R7-C0: Lc = warm fine-tuning + output calibration, not calibration-only
- Current Lc: BPNN is warm-fine-tuned on the labeled CALCE cell first, then affine output
  calibration is fitted on the SAME cell. The reported Lc improvement cannot be attributed to
  output calibration alone.
- Required 3-way comparison using the SAME labeled target cell:
  1. **Calibration only** — NASA-trained BPNN completely frozen; fit y = a·ŷ + b on one labeled
     CALCE cell; apply to the other seven cells.
  2. **Warm fine-tuning only** — the existing Adapt2 result.
  3. **Warm fine-tuning + calibration** — keep the current Lc result, but rename it accordingly.
- Compare on exactly matched test cells and seeds. Answer: does the remaining improvement come
  mainly from a simple output-scale correction or from changing the network weights?

### R7-C1: Reporting corrections
- **"gap recovered" definition**: if the current percentage is relative MAE reduction from L0,
  call it **"MAE reduction relative to matched L0"**. If reporting actual transfer-gap recovery,
  use within-CALCE performance as the reference floor and compute recovery on matched row sets.
- **Unique cycles vs prediction instances**: 49,220 and 39,870 are prediction rows accumulated
  across pool/seed runs, NOT unique battery cycles. Distinguish them in the report. For statistical
  evidence, emphasize run-level consistency (e.g. 10/10 runs, paired run-level test) rather than
  treating repeated prediction rows as independent observations.
- **La-quantile**: remains documented as a degenerate alignment; do NOT treat as successful recovery.

### R7-C2: Round 6 closure condition + roadmap after Round 6 (Stages 1–5)
- After the corrections + calibration-only experiment, Round 6 can be considered COMPLETE.
- Do NOT start a more complex domain-adaptation model yet. First see whether simple output
  calibration alone explains most of the remaining benefit.
- **Stage 1 (Round 6B)** — Calibration closure (R7-C0). Immediate priority.
- **Stage 2 (Round 7)** — Target-data-efficient transfer learning: levels 0/1/2/3 labeled target
  cells + full target-domain training reference; per level compare zero-shot, output calibration,
  warm fine-tuning, training from scratch where applicable; held-out test cells completely excluded
  from model selection/alignment/calibration/fine-tuning; repeat target-cell selection across
  multiple splits; track accuracy AND data cost (cells, labeled cycles, training time, inference
  cost). Expected: target-data learning curve (labeled cells vs MAE/RMSE); transfer vs full
  retraining; minimum target-data level to reach ~80–90% of full-retraining performance.
- **Stage 3 (Round 8)** — Frequency-domain SOH branch: no broad AE optimization; simple
  interpretable representations first (raw EIS, PCA-reduced EIS, compact physically meaningful
  impedance features); fit PCA/scalers/selection only inside training folds; same unseen-battery
  validation discipline as time-domain branch; compare frequency-only vs current time-domain
  estimator with matched cells and metrics. A documented negative result is acceptable.
- **Stage 4 (Round 9)** — Time–frequency fusion: current proxy-audited time-domain feature set as
  the time branch; only the best validated frequency representation from Round 8; early fusion first
  (concatenate under the same nested validation protocol); simple late-fusion only if early fusion
  shows credible benefit or clear complementary error pattern; strict ablation time-only /
  frequency-only / time-plus-frequency; avoid complex attention/transformer/new AE architectures
  unless simple fusion evidence clearly motivates them. Keep fused model only if the gain is
  consistent and not driven by one cell or one seed; otherwise retain the simpler time-domain model
  and document the fusion result honestly.
- **Stage 5 (Round 10)** — Final generalization benchmark: freeze the method; same-dataset
  unseen-battery, cross-condition, NASA→CALCE zero-shot, selected unlabeled alignment, selected
  few-shot adaptation with minimum defensible target data; identical reporting conventions across
  settings (MAE, RMSE, R², per-cell values, variation across repetitions, failure/fallback rates).
  After this benchmark, STOP method expansion — remaining weaknesses become limitations or future
  work, not another model-development cycle.

### R7-C3: Research rules for all remaining stages
- No random cycle-wise split may be used as the main performance claim.
- All scaling, PCA, feature selection, alignment, and calibration parameters must be fitted without
  using the held-out test battery or cell.
- All method comparisons must use matched cells, seeds, and row sets whenever a quantitative
  improvement is claimed.
- Report mean and median results together when outliers or unstable folds are present.
- Separate diagnostic analyses from final performance results.
- Preserve negative results when they answer a research question; do not hide them or force a more
  complex model to obtain a positive result.
- Do not return to autoencoder optimization unless a new, specific hypothesis is supported by evidence.

### R7-C4: Immediate instruction
- Start ONLY with Stage 1 (Round 6B calibration closure). Submit the matched calibration-only,
  fine-tuning-only, and combined comparison before beginning the target-data-efficiency study.
  Send updated results to the advisor for review before starting Round 7.

**Round 6B execution record:** `advisor_rounds/round_06b_record.md` (calibration closure
executed 2026-11-13; report `Autoencoder/round3_phase1/round6b_closure.md`, 57 asserted numbers;
awaiting submission and advisor review before Stage 2).

### R7-C5: Round 6B verdict + Stage 2 (Round 7) directive (Source: `Comment Prof/Round 7 Advisor Comment.txt`, received 2026-11-17)

- **Verdict on Round 6B:** comparison sufficiently clear; advisor agrees **warm fine-tuning alone
  is the primary adaptation method going forward** (calibration-only less stable — many degenerate
  calibration lines; calibration after warm fine-tuning gives no consistent additional benefit).
  **Round 6B and Round 6 are COMPLETE.** Go-ahead for Stage 2 granted.
- **New standing reporting rule (from the 6B review):** the 80 matched runs are repeated
  combinations of pools, seeds, and target cells, NOT 80 independent batteries. Keep the Wilcoxon
  result, but also emphasize **effect size and consistency across target cells/seeds**; never
  interpret the p-value as evidence from 80 independent samples.
- **Round 7 (Stage 2) — target-data-efficient transfer learning**, FT-only as the FIXED adaptation
  strategy; only the amount of labeled target data changes. Required arms (minimum):
  1. **0 target cells** — zero-shot reference (L0);
  2. **1 target cell** — warm fine-tuning;
  3. **2 target cells** — warm fine-tuning;
  4. **3 target cells** — warm fine-tuning;
  5. **full target-domain training** — reference upper bound.
- **Held-out target test cells completely unseen** during adaptation AND model selection.
- **Main objective:** how much target-domain data is required to recover most of the performance
  achievable by full target-domain training.
- **Report:** MAE, RMSE, R2, and recovery relative to BOTH the zero-shot and the full-training
  references.
- **Key deliverable:** learning curve — number of target batteries used for adaptation → SOH
  estimation error / performance recovery.
- **Fixed factors:** model, feature set, and validation protocol held fixed so the only changing
  factor is the amount of target-domain data (C5T feature set, cfg [8,4]/l2=0.0001, 30-epoch warm
  FT with frozen NASA normalisation, run-level statistics per R7-C3/C5).

### R7-C6: Round 7 review + Round 7B checks (Source: `Comment Prof/Round 7B Advisor Comment.txt`, received 2026-12-07)

- **Verdict on Round 7:** results show substantial improvement, particularly at 2 and 3 labeled
  target batteries; the learning curve is useful evidence of target-data efficiency. **Round 7
  is NOT closed yet** — two additional checks are required first.
- **R7-C6.1 Scratch baseline:** compare warm fine-tuning against training from scratch using the
  SAME 1, 2, and 3 labeled target cells, identical test cells, and a comparable training and
  model-selection budget. Purpose: determine whether NASA pretraining gives an actual advantage
  over training directly on the same limited amount of CALCE data (the contribution of transfer
  learning).
- **R7-C6.2 Degradation-trend verification:** mean R2 values remain negative. Provide actual vs
  predicted SOH curves for EACH held-out CALCE cell, plus per-cell MAE, RMSE, R2. Verify the
  adapted model captures the degradation trend rather than predicting values close to the average
  SOH. Pay particular attention to CS2_8 and CS2_21. Note: 2-3 labeled batteries do NOT mean a
  small number of labeled cycles; for now the conclusion must focus on target-BATTERY data
  efficiency only.
- **R7-C6.3 Round 8 (after the two checks):** frequency-domain SOH branch with exactly three
  simple EIS representations — raw EIS features, PCA-reduced EIS features, physically meaningful
  impedance features. Objective: does frequency-domain information provide reliable SOH-related
  information under unseen-battery evaluation? All preprocessing, scaling, PCA fitting, and
  feature selection inside the appropriate training folds only; model selection and final refitting
  use consistent preprocessing. Do NOT return to autoencoder optimisation or add complex neural
  architectures; time-frequency fusion waits for Round 9.
- Advisor's overall verdict: "the research is progressing in the right direction."

### R8-C1: Round 7B acceptance + Round 8 launch (Source: `Comment Prof/Round 8 Advisor Comment.txt`, received 2026-12-11, 29 lines, unmodified)

- **Round 7B ACCEPTED.** Advisor's verdict: the results "provide useful evidence that warm
  fine-tuning can outperform training from scratch when two or three labeled target batteries
  are available, with a clearer advantage in the three-cell case"; the degradation-trend
  analysis "shows that the model captures meaningful SOH variations rather than simply
  producing flat predictions."
- **Three reporting cautions (binding):**
  1. The improvement with two labeled batteries is relatively small — do NOT overstate the
     transfer-learning advantage.
  2. Disclose clearly the differences in model-selection and training budgets between warm
     fine-tuning and from-scratch (R7-C6.1 disclosure duty carries into the thesis).
  3. CORRECT the FULL-reference R² statement for CS2_21: it is POSITIVE (0.26), not negative.
- **Round 8: Frequency-Domain SOH Estimation** — exactly three representations:
  1. Raw EIS features.
  2. PCA-reduced EIS features.
  3. Physically meaningful impedance features.
- **Pre-model check (new, before any model development):** verify the consistency of the EIS
  measurements, measurement conditions, and corresponding SOH labels.
- **Main objective:** determine whether frequency-domain features provide reliable SOH
  information under unseen-battery evaluation.
- **Protocol:** nested LOBO maintained; ALL preprocessing, scaling, PCA fitting, and feature
  selection exclusively within the appropriate training folds; model selection and final
  training use consistent preprocessing.
- **Bans reiterated:** no return to autoencoder optimisation; no complex model architectures;
  time-frequency fusion deferred to Round 9.
- Advisor's closing: "Good progress. Please proceed with Round 8."

*Last updated: 2026-12-11 — R8-C1 appended (Round 7B accepted with 3 reporting cautions incl.
CS2_21 FULL-R2 correction; Round 8 frequency-domain launched; EIS consistency check precedes
model development; AE/complex-architecture ban + nested LOBO + fold-internal preprocessing
reiterated).*

**Source verification (2026-11-13):** both originals read and checked against this section —
`Comment Prof/Round 6B Advisor Comment.txt` (two letters: calibration closure + roadmap
instruction) and `Comment Prof/Round 6B _Dom_Research_Roadmap_After_Round6.pdf` (Stages 1-5,
decision points, research rules). Transcription R7-C0...C4 verified complete. Extra roadmap
detail folded in: Stage 1 must retain L0 zero-shot and the unlabeled affine alignment as
references; each method in the Stage 1 table states whether target labels are used and
whether NN weights are updated; the matched table carries MAE, RMSE, R2, labeled-cell count,
and weights-updated flag. Decision-point wording (Stages 2-5) matches the PDF.

## R8 plan cross-check (appended 2026-12-13 — working note, not advisor text)

Round 8 PAEV plan drafted at `Autoencoder/round8_stage3/round8_stage3_pae_plan.md`
(DRAFT, awaiting Dom's approval) — moved from `advisor_rounds/` on Dom's instruction
because the roadmap defines Round 8 = Stage 3. Both source originals re-read this session
(Round 8 comment + roadmap PDF). Steps 0-6 each cross-checked against R8-C1 and Stage 3:
Steps 1-3 = the three representations; Step 4 = matched comparison vs the current
time-domain estimator (roadmap Stage 3 requirement); Step 5 = per-battery help/fail
evidence with mean+median reporting (research rules); Step 6 = justified choice of ONE
frequency representation for Round 9 fusion, or documented negative result (Stage 3
decision point allows it). Data feasibility grounded by direct probes: NASA .mat has no
per-point frequency field; NCA/NCM EIS companion has only one representative cell per
condition (LOBO impossible) → Round 8 scope = NASA 4 cells.
Update (2026-12-13, same day): all three planning uncertainties closed by direct probes
on ALL FOUR .mat files — no freq field anywhere; spectrum counts 278/278/278/53 = 887
(match the verified CSV); ambient temperature 24 °C constant in every impedance cycle;
B0018 measured in a separate 2008-07→08 campaign (batch-difference confound recorded for
Step 5); nominal grid verified = logspace 0.1 Hz→5 kHz, 39 points, declared as assumption
in `build_verified_dataset.py`. New plan sub-step 0.1b: verified CSV covers
Rectified_Impedance only — raw-array choice (48-pt Battery_impedance vs 39-pt Rectified)
must be settled and disclosed before Step 1.
Update 2 (2026-12-13): NASA's own data description checked — per-point frequency was
never part of the published impedance structure (only the declared sweep range 0.1 Hz–
5 kHz), so the missing-frequency issue is a dataset limitation, not an extraction error;
asking the authors is low-yield, handled by disclosure + optional non-blocking advisor
question. Same source settles 0.1b: `Battery_impedance` = "computed from raw data",
`Rectified_impedance` = "calibrated and smoothed" → the advisor's "Raw EIS features"
must use Battery_impedance (48 pts, rebuilt + verified); Rectified becomes the labelled
calibrated comparison — never called raw (Forbidden #7).

## R9-C1: Round 8 acceptance + controlled Round 9 launch (Source: `Comment Prof and Report/Comment Prof/Round 9 Advisor Comment .txt`, received 2026-12-13, unmodified)

- **Round 8 ACCEPTED.** Advisor agrees the time-domain model should remain the primary
  estimator at this stage, but does NOT want Round 9 skipped entirely.
- **Key distinction the advisor makes:** the Round 8 blend test only rules out
  prediction-level (late) fusion; it does not establish that feature-level (early) fusion
  cannot add SOH information. Round 9 = limited, controlled feature-level fusion.
- **Task 1 — Confirm the time-domain baseline:** compare Clean-7 vs Clean-8 on the same
  matched dataset under the current protocol (Clean-7 was previously the stronger
  proxy-audited set; determine the correct fusion baseline).
- **Task 2 — EIS label-mapping sensitivity:** compare LabelDist ≤ 2 vs LabelDist ≤ 3
  (does the distance between EIS measurement and SOH reference affect frequency-domain
  performance?).
- **Task 3 — EIS domain shift:** briefly investigate whether B0018 impedance feature
  distributions differ substantially from the other three batteries, particularly within
  comparable SOH ranges. The separate campaign is a possible explanation but must NOT yet
  be treated as an established cause.
- **Task 4 — Feature-level (early) fusion comparison, controlled:** five arms —
  (a) TD only; (b) frequency only; (c) TD + Re/Rct; (d) TD + physical impedance features;
  (e) TD + PCA-reduced EIS. Identical matched rows, nested LOBO folds, preprocessing, and
  comparable model-selection budgets. Prioritize physical impedance features that do not
  depend on assumed frequency values (given the frequency-grid uncertainty).
- **Task 5 — Incremental contribution of EIS:** objective is NOT to force fusion to win;
  determine whether frequency features add complementary information for difficult
  batteries or life-stage regions where the TD model is weak. If no consistent improvement:
  accept as documented negative result and retain the TD model as final estimator.
- **Bans reiterated:** no complex neural-network architectures; no return to autoencoder
  optimization.
- **Closing line (verbatim from the original `.txt`, appended 2026-12-26 during the
  line-by-line transcription check — original file untouched):** "Round 8 is accepted.
  Please proceed with the controlled fusion experiments in Round 9 before making the
  final decision on frequency-domain feature integration." → the final integrate-or-not
  decision waits until after Round 9; it is exercised at T5.

*Last updated: 2026-12-13 — R9-C1 appended (Round 8 accepted; controlled Round 9 launched
with 5 tasks; late-vs-early fusion distinction; bans reiterated).*
