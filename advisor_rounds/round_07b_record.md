# Advisor Round 7B — Two Closure Checks for Round 7

- **Received:** 2026-12-07 (`Comment Prof and Report/Comment Prof/Round 7B Advisor Comment.txt`,
  38 lines, advisor review of the Round 7 learning-curve report)
- **Status:** both checks EXECUTED and verified (2026-12-11); report drafted at
  `Comment Prof and Report/Report/round_07b_report_to_advisor.md` (links verified against commit
  aec264b) — awaiting advisor review before Round 8
- **Verdict on Round 7:** substantial improvement at 2-3 labeled batteries; learning curve is
  useful evidence. Round 7 NOT closed until the two checks below are submitted and reviewed.
- **Round 8 gate:** frequency-domain branch starts only after the two checks pass.
- **Transcription:** `advisor_directives.md` §R7-C6 (verbatim-faithful; source file untouched).

## Required Items and Status

| Item | Source | Status | Evidence |
|---|---|---|---|
| 1. Scratch baseline: warm FT vs from-scratch on the SAME 1/2/3 labeled cells, identical test cells, comparable training + model-selection budget | Letter item 1 | Pending | answers: does NASA pretraining add value over direct CALCE training? |
| 2. Degradation-trend verification: actual vs predicted SOH curves per held-out cell + per-cell MAE/RMSE/R2; focus CS2_8, CS2_21 | Letter item 2 | Pending | addresses the negative mean R2; zero-shot L0 dump + FT dumps already hold per-cycle predictions — mostly analysis, little/no new fitting |
| 2b. Scope note: conclusions phrased as target-BATTERY efficiency (2-3 batteries are not "few cycles") | Letter item 2 | Pending | applies to the report wording |
| 3. Round 8 frequency-domain (3 EIS representations, fold-internal preprocessing, no AE return, fusion deferred to Round 9) | Letter item 3 | Not started | gated behind items 1-2 |

## Notes for the checks

- Scratch baseline cost: from-scratch fits on 1/2/3 cells — the FULL arm (7 cells) took
  699-1,459 s/run; 1-3-cell scratch fits are smaller but need the same select_ep discipline;
  cost must be measured in smoke before the full run (PAEV).
- Degradation curves: existing per-cycle dumps (`phase7_preds_dump_full.csv`) hold y/yhat for
  every arm — the curves and per-cell tables can be produced without new fitting, except any
  arm the plan chooses to add.

## Open items

- Dom: approve the Round 7B PAEV plan (to be drafted next session).
- Pruning: Dom will prune after this update (session 7B).
