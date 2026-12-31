# T5 — Incremental contribution of EIS + verdict (Round 9 Task 5)

Method: slices of the saved T4 predictions (`t4_early_fusion_preds.npz`, per-seed) — NO
retraining. Alignment verified before quoting: rebuilt row frame reproduces y exactly and
TD8 pooled R² = 0.8841 (== published T4/T1). Metrics: **MAE first (A8)**; R² shown only
where n ≥ 25 and y-range ≥ 3 (11/13 slices stable; the two flagged: SOH 95–100 n=12,
early-life n=9). Full table: `t5_slices_results.csv`. Script `t5_slices_verdict.py`.

## MAE by slice — TD8 vs TD8+PHYS17 (the fusion candidate; full 6-arm table in CSV)

| Slice (n) | TD8 | TD8+PHYS17 | gain | TD8 seed spread | A3 verdict |
|---|---|---|---|---|---|
| B0005 (276) | 2.378 | 2.366 | +0.012 | 0.023 | win within noise |
| B0006 (276) | 3.227 | 3.304 | **−0.077** | 0.003 | **LOSS beyond spread** |
| B0007 (276) | 1.761 | 1.384 | **+0.377** | 0.016 | **WIN beyond spread** |
| B0018 (52) | 3.633 | 3.265 | **+0.368** | 0.016 | **WIN beyond spread** |
| Campaign B0005/06/07 (828) | 2.455 | 2.331 | **+0.104** | 0.013 | **WIN beyond spread** |
| SOH 80–85 (102) | 1.259 | 1.288 | −0.029 | 0.013 | LOSS (small) |
| SOH 85–90 (109) | 1.720 | 1.798 | −0.078 | 0.003 | **LOSS beyond spread** |
| SOH 90–95 (115) | 2.232 | 2.069 | **+0.163** | 0.029 | **WIN beyond spread** |
| SOH 95–100 (12) | 4.031 | 4.238 | −0.207 | 0.027 | LOSS (n=12 — weak evidence) |
| Early life ≤30 (9) | 7.862 | 6.906 | **+0.956** | 0.092 | WIN (n=9 — weak evidence) |
| Weak zone 41–83 (72) | 2.455 | 2.447 | +0.008 | 0.013 | win within noise |
| All other (799) | 2.471 | 2.351 | +0.120 | 0.012 | **WIN beyond spread** |

## Residual correlation (TD8 residual vs arm residual)

PHYS17 r=+0.545 (partially complementary) · TD8PHYS17 r=+0.970 · TD8ReRct r=+0.986 ·
TD8PCA96 r=+0.480 · REF_PCA96 r=+0.147. Note: REF_PCA96 has the MOST complementary
errors yet the worst fusion result — low residual correlation alone does not predict a
fusion gain; the arm must also carry usable signal.

## Verdict (advisor's Task 5 wording applied)

**NOT a consistent improvement → fusion is NOT adopted; TD-only remains the final
estimator** (the pre-authorized negative-result outcome). The gain is real but localized:
TD8+PHYS17 wins beyond seed spread on B0007 (+0.38), B0018 (+0.37), the 90–95 SOH band
(+0.16), and the bulk "other" region (+0.12), while it **loses beyond spread on B0006
(−0.08) and the 85–90 SOH band (−0.08)**, and weakens toward the healthy end (95–100,
−0.21, n=12). Two of the wins (B0018, early-life) sit exactly where T3 measured the
impedance domain shift / where TD features are weakest — consistent with the T3-lens
caution (A4): the B0018 gain is plausibly frequency information compensating a shifted
campaign, not a generic fusion effect, and stays a hypothesis.

Recommended carry-forward: keep TD-only as the deployed estimator; record
"TD8+PHYS17 helps in early life / domain-shifted batteries, hurts on one full battery
(B0006) and at high SOH" as the documented R9 outcome for the advisor to weigh.
