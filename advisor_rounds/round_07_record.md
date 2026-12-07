# Advisor Round 7 — Stage 2: Target-Data-Efficient Transfer Learning

- **Received:** 2026-11-17 (`Comment Prof and Report/Comment Prof/Round 7 Advisor Comment.txt`,
  30 lines, Stage 2 go-ahead) — EXECUTED and REPORTED (2026-12-04): P7-1…P7-5 complete, report
  `Autoencoder/round7_stage2/round7_learning_curve.md` (report verifier ALL PASS), submitted
- **Review received 2026-12-07:** Round 7 NOT closed — two closure checks required (see
  `round_07b_record.md` and `advisor_directives.md` §R7-C6); PAEV plan pending
- **Round 6/6B verdict:** COMPLETE — advisor agrees warm fine-tuning alone is the primary
  adaptation method going forward (calibration-only unstable/degenerate; no consistent benefit on
  top of FT). Stage 2 go-ahead granted.
- **Companion source:** `Dom_Research_Roadmap_After_Round6.pdf` §STAGE 2 (received 2026-11-13) —
  detailed Stage-2 requirements; transcribed in `advisor_directives.md` §R7-C2.

## Advisor's Direction (combined: letter + roadmap PDF §Stage 2)

- Research objective: quantify how much target-domain information is required for useful SOH
  estimation on unseen cells.
- Levels: 0 / 1 / 2 / 3 labeled target cells + full target-domain training reference.
- Letter (2026-11-17): FT-only is the FIXED adaptation strategy; model, feature set, and validation
  protocol held fixed — the only changing factor is the amount of target data.
- PDF: per level, compare zero-shot / output calibration / warm fine-tuning / from-scratch "where
  applicable" → resolved as: 4-arm table per level, FT as the decision arm, Cal-only as a labeled
  reference (0 NN fits; degenerate rate disclosed), FULL as the upper bound.
- Held-out test cells completely excluded from adaptation AND model selection/alignment/calibration.
- Target-cell selection repeated across multiple splits.
- Track accuracy AND data cost: target cells, labeled cycles, training time, inference cost.
- Report MAE, RMSE, R², recovery vs zero-shot AND vs full-training; learning curve
  (#target batteries → error/recovery); minimum level reaching ≈80–90% of full-retraining
  performance; decision point = best balance of data demand, stability, accuracy.
- New reporting rule (from this review): runs are repeated combinations, not independent
  batteries — report effect size + per-cell/per-seed consistency; Wilcoxon kept but labeled as
  repeated-combination evidence.

## Required Items and Status

| Item | Source | Status | Evidence |
|---|---|---|---|
| Transcribe letter into directives | Protocol | Done | `advisor_directives.md` §R7-C5 |
| PAEV plan (levels, splits, cost, risks, stop conditions) | R7-C2/C5 | Drafted | `round7_stage2_work_plan.md` (revised: +Cal-only arm, +cost columns, +expected-evidence checklist) |
| Plan compliance check vs letter + PDF | Session rule | Done (2nd pass) | keyword checklist run 2026-11-17 — all 16 requirement keywords present in the plan |
| FULL-reference interpretation note | Session rule | Open | plan reads "full target-domain training" = 7 non-test cells (test cell held out); Dom may confirm with advisor before the full run |
| Script + smoke (P7-1) | Plan | Not started | blocked on PAEV approval |
| Cost checkpoint (P7-2) | Plan | Not started | after smoke; decides R and device |
| Full run (P7-3) | Plan | Not started | ≈720 FT + 80 FULL runs (R=3) |
| Analysis + report + verifier (P7-4) | Plan | Not started | `round7_learning_curve.md` + `phase7_report_verify.py` |
| Report to advisor | R7-C2 | Not started | after P7-4 |

## Open items

- Dom: approve the PAEV plan (R=3 vs R=2 decided at P7-2 with measured cost).
- Optional advisor confirmation of the FULL-reference interpretation.
