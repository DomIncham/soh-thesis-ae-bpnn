# Round 9 Task 3 — B0018 Impedance-Feature Domain Shift (Descriptive Probe)

Executed 2026-12-14 (`t3_b0018_domain_shift.py` → `t3_b0018_domain_shift.csv`).
17 physical impedance descriptors (`step3_phys_features_887.csv`) merged with SOH from
`eis_soh_886.csv` (Battery+Cycle keys; 887 → 886, 1 unlabeled spectrum excluded from
binning, fallback 0.11%, disclosed). Descriptive only — no model, no exclusion.

Test: per feature × SOH bin, B0018 vs pooled B0005/06/07 — two-sample KS + Cliff's delta.
"Large shift" flag = KS p<0.01 AND |delta| ≥ 0.474 (standard large-effect threshold).

## B0018 spectra per SOH bin (n's matter)

| SOH bin | B0018 | Others |
|---|---|---|
| 80–90 | 17 | 194 |
| 90–100 | 9 | 124 |
| >100 (early life) | 0 | — |

B0018 has NO spectra above SOH 100 — its measured SOH range is 80–100 only; the
comparable-range restriction is exactly what the advisor asked for.

## Result: 23/34 feature-bin tests flagged LARGE shift

Within comparable SOH ranges, B0018 impedance distributions are strongly shifted:

- **Rct**: delta +0.874 (80–90), +0.998 (90–100) — near-complete separation; SMD +2.7 to
  +3.5 (B0018 charge-transfer resistance far above the others at the same SOH).
- **Rtot**: delta +0.74 / +0.99, SMD +2.3 / +2.8 (same direction).
- **Re**: delta +0.58 / +0.67, SMD ~+1.9 (ohmic resistance also elevated).
- High-frequency magnitude **Zhi_abs**: delta −0.95 (80–90) — B0018 much lower.
- Angle, Zreal extremes, Ratio_hi_lo all shift in consistent directions.

## Interpretation (framing per R9-C1)

- B0018's impedance features differ **substantially from the other three batteries even
  within comparable SOH ranges** — the Round 8 frequency-arm failure on B0018 is
  consistent with a distribution shift, not merely label noise.
- **The separate campaign (2008-07→08, measured in Round 8 Step 0) remains a possible
  explanation, NOT an established cause.** The measurement cannot distinguish campaign
  conditions (temperature is 24 °C in all cycles; other campaign factors — instrument
  state, cell handling, aging history) from cell-to-cell or chemistry differences.
- Direct implication for Task 4/T5: any early-fusion gain on B0018 must overcome a
  feature-distribution shift that LOBO training on B0005/06/07 never sees — a structural
  reason (not an excuse) for expecting fusion not to help the unseen campaign battery.
- Caveat: B0018 n is small (17/9 per bin); effect sizes are large but exact p-values
  with small n should be read as "clearly separated", not precisely estimated.

Verdict: **domain shift confirmed as a measured descriptive fact; cause attribution
(campaign vs cell) deliberately left open** (Round 9 R9-C1 Task 3 answer).
