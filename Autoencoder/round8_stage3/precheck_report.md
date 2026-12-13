# Round 8 Step 0 — EIS Consistency Pre-Check Report (Capi, 2026-12-13)

Protocol scope: NASA BatteryAgingARC-FY08Q4, B0005/B0006/B0007/B0018, impedance cycles as
stored in the .mat files (887 spectra: 278/278/278/53). All numbers below are measured from
the real files this session; scripts: `precheck_step0.py`, `precheck_step0b.py`,
`precheck_step0c.py`; evidence CSVs beside this report.

## 0.1 Measurements

- Spectrum counts: raw `Battery_impedance` = 48 pts in 887/887 spectra; `Rectified_Impedance`
  = 39 pts in 887/887 spectra. Non-finite or zero-|Z| values: **0 (fallback rate 0.00%)** in
  both arrays.
- `Re` and `Rct` scalars: present in 887/887 spectra (no missing).
- Re(Z) monotonicity: computed per spectrum (NonMonotonicRe columns in
  `precheck_spectra_raw.csv` / `precheck_spectra_rect.csv`).
- **A6 raw-vs-rectified divergence (labelled comparison, NOT a fallback):** |Z| correlation
  over the first 39 points: median = 0.9373, but **52 spectra fall below 0.5**
  (5.86%) — they form a contiguous block at **raw .mat cycle positions 41–83** (odd
  positions; 1-based numbering per NASA CSV) of B0005, B0006 and B0007
  (B0018 has none); worst cases: B0006 cycle 69 (corr 0.005), where raw |Z| ≈ 0.16–0.37 Ω
  vs rectified |Z| ≈ 0.06–0.09 Ω. These are spectra where NASA's "calibrated and smoothed"
  step materially reshapes the spectrum. Disclosed per the fallback-rate duty; they are
  kept in both arms (no exclusion) — the divergence is a property to be reported, not
  silently dropped. Full list: `precheck_spectra_rect.csv` (A6_corr_abs_vs_raw column).

## 0.2 Measurement conditions

- `ambient_temperature` = 24 °C in every impedance cycle of all four batteries (verified).
- Timestamp monotonicity within each battery: **0 violations** (887/887 monotonic,
  `precheck_monotonic.csv`).
- Campaign dates (measured): B0005/06/07 = 2008-04-18 → 2008-05-27; **B0018 =
  2008-07-07 → 2008-08-20 (separate campaign)** — carried into Step 5 as a data-side
  confound for the known B0018 anomaly.

## 0.3 SOH labels (EIS-cycle → capacity mapping)

Capacity source: `NASA_Capacity_Data.csv` (636 discharge records; cycles 2..614
non-contiguous). Causal backward mapping (a capacity record must precede the impedance
cycle; no future information), tolerance in raw .mat cycle-index units.
**Correction (2026-12-13):** the first merge_asof tolerance table contained an unreliable
row; superseded by a direct distance computation (`check_tol.py`). Measured distance
distribution (EIS cycle − nearest preceding capacity cycle): **dist 1 = 452, dist 2 = 25,
dist 3 = 409, no predecessor = 1**. Therefore:

| Tolerance | Matched | Retention | note |
|---|---|---|---|
| ≤ 1 | 452 | 50.96% | matches the historical ~51% figure |
| ≤ 2 | 477 | 53.78% | |
| ≤ 3 | 886 | 99.89% | full retention; 409 labels use a 3-cycle-old capacity |
| > 3 | 886 | — | no further gain |

- 887th spectrum unmatched at any tolerance (fallback 0.11%, disclosed).
- **Decision recorded:** Round 8 primary label set = **tolerance ≤ 3 (886 rows, 99.89%,
  causal)**, with `LabelDist` stored per row in `eis_soh_886.csv`; sensitivity subset =
  dist ≤ 2 (477 fresh-label rows) if label staleness needs checking. The earlier
  "~51% at tolerance=1" figure came from the interpolation-grid cycle numbering — both
  numberings documented to prevent cross-round confusion.

## 0.4 Frequency grid

- Nominal assumed grid: `logspace(log10(0.1), log10(5000), 39)` = 0.1 Hz → 5 kHz, 39 points
  (`build_verified_dataset.py`, declared "nominal assumption, not measured").
- NASA's own README.txt: the impedance structure has **no frequency field**; only the sweep
  range is stated. ⇒ dataset limitation, not an extraction error; author request is
  low-yield (optional non-blocking advisor question via R3-C8).
- Handling: raw/PCA arms = grid-index features on the declared nominal grid; physical arm =
  Re, Rct + frequency-free descriptors.

## Gate verdict

Pre-check PASSES: no data excluded for measurement faults (fallback 0.00%); conditions
consistent (24 °C, monotonic); label mapping defined and quantified (tol≤3, 99.89%,
1-spectrum fallback disclosed). Two disclosed findings carry forward: (1) the 52
divergent-rectification spectra, (2) the B0018 campaign split. Steps 1–3 may proceed.
