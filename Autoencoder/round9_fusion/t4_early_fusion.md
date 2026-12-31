# T4 — Controlled early fusion, 5 arms + 1 reference (Round 9 Task 4) — FULL RUN

Run: 2026-12-30, full (~25 min). Row set: **880 matched rows** (R8 Step-4 matched set),
nested LOBO (4 batteries), fold-internal StandardScaler, same RF/GBR 6-candidate grid,
seeds 42/7/2026 — identical protocol to T1/R8 Step 4b. Script `t4_early_fusion.py`;
outputs `t4_early_fusion_results.csv`, `t4_early_fusion_preds.npz`.
Arms (Dom-confirmed scope): TD8 = T1 winner; PHYS17 = freq-only (arm b); TD8+Re,Rct (c);
TD8+PHYS17 (d); TD8+PCA96 (e, PCA n_comp fold-internal — budget asymmetry disclosed A6);
REF_PCA96 = PCA-only rerun as reference, not a 6th fusion arm.

## Pooled (880 rows, seed-mean; per-seed spread in brackets, A3)

| Arm | Pooled R² | [per-seed spread] | fold-MAE mean/median | fold-R² mean/median |
|---|---|---|---|---|
| TD8 | 0.8841 | [0.8839–0.8842] | 2.7497 / 2.8023 | 0.8035 / 0.8905 |
| TD8+PHYS17 | **0.8922** | [0.8920–0.8925] | 2.5797 / 2.8154 | 0.8264 / 0.8892 |
| TD8+Re,Rct | 0.8727 | [0.8718–0.8739] | 2.7573 / 2.8407 | 0.7912 / 0.8822 |
| TD8+PCA96 | 0.7821 | [0.7807–0.7828] | 4.0533 / 3.4741 | 0.6283 / 0.7173 |
| PHYS17 (freq-only) | 0.4533 | [0.4484–0.4565] | — | — |
| REF_PCA96 (reference) | 0.4702 | [0.4639–0.4742] | — | — |

## Per-fold R²

| Test | TD8 | TD8+PHYS17 | TD8+Re,Rct | TD8+PCA96 | PHYS17 | REF_PCA96 |
|---|---|---|---|---|---|---|
| B0005 | 0.8940 | 0.8953 | 0.8818 | 0.6957 | 0.4956 | 0.4385 |
| B0006 | 0.8870 | 0.8832 | 0.8826 | 0.8967 | 0.3240 | 0.6015 |
| B0007 | 0.9176 | **0.9510** | 0.8826 | 0.7389 | 0.6243 | 0.3800 |
| B0018 | 0.5155 | **0.5760** | 0.5148 | 0.1817 | −0.1097 | −0.8214 |

## Verdict (A3 rule applied)

**TD8+PHYS17 beats TD-only by +0.0081 pooled (0.8922 vs 0.8841) — far outside TD8's
seed spread (±0.0002), so under A3 this COUNTS as a fusion win.** It helps 3/4 batteries
(B0007 +0.033, B0018 +0.061, B0005 +0.001); it slightly hurts B0006 (−0.004). Adding only
the two scalars (Re, Rct) hurts (−0.011); TD+PCA96 hurts badly (−0.102). Free consistency
check: PHYS17-only pooled 0.4533 reproduces R8's published PHYS 0.453 exactly — same
protocol, same rows.

Interpretation caution (A4): B0018's +0.061 gain must be read through the T3 domain-shift
lens, not as a generic fusion effect. **T5 (slices + residual correlation) decides whether
the gain is consistent across difficult regions — that verdict goes to the advisor.**

## Protocol notes

- Grid deviation caught and fixed pre-run: RF candidate 1 must be min_samples_leaf=2 and
  candidate 3 n_estimators=500 (as step4b). TD8 smoke == T1 smoke (0.8004) after fix.
- T1 full-run numbers (TD8 pooled 0.8841, fold MAE 2.7497/2.8023) reproduce exactly here.
