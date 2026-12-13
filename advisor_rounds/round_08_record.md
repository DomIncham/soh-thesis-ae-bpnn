# Advisor Round 8 — Frequency-Domain SOH Estimation

- **Received:** 2026-12-11 (`Comment Prof and Report/Comment Prof/Round 8 Advisor Comment.txt`,
  29 lines, unmodified — original untouched)
- **Status:** PLANNING — PAEV plan not yet drafted; no Round 8 work executed
- **Transcription:** `advisor_directives.md` §R8-C1 (verbatim-faithful; source file untouched)

## Round 7B verdict (accepted)

- Warm FT outperforms from-scratch with 2–3 labeled target batteries; clearer advantage at 3 cells.
- Degradation-trend analysis shows meaningful SOH variations, not flat predictions.

## Three binding reporting cautions (R8-C1)

| # | Caution | Applies to |
|---|---|---|
| 1 | 2-battery improvement is small — do NOT overstate transfer learning | thesis wording + all future reports |
| 2 | Disclose model-selection/training budget differences (FT vs scratch) | thesis Methodology |
| 3 | CORRECT CS2_21 FULL-reference R²: POSITIVE 0.26, not negative | any text quoting R7-C6.2 |

## Required Items and Status

| Item | Source | Status | Notes |
|---|---|---|---|
| 0. EIS consistency pre-check: measurements, measurement conditions, SOH labels | Letter ¶6 | Pending | BEFORE any model development |
| 1. Raw EIS features | Letter ¶7.1 | Not started | nested LOBO |
| 2. PCA-reduced EIS features | Letter ¶7.2 | Not started | PCA fit inside training folds only |
| 3. Physically meaningful impedance features | Letter ¶7.3 | Not started | |
| Objective: do frequency-domain features give reliable SOH info under unseen-battery evaluation? | Letter ¶8 | — | main research question |
| Bans: no AE optimisation, no complex architectures, fusion deferred to Round 9 | Letter ¶10 | Standing | |

## Notes

- Protocol: nested LOBO; ALL preprocessing/scaling/PCA/feature selection inside training folds
  only; model selection and final training use consistent preprocessing.
- Report wording must carry the three cautions above (esp. no overclaiming at 2 labeled cells).
- CS2_21 FULL-R² correction: quote 0.256 (positive) wherever R7-C6.2 per-cell metrics are cited.

## Open items

- Dom: approve the Round 8 PAEV plan (EIS consistency check first, then the three representations).
- Pruning (R7-C6): SCRATCH-1 arm cut, clean-preference selection in place (commit 88442da).
