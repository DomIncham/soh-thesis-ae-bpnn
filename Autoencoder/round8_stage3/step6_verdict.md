# Round 8 / Stage 3 — Verdict (Step 6, 2026-12-13)

Status: DONE — Round 8 complete pending Dom's review. Evidence-backed, no overclaim.

## Question (advisor, R8-C1 + roadmap Stage 3)

Does frequency-domain information provide reliable, non-redundant SOH information under
unseen-battery evaluation?

## Measured answer (matched 880-row set, nested LOBO, identical folds/seeds/regressors)

| Arm | Pooled R² | Pooled MAE | Median fold R² | B0018 R² |
|---|---|---|---|---|
| TD8 (time-domain, Clean-8) | **0.884** | **2.53** | **0.890** | **+0.515** |
| PCA48 (PCA-reduced EIS) | 0.470 | 5.48 | 0.409 | −0.821 |
| PHYS (physical impedance) | 0.453 | 5.53 | 0.410 | −0.110 |
| RAW48 (raw EIS) | 0.430 | 5.83 | 0.322 | −0.612 |

- TD8 wins **every battery and every cycle block** (Step 5 slices).
- The only frequency arm positive on the campaign-split battery B0018 is none — all three
  are negative; TD8 is the only arm positive there (+0.515).
- **Direct redundancy test:** blending PHYS into TD8 at any weight degrades performance
  (R² 0.884 → 0.876 at w=0.1 → 0.836 at w=0.3). The frequency branch adds no measurable
  value on top of the time-domain branch under this protocol.
- Fallback rates disclosed throughout: 0.00% (measurement faults), 0.11% (unmapped label),
  0.68% (NaN ic_peak_V in the matched set).

## Verdict

1. **Documented negative result for fusion:** under unseen-battery (nested LOBO)
   evaluation, frequency-domain representations do NOT provide reliable non-redundant SOH
   information beyond the current proxy-audited time-domain features. Roadmap Stage 3
   decision point explicitly accepts this outcome.
2. **If the frequency branch is ever revisited (Round 9 decision point), the justified
   choice would be PHYS** — statistically tied with PCA on median fold R² (0.4098 vs
   0.4093 — a near-tie, not a win), clearly ahead of raw (0.322), least-bad on B0018
   (−0.110), and residual errors partially uncorrelated with TD8 on B0006/B0007 —
   but the accuracy gap (≈0.43 R²) and the blend test show this does not translate into
   benefit today.
3. **Recommended next step (Round 9 gate):** do NOT proceed to time–frequency fusion on
   this evidence; retain the time-domain model. Any future fusion attempt must first show
   a mechanism (e.g., a battery/condition where frequency features win), not a mean gain.

## Disclosed limitations (carried from Steps 0–5)

- Per-point measured EIS frequencies were never published with the NASA dataset
  (README-verified) — nominal assumed grid used, disclosed everywhere.
- B0018 was measured in a separate 2008-07→08 campaign (measured campaign split); it is
  the failure driver of all frequency arms, not evidence against frequency per se.
- PHYS is genuinely weak on the early-life block (raw cycles 41–83: MAE 6.61 vs ~2.5 for
  the other arms).
- Historical BPNN time-domain numbers are context only (different model family); all
  comparisons here use the matched RF/GBR protocol.
