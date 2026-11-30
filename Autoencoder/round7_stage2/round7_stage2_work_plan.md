# Round 7 Work Plan — Stage 2: Target-Data-Efficient Transfer Learning (written 2026-11-17)

> Source: `Comment Prof/Round 7 Advisor Comment.txt` (received 2026-11-17, advisor review of
> Round 6B). Transcribed and verified in `advisor_directives.md` §R7-C5.
> Gate (R7-C4): PASSED — advisor reviewed Round 6B, Round 6 is COMPLETE, Stage 2 go-ahead granted.
> **PAEV: this plan requires Dom's approval before any experiment execution.**

---

## What the advisor said, and why this plan matches it

| # | Advisor directive (R7-C5) | How the plan answers it |
|---|---|---|
| 1 | FT-only is the FIXED adaptation strategy; only the amount of labeled target data changes | Every level uses the identical `warm_fit` (30 epochs, lr=1e-4, frozen NASA normalisation, cfg `[8,4]/l2=0.0001`) already verified in 6B; the ONLY change between levels is how many target cells enter the FT set. Calibration is dropped entirely (6B verdict). |
| 2 | Arms: 0 / 1 / 2 / 3 target cells + full target-domain training | 5 levels: L0 (zero-shot, existing dump, no compute), FT-1, FT-2, FT-3, FULL (supervised from-scratch reference). |
| 3 | Held-out test cells completely unseen in adaptation AND model selection | Per run, test cell t is fixed first; the k FT cells are sampled only from the 7 non-test cells; t's rows touch nothing (asserted). FULL trains on the same 7 non-test cells, never on t. |
| 4 | Report MAE, RMSE, R² + recovery vs zero-shot AND vs full-training references | Per-run metrics on the exact rows of cell t; recovery computed per run against L0 and FULL on identical (pool, seed, cycle) keys — matched row sets by construction (R7-C3). |
| 5 | Key deliverable: learning curve — #target batteries → error / recovery | x = {0, 1, 2, 3, 7}, y = median MAE (+ recovery %). Table + one figure; per-cell spaghetti retained so no cell hides behind the median. |
| 6 | NEW reporting rule: 80 runs are repeated combinations, not independent batteries; effect size + per-cell/per-seed consistency; Wilcoxon kept but not sold as independent-sample evidence | All statistics run-level; every comparison reports median paired ΔMAE (effect size) + direction counts across cells and seeds; Wilcoxon labeled "repeated-combination evidence" wherever it appears. |
| 7 | Keep model, feature set, validation protocol fixed | C5T features, same `phase5_cs2_clean5t.py` selection machinery (backbone epoch selected by rotated single-val-battery over the SOURCE pool, then refit on the whole pool — untouched by target levels), same seeds [42,123,2024,7,99], same pools (room/all13), same diverged-run guards. |

## Design

**Units.** A *run* = (pool ∈ {room, all13}) × (seed, 5 values) × (test cell t, 8 CALCE cells) ×
(subset path). For each (pool, seed, t): the 7 non-test cells are randomly ordered into R *paths*;
path r defines growing FT sets of sizes 1, 2, 3 (nested prefixes). FULL = all 7 non-test cells.

| Level | Arm | Fits per (pool, seed, t) | Compute |
|---|---|---|---|
| 0 | L0 zero-shot | 0 | none — metrics recomputed from `phase6_preds_transfer_full.csv` rows of t |
| 1 | FT-1 | R × 1 warm fits (30 ep) | light |
| 2 | FT-2 | R × 1 warm fits (30 ep, ~2× rows) | light |
| 3 | FT-3 | R × 1 warm fits (30 ep, ~3× rows) | light |
| 0–3 | Cal-only (reference, per level) | 0 NN fits — fit y=a·ŷ+b on the k labeled cells (from the L0 dump), apply to t | near-free (least squares only) |
| full | FULL reference | 1 from-scratch supervised fit (select_ep inner loop over the 7 training cells, then refit on all 7) | heaviest — measured in smoke |

**Why Cal-only stays in the table:** the roadmap PDF (Stage 2, "Required work" bullet 2) asks each
level to compare zero-shot / output calibration / warm fine-tuning / from-scratch "where
applicable"; the 2026-11-17 letter makes FT-only the fixed PRIMARY strategy. Both are satisfied by
the 4-arm table with FT as the decision arm and Cal-only as a labeled reference (degenerate-rate
disclosed per level, R6-C4). 6B evidence (cal degenerate 50/80 at k=1; no benefit on top of FT)
predicts it will lose — that is a result, not a problem (R7-C3).

**Budget (R = 3 paths):** FT runs = 8 t × 10 (pool,seed) × 3 levels × 3 paths = **720**;
FULL runs = **80**. Cost estimate = smoke-measured seconds-per-fit × fits (memory rule: never
arm-level guesses). If the extrapolated total exceeds ~16 h CPU, default fallback: R = 2 (≈ 480 FT
runs) — decided at the P7-2 checkpoint, not silently.

**Interpretation on record:** "full target-domain training" = supervised training on the 7
non-test CALCE cells with the same selection discipline; test cell t stays held out. If the advisor
intended something else (e.g. all 8 cells), that would violate the held-out rule and needs an
explicit advisor note before we run it.

## Steps

### P7-1 — Script `phase7_learning_curve.py` (Capi) — ALL Round 7 code/outputs live in `Autoencoder/round7_stage2/`
1. Load C5T CS2 features (same include_cell/cap_ok filter as 6B) and the NASA source per
   (pool, seed) — reuse `phase5_cs2_clean5t.py` scaffolding (backbone refit + rotated selection),
   then the L0 per-cycle dump for level-0 metrics.
2. Arms: warm FT on the path prefix (k = 1, 2, 3) — identical `warm_fit`; Cal-only per level
   (least squares a, b on the k labeled cells' L0 predictions, same degeneracy criterion/fallback
   as 6B, 0 NN fits); FULL from-scratch with inner `select_ep` over the 7 training cells then refit.
   Outputs: per-run summary CSV (pool, seed, t, level, path, subset cells, arm, MAE, RMSE, R²,
   **data-cost columns: n_labeled_cells, n_labeled_cycles, fit_seconds (measured), inference_seconds**,
   sel_*, guards) + per-row dump CSV, append-mode with resume checkpoints (6B pattern;
   smoke/full file separation — the 6B bug stays closed).
3. Asserts: (i) t's rows never in any FT/FULL fit input; (ii) L0 metrics recomputed from the dump
   match the 6B report; (iii) row sets identical across levels per (pool, seed, t); (iv) diverged
   runs recorded as guard rows, never dropped silently; (v) degenerate/backbone notes carried
   (tolerance 0.0219 %SOH disclosed).
4. Smoke: 1 pool × 2 seeds × 1 test cell × R = 1 × all levels. Measures per-run time for FT and
   FULL, verifies every assert. Commit script + smoke CSVs, explicit paths.

### P7-2 — Checkpoint with Dom (approval gate inside the batch)
Smoke results + measured per-fit time → final cost estimate → confirm R (3 or 2) and device
(CPU vs GPU for the 80 FULL fits). No full run before this confirmation.

### P7-3 — Full run (background, checkpoint/resume)
720 (or 480) FT runs + 80 FULL runs. Verify: all run count present, row-set parity vs L0 dump per
(pool, seed, t), guard/fallback counts reported (R6-C4 standing disclosure).

### P7-4 — Analysis `phase7_analysis.py` + report `round7_learning_curve.md`
- Matched table: level × arm × {MAE, RMSE, R²} mean+median (unstable folds expected at k=1 — report
  both), recovery % vs L0 and vs FULL (both labeled, per R7-C1 definitions carried over), fallback
  rate, data-cost columns (labeled cells, labeled cycles, fit time, inference time).
- **Expected-evidence checklist (PDF Stage 2):** (a) learning curve — labeled target cells vs
  MAE/RMSE; (b) transfer learning vs full target-domain retraining comparison; (c) the minimum
  target-data level reaching ≈80–90% of FULL performance (stated explicitly, even if no level
  reaches it — reported honestly).
- Learning curve figure (x = 0/1/2/3/7 target cells; y = median MAE + recovery), per-cell spaghetti
  overlay; consistency panel (direction counts per cell × seed).
- Effect size first, Wilcoxon second and labeled as repeated-combination evidence (R7-C5).
- **Decision point (PDF):** choose the transfer strategy with the best balance of target-data
  demand, stability, and accuracy — stated in the report's closing section.
- Assert-loop verifier `phase7_report_verify.py` (every number vs source CSVs) + grep checklist
  (prove/confirm/successfully, em dash, bold-** etc., per the 6B standard).

### P7-5 — Close-out
Update `advisor_rounds/round_07_record.md` (status → EXECUTED + evidence pointers); update
`active_experiment.md` §1–2; commit + push explicit paths.

### P7-6 — Dom's deliverable steps (PDF + Antigravity + advisor submission)
1. Capi finishes `round7_learning_curve.md` (verify script green + grep checklist clean) and
   confirms GitHub links HTTP 200 + raw hash match (6B procedure).
2. **Dom:** open the `.md` in Antigravity → convert to PDF (learning-curve figure must survive
   conversion — check the figure renders, not a broken image).
3. **Dom:** pre-send check — page count sane, table not split mid-column, no `##`/markdown
   artifacts, filename per convention (`round7_learning_curve`), then send to the advisor
   (YF.Luo@mail.ntust.edu.tw).
4. **Dom:** after the advisor's reply arrives → drop the reply file in
   `Comment Prof and Report/Comment Prof/` (do NOT rename/modify the original), tell Capi →
   next session transcribes it and (if PASS) Round 7 closes and Stage 3 (Round 8) planning starts.
5. Capi: update `round_07_record.md` + card with the submission date and reply status.

## Risks

| Risk | Handling |
|---|---|
| FT cost scales with k (2–3× rows per fit) — runtime estimate unreliable from memory | Smoke measures real seconds/fit per level; estimate = measured × fits; checkpoint at P7-2 before the full run. |
| k=1 instability (6B showed warm FT on one cell can diverge/degenerate) | Diverged-run guards record NaN rows, disclosed as fallback rate; instability at k=1 is a legitimate finding on the curve, not something to hide (R7-C3). |
| FULL from-scratch cost unknown (80 supervised fits, inner selection loop) | Measured in smoke; GPU surfaced as an option at P7-2. |
| "Full target-domain training" interpretation | Fixed in writing above (7 non-test cells); flagged for the advisor if Dom prefers to confirm before running. |
| Subset-path sampling reduces coverage at k=2/3 (21/35 possible subsets, R=3 paths sampled) | Multi-split requirement satisfied via R paths × 8 t × 10 (pool,seed) = 240 subsets per level; resume/append design lets us raise R later WITHOUT protocol change. |
| Smoke/full output contamination | Separate filenames (6B lesson), asserted. |

## Stop conditions
Any assert failure → halt, no partial reporting. Divergence rate > 20% at any level → pause and
report before continuing. Actual runtime > 2× the P7-2 estimate → pause and re-confirm with Dom.

## Status
- [ ] P7-1 script + smoke
- [ ] P7-2 cost checkpoint (Dom)
- [ ] P7-3 full run
- [ ] P7-4 analysis + report + verifier
- [ ] P7-5 record, card, commit/push
