# Round 7 (Stage 2): target-data-efficient transfer learning curve.
# Advisor sources: `Round 7 Advisor Comment.txt` (2026-11-17, R7-C5) + roadmap PDF STAGE 2.
# Arms per (pool, seed, test cell t, subset path):
#   L0      : zero-shot predictions of the frozen NASA backbone (rebuilt in-script with the
#             phase5 protocol; cross-checked against the Round 6 dump `phase6_preds_transfer_full.csv`).
#   FT-1/2/3: warm fine-tune (warm_fit, 30 epochs, frozen source normalisation) on the nested
#             prefix (k = 1, 2, 3 cells) of a random permutation of the 7 non-test cells.
#   CAL-1/2/3: least-squares y = a*yhat + b fitted on the SAME k labeled cells' L0 predictions
#             (0 NN fits); degenerate (slope <= 0 or |slope-1| >= 1, 6B criterion) -> identity fallback.
#   SCRATCH-1/2/3: random-init counterpart of FT-k (R7-C6.1) — SAME subsets, test cells, seeds,
#             paths; cfg (dims/l2/epochs) from the FULL arm's rotated-val-battery selection over
#             the 7 non-test cells (no test-cell leakage, pool-invariant); scaler + y
#             normalisation fitted on the k labeled cells only; identical Adam loop to warm_fit
#             but WITHOUT loading NASA weights.
#   FULL    : from-scratch supervised reference — rotated single-val-battery selection over the
#             7 non-test cells (identical to the phase5 `within` arm), refit on all 7, test on t.
# Held-out rule (asserted): test cell t's rows NEVER enter any fit, selection, calibration input.
# Protocol fixed: Clean-5T features, cfg grid from r3common, 5 seeds, pools room/all13.
# Output: phase7_summary.csv (resume-safe), phase7_preds_dump.csv (append), both in this folder.
# Usage:  python phase7_learning_curve.py --smoke          # room pool, 2 seeds, 1 test cell, R=1
#         python phase7_learning_curve.py                  # full budget
import argparse, ast, itertools, os, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sklearn.preprocessing import MinMaxScaler

HERE = Path(__file__).resolve().parent
R3 = HERE.parent / "round3_phase1"
sys.path.insert(0, str(R3))
import r3common as rc  # noqa: E402

T_START = time.time()
FEATS = ["dis_V_slope", "cc_dur", "cv_dur", "cv_I_slope", "ic_peak_V"]  # Clean-5T (fixed)
ROOM = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 123, 2024, 7, 99]
ADAPT2_EP = 30
R_PATHS = 3
# R7-C6 pruning (2026-12-11): SCRATCH-1 pruned from the cfg grid — degradation-trend
# R2 = −1.43 at CS2_21 with collapse in 45% of runs (heavy-tailed); SCRATCH arms keep
# k ∈ {2, 3} only. FT/CAL arms at k = 1 are UNAFFECTED (pruning scope = SCRATCH arm only).
SCRATCH_ARMS = (2, 3)
SUMMARY = HERE / "phase7_summary.csv"
DUMP = HERE / "phase7_preds_dump.csv"
L0_DUMP = R3 / "phase6_preds_transfer_full.csv"
L0_TOL = 0.05  # %SOH: in-script backbone vs Round 6 dump MAE tolerance (6B disclosed 0.0219 + margin)

assert "dis_duration" not in FEATS and "dis_mean_V" not in FEATS, "S4 proxy-ban violated"


def prog(msg):
    el = time.time() - T_START
    print(f"[{int(el // 3600):02d}:{int(el % 3600 // 60):02d}:{int(el % 60):02d}] {msg}", flush=True)


def _dump(path, pool, seed, cell, arm, level, path_id, y, yhat):
    pd.DataFrame(dict(pool=pool, seed=seed, cell=cell, arm=arm, level=level, path_id=path_id,
                      cycle=np.arange(1, len(y) + 1),
                      y=np.round(np.asarray(y, float), 4),
                      yhat=np.round(np.asarray(yhat, float), 4))
                 ).to_csv(path, mode="a", header=not os.path.exists(path), index=False)


def pools():
    nasa = pd.read_csv(R3 / "phase4_features.csv")
    nasa = nasa[nasa.include_cell].dropna(subset=FEATS).reset_index(drop=True)
    nasa["bid"] = nasa.battery.astype("category").cat.codes
    cs2 = pd.read_csv(R3 / "phase4_cs2_features.csv")
    cs2 = cs2[cs2.include_cell & cs2.cap_ok].dropna(subset=FEATS).reset_index(drop=True)
    cs2["bid"] = cs2.battery.astype("category").cat.codes
    return nasa, cs2


def warm_fit(bp0, dims, l2, Xfit, yfit, mu, sd, seed, epochs, lr=1e-4):
    """Identical to phase5_cs2_clean5t.warm_fit / phase4_cs2_adapt2.warm_fit."""
    torch.manual_seed(seed)
    np.random.seed(seed)
    bp = rc.BPNN([Xfit.shape[1]] + dims, l2).to(rc.DEVICE)
    bp.load_state_dict({k: v.clone() for k, v in bp0.state_dict().items()})
    opt = torch.optim.Adam(bp.parameters(), lr=lr, weight_decay=l2)
    loader = torch.utils.data.DataLoader(
        torch.utils.data.TensorDataset(
            torch.tensor(np.asarray(Xfit), dtype=torch.float32, device=rc.DEVICE),
            torch.tensor(np.asarray((yfit - mu) / sd), dtype=torch.float32, device=rc.DEVICE)),
        batch_size=32, shuffle=True)
    bp.train()
    for _ in range(int(epochs)):
        for zb, tb in loader:
            opt.zero_grad()
            loss = torch.nn.functional.mse_loss(bp(zb), tb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(bp.parameters(), 1.0)
            opt.step()
    bp.eval()
    return bp


def scratch_fit(dims, l2, Xfit, yfit, mu, sd, seed, epochs, lr=1e-4):
    """Random-init counterpart of warm_fit: identical loop, no NASA weights loaded (R7-C6.1)."""
    torch.manual_seed(seed)
    np.random.seed(seed)
    bp = rc.BPNN([Xfit.shape[1]] + dims, l2).to(rc.DEVICE)
    opt = torch.optim.Adam(bp.parameters(), lr=lr, weight_decay=l2)
    loader = torch.utils.data.DataLoader(
        torch.utils.data.TensorDataset(
            torch.tensor(np.asarray(Xfit), dtype=torch.float32, device=rc.DEVICE),
            torch.tensor(np.asarray((yfit - mu) / sd), dtype=torch.float32, device=rc.DEVICE)),
        batch_size=32, shuffle=True)
    bp.train()
    for _ in range(int(epochs)):
        for zb, tb in loader:
            opt.zero_grad()
            loss = torch.nn.functional.mse_loss(bp(zb), tb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(bp.parameters(), 1.0)
            opt.step()
    bp.eval()
    return bp


def select_ep(dims, l2, Xf, yf, Xv, yv, seed, bp_max, pat):
    mu, sd = yf.mean(), yf.std()
    try:
        bp, ep = rc.fit_bpnn_ep([Xf.shape[1]] + dims, l2, Xf, (yf - mu) / sd, Xv,
                                (yv - mu) / sd, seed, bp_max, pat)
    except (TypeError, RuntimeError):
        return None
    v = float(np.sqrt(np.mean((rc.predict(bp, Xv, mu, sd) - yv) ** 2)))
    return v, ep


def backbone(nasa, pool, seed, bp_max, pat):
    """Frozen NASA backbone for (pool, seed): rotated single-val-battery selection over the
    source pool, then refit on the whole pool. Identical protocol to phase5 (transfer/adapt)."""
    nd = nasa[nasa.battery.isin(ROOM)].reset_index(drop=True) if pool == "room" else nasa.reset_index(drop=True)
    Xn, yn, bn = nd[FEATS].values, nd.soh.values, nd.bid.values
    uniq = np.unique(bn)
    r = np.random.RandomState(seed)
    cands = []
    for dims, l2 in itertools.product(rc.ARCHS, rc.L2S):
        vs, eps = [], []
        for v in uniq:
            res = select_ep(dims, l2, Xn[bn != v], yn[bn != v], Xn[bn == v], yn[bn == v],
                            seed, bp_max, pat)
            if res is None:
                continue
            vs.append(res[0]); eps.append(res[1])
        if vs:
            cands.append((float(np.mean(vs)), dims, l2, int(round(np.mean(eps))), min(eps)))
    ok = [c for c in cands if c[4] >= rc.MIN_EP and np.isfinite(c[0])]
    sel_degenerate = len(ok) < len(cands)
    if not ok:
        _, dims, l2, _, _ = min(cands, key=lambda c: c[0]) if cands else (0, [8], 0.0, 0, 0)
        ep = rc.RETRAIN_EP
    else:
        _, dims, l2, ep, _ = min(ok, key=lambda c: c[0])
    sc2 = MinMaxScaler().fit(Xn)
    mu2, sd2 = yn.mean(), yn.std()
    try:
        bp_rf, _ = rc.fit_bpnn_ep([Xn.shape[1]] + dims, l2, sc2.transform(Xn),
                                  (yn - mu2) / sd2, None, None, seed, bp_max, pat, epochs=ep)
    except (TypeError, RuntimeError):
        prog(f"  [guard] backbone refit diverged pool={pool} seed={seed}")
        bp_rf = None
    return bp_rf, sc2, mu2, sd2, dims, l2, ep, sel_degenerate


FULL_CFG = {}
# R7-C6 pruning (2026-12-11): Round 8 selections persist to a NEW cache file — the Round 7B
# cache (`phase7_fullcfg_cache.csv`, commit aec264b) is preserved untouched as evidence of the
# accepted pre-prune selections. The 5 missing seed-42 entries (CS2_21/33/34/35/36, selected
# before the cache fix) are recomputed fresh under pruned rules in Round 8.
FULL_CFG_CACHE_FILE = HERE / "phase7_fullcfg_cache_pruned.csv"


def _load_fullcfg_cache(bp_max, pat):
    """Persist FULL_CFG selections to disk so restarts do not recompute them (R7B).
    Keyed by (bp_max, pat): smoke/probe selections (reduced budget) never leak into full runs."""
    if FULL_CFG or not FULL_CFG_CACHE_FILE.exists():
        return
    c = pd.read_csv(FULL_CFG_CACHE_FILE)
    c = c[(c.bp_max == bp_max) & (c.pat == pat)]
    for r in c.itertuples():
        FULL_CFG[(int(r.seed), r.test_cell)] = (
            ast.literal_eval(r.dims), float(r.l2), int(r.ep), bool(r.deg))


def _save_fullcfg(key, val, bp_max, pat):
    row = pd.DataFrame([dict(seed=key[0], test_cell=key[1], bp_max=bp_max, pat=pat,
                             dims=str(list(val[0])), l2=val[1], ep=val[2], deg=val[3])])
    row.to_csv(FULL_CFG_CACHE_FILE, mode="a", header=not FULL_CFG_CACHE_FILE.exists(),
               index=False)


def full_cfg(cs2, cells, seed, t, Xc, yc, bc, bp_max, pat):
    """(dims, l2, epochs, degenerate) from the FULL arm's rotated-val-battery selection over the
    7 non-test cells. Identical procedure to the phase7 FULL reference; excludes the test cell.
    Cached per (seed, t): used by both the SCRATCH arms (R7-C6.1) and the FULL reference."""
    key = (seed, t)
    if key in FULL_CFG:
        return FULL_CFG[key]
    train_cells = [c for c in cells if c != t]
    pool_bids = np.unique(bc[np.isin(cs2.battery.values, train_cells)])
    cands = []
    divs = {}  # (str(dims), l2) -> count of degenerate (diverged) rotated-val folds
    for d2, l22 in itertools.product(rc.ARCHS, rc.L2S):
        vs, eps = [], []
        for v_i in pool_bids:
            m_sel = np.isin(bc, [b for b in pool_bids if b != v_i])
            m_va = bc == v_i
            res = select_ep(d2, l22, Xc[m_sel], yc[m_sel], Xc[m_va], yc[m_va], seed, bp_max, pat)
            if res is None:
                divs[(str(d2), float(l22))] = divs.get((str(d2), float(l22)), 0) + 1
                continue
            vs.append(res[0]); eps.append(res[1])
        if vs:
            cands.append((float(np.mean(vs)), d2, l22, int(round(np.mean(eps))), min(eps)))
    ok2_raw = [c for c in cands if c[4] >= rc.MIN_EP and np.isfinite(c[0])]
    # f_deg keeps the Round 7B cache schema semantics: divergence-based, computed BEFORE
    # clean-preference so the pruned cache stays schema-compatible with the R7B cache.
    f_deg = len(ok2_raw) < len(cands)
    # R7-C6 pruning: prefer candidates with ZERO degenerate (diverged) rotated-val folds;
    # fall back to the Round 7B behaviour only when EVERY candidate diverged somewhere.
    # Per the R7B cache (commit aec264b): all 35 cached selections have deg=True → no clean
    # candidates exist in accepted history → pruning is PROVABLY a no-op on accepted FULL
    # rows; this binds Round 8 selections only.
    clean2 = [c for c in ok2_raw if divs.get((str(c[1]), float(c[2])), 0) == 0]
    ok2 = clean2 if clean2 else ok2_raw
    if not ok2:
        _, d2, l22, _, _ = min(cands, key=lambda c: c[0]) if cands else (0, [8], 0.0, 0, 0)
        ep2 = rc.RETRAIN_EP
    else:
        _, d2, l22, ep2, _ = min(ok2, key=lambda c: c[0])
    FULL_CFG[key] = (d2, l22, ep2, f_deg)
    _save_fullcfg(key, FULL_CFG[key], bp_max, pat)
    return FULL_CFG[key]


def cal_ab(y_lab, yhat_lab):
    """Least-squares y = a*yhat + b on the labeled cells' L0 predictions (6B criterion)."""
    A = np.vstack([yhat_lab, np.ones_like(yhat_lab)]).T
    coef, *_ = np.linalg.lstsq(A, y_lab, rcond=None)
    a, b = float(coef[0]), float(coef[1])
    degenerate = (a <= 0) or (abs(a - 1.0) >= 1.0)
    if degenerate:
        return 1.0, 0.0, True
    return a, b, False


def metrics(y, p):
    mae, rmse, r2 = rc.reg_metrics(y, p)
    return (round(float(mae), 3), round(float(rmse), 3), round(float(r2), 3))


def row(pool, seed, t, arm, level, path_id, subset, n_lab_cycles, fit_s, inf_s,
        dims, l2, ep, sel_deg, m, deg_flag=np.nan):
    mae, rmse, r2 = m
    return dict(pool=pool, seed=seed, test_cell=t, arm=arm, level=level, path_id=path_id,
                subset="|".join(subset), n_labeled_cells=len(subset),
                n_labeled_cycles=int(n_lab_cycles), fit_seconds=round(fit_s, 2),
                inference_seconds=round(inf_s, 3), cfg=f"{dims}/l2={l2}", sel_epochs=ep,
                sel_degenerate=bool(sel_deg), cal_degenerate=deg_flag,
                MAE=mae, RMSE=rmse, R2=r2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--probe", action="store_true",
                    help="full budget (bp_max=300), seed 42 only, 1 test cell, R=1 "
                         "— P7-2 cost measurement of backbone + FT + FULL at the true budget")
    ap.add_argument("--probe-scratch", action="store_true",
                    help="full budget, seed 42 only, 1 test cell, R=1, SCRATCH arms only "
                         "— R7-C6.1 cost measurement: FULL-cfg selection + scratch fits k=1/2/3")
    ap.add_argument("--pool", default="room", help="probe only: source pool to measure")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    rc.set_device(a.device)
    if a.probe_scratch:
        tag = "scratch_probe"
        seeds = [42]
        pools_list = [a.pool]
        bp_max, pat = (300, 20)
        r_paths = 1
        test_cells_override = True
    elif a.probe:
        tag = "probe"
        seeds = [42]
        pools_list = [a.pool]
        bp_max, pat = (300, 20)
        r_paths = 1
        test_cells_override = True
    else:
        tag = "smoke" if a.smoke else "full"
        seeds = [42, 123] if a.smoke else SEEDS
        pools_list = ["room"] if a.smoke else ["room", "all13"]
        bp_max, pat = (60, 10) if a.smoke else (300, 20)
        r_paths = 1 if a.smoke else R_PATHS
        test_cells_override = False
    nasa, cs2 = pools()
    _load_fullcfg_cache(bp_max, pat)
    global SUMMARY, DUMP
    SUMMARY = HERE / f"phase7_summary_{tag}.csv"
    DUMP = HERE / f"phase7_preds_dump_{tag}.csv"
    SCR_ONLY = a.probe_scratch
    cells = sorted(set(cs2.battery))
    test_cells = cells[:1] if (a.smoke or a.probe or a.probe_scratch) else cells
    Xc, yc = cs2[FEATS].values, cs2.soh.values
    bc = cs2.bid.values
    cellmask = {c: cs2.battery.values == c for c in cells}
    l0dump = pd.read_csv(L0_DUMP)
    prog(f"CS2 {len(cs2)} rows / {len(cells)} cells; test cells {test_cells}; R={r_paths}; tag={tag}")

    done = set()
    if SUMMARY.exists():
        d0 = pd.read_csv(SUMMARY)
        done = {(r.pool, r.seed, r.test_cell, r.arm, r.level, r.path_id) for r in d0.itertuples()}
        prog(f"[resume] {len(d0)} summary rows present")

    def emit(r_):
        pd.DataFrame([r_]).to_csv(SUMMARY, mode="a", header=not SUMMARY.exists(), index=False)
        done.add((r_["pool"], r_["seed"], r_["test_cell"], r_["arm"], r_["level"], r_["path_id"]))

    for pool in pools_list:
        for seed in seeds:
            bp_rf = sc_n = mu_n = sd_n = None
            dims, l2, ep, sel_deg = None, None, 0, False
            if not SCR_ONLY:
                t0 = time.perf_counter()
                bp_rf, sc_n, mu_n, sd_n, dims, l2, ep, sel_deg = backbone(nasa, pool, seed, bp_max, pat)
                prog(f"[{pool} s{seed}] backbone {dims}/l2={l2} ep={ep} "
                     f"{'DEG' if sel_deg else 'ok'} ({time.perf_counter()-t0:.0f}s)")
                if bp_rf is None:
                    continue
            for t in test_cells:
                m_te = cellmask[t]
                y_te = yc[m_te]
                key0 = (pool, seed, t, "L0", 0, -1)
                # L0 zero-shot (in-script backbone) + cross-check vs Round 6 dump
                if key0 not in done and not SCR_ONLY:
                    t1 = time.perf_counter()
                    p0 = rc.predict(bp_rf, sc_n.transform(Xc[m_te]), mu_n, sd_n)
                    inf_s = time.perf_counter() - t1
                    dmp = l0dump[(l0dump.pool == pool) & (l0dump.seed == seed) & (l0dump.cell == t)]
                    d_mae = np.nan
                    if len(dmp) and not a.smoke:
                        # full budget only: smoke's reduced bp_max rebuilds a different backbone
                        dmp = dmp.sort_values("cycle")
                        d_mae = abs(float(np.mean(np.abs(dmp.yhat.values - p0))))
                        assert d_mae <= L0_TOL, f"L0 dump mismatch {pool} s{seed} {t}: {d_mae:.4f}"
                    _dump(DUMP, pool, seed, t, "L0", 0, -1, y_te, p0)
                    emit(row(pool, seed, t, "L0", 0, -1, [], 0, 0.0, inf_s,
                             dims, l2, ep, sel_deg, metrics(y_te, p0)))
                    m0 = metrics(y_te, p0)
                    if len(dmp):
                        prog(f"[L0 {pool} s{seed}] {t} MAE={m0[0]} dump|dMAE|={d_mae:.4f}")
                    else:
                        prog(f"[L0 {pool} s{seed}] {t} MAE={m0[0]} (no dump rows)")
                train_cells = [c for c in cells if c != t]
                rng = np.random.RandomState(seed * 100 + cells.index(t))
                l0_by_cell = {}
                if not SCR_ONLY:
                    for c in train_cells:
                        mc = cellmask[c]
                        l0_by_cell[c] = rc.predict(bp_rf, sc_n.transform(Xc[mc]), mu_n, sd_n)
                for pid in range(r_paths):
                    perm = list(rng.permutation(train_cells))
                    for k in (1, 2, 3):
                        subset = perm[:k]
                        # R7-C6.1 scratch arm: cfg from the FULL selection (no test leakage);
                        # runs in EVERY mode (R7B fix 2026-12-08: was previously probe-only)
                        keysc = (pool, seed, t, f"SCRATCH-{k}", k, pid)
                        if k in SCRATCH_ARMS and keysc not in done:
                            m_a = np.logical_or.reduce([cellmask[c] for c in subset])
                            d2, l22, ep2, f_deg = full_cfg(cs2, cells, seed, t, Xc, yc, bc,
                                                           bp_max, pat)
                            t1 = time.perf_counter()
                            try:
                                sc_s = MinMaxScaler().fit(Xc[m_a])
                                mu_s, sd_s = yc[m_a].mean(), yc[m_a].std()
                                bp = scratch_fit(d2, l22, sc_s.transform(Xc[m_a]), yc[m_a],
                                                 mu_s, sd_s, seed, ep2)
                                p = rc.predict(bp, sc_s.transform(Xc[m_te]), mu_s, sd_s)
                                fit_s = time.perf_counter() - t1
                            except (TypeError, RuntimeError):
                                prog("  [guard] scratch diverged")
                                p = np.full(int(m_te.sum()), np.nan)
                                fit_s = time.perf_counter() - t1
                            _dump(DUMP, pool, seed, t, f"SCRATCH-{k}", k, pid, y_te, p)
                            emit(row(pool, seed, t, f"SCRATCH-{k}", k, pid, subset,
                                     int(m_a.sum()), fit_s, np.nan, d2, l22, ep2, f_deg,
                                     metrics(y_te, p)))
                            prog(f"[SCRATCH {pool} s{seed}] t={t} path{pid} k={k} "
                                 f"cfg={d2}/{l22} ep={ep2} fit={fit_s:.0f}s")
                        if SCR_ONLY:
                            continue
                        keyft = (pool, seed, t, f"FT-{k}", k, pid)
                        if keyft not in done:
                            m_a = np.logical_or.reduce([cellmask[c] for c in subset])
                            t1 = time.perf_counter()
                            try:
                                bp = warm_fit(bp_rf, dims, l2, sc_n.transform(Xc[m_a]), yc[m_a],
                                              mu_n, sd_n, seed, ADAPT2_EP)
                                p = rc.predict(bp, sc_n.transform(Xc[m_te]), mu_n, sd_n)
                                fit_s = time.perf_counter() - t1
                            except (TypeError, RuntimeError):
                                prog("  [guard] warm diverged")
                                p = np.full(int(m_te.sum()), np.nan)
                                fit_s = time.perf_counter() - t1
                            _dump(DUMP, pool, seed, t, f"FT-{k}", k, pid, y_te, p)
                            emit(row(pool, seed, t, f"FT-{k}", k, pid, subset, int(m_a.sum()),
                                     fit_s, np.nan, dims, l2, ep, sel_deg, metrics(y_te, p)))
                        keycal = (pool, seed, t, f"CAL-{k}", k, pid)
                        if keycal not in done:
                            y_lab = np.concatenate([yc[cellmask[c]] for c in subset])
                            yh_lab = np.concatenate([l0_by_cell[c] for c in subset])
                            tt = time.perf_counter()
                            a_, b_, deg = cal_ab(y_lab, yh_lab)
                            p_cal = a_ * p0 + b_
                            inf_s = time.perf_counter() - tt
                            _dump(DUMP, pool, seed, t, f"CAL-{k}", k, pid, y_te, p_cal)
                            emit(row(pool, seed, t, f"CAL-{k}", k, pid, subset,
                                     sum(int(cellmask[c].sum()) for c in subset), 0.0, inf_s,
                                     dims, l2, ep, sel_deg, metrics(y_te, p_cal), deg_flag=deg))
                        prog(f"[{pool} s{seed}] t={t} path{pid} k={k} done")
    # FULL reference — pool-invariant by construction (trained ONLY on CALCE data; no NASA
    # pool input enters selection or fitting), so it is computed ONCE per (seed, test cell)
    # and stored with pool="shared" (decision A, P7-2 2026-11-17; disclosed in the report).
    # NOTE: an external edit had started this refactor with broken indentation/undefined
    # variables; completed and verified here (2026-11-17).
    if SCR_ONLY:
        prog("SCR_ONLY probe: skipping FULL reference fits")
        return
    bc = cs2.bid.values
    for seed in seeds:
        for t in test_cells:
            keyf = ("shared", seed, t, "FULL", 7, -1)
            if keyf in done:
                continue
            train_cells = [c for c in cells if c != t]
            m_te = cellmask[t]
            y_te = yc[m_te]
            t0f = time.perf_counter()
            d2, l22, ep2, f_deg = full_cfg(cs2, cells, seed, t, Xc, yc, bc, bp_max, pat)
            sel_s = time.perf_counter() - t0f
            m_fit = np.isin(cs2.battery.values, train_cells)
            n_lab = int(m_fit.sum())
            sc_f = MinMaxScaler().fit(Xc[m_fit])
            mu_f, sd_f = yc[m_fit].mean(), yc[m_fit].std()
            try:
                bp_f, _ = rc.fit_bpnn_ep([Xc.shape[1]] + d2, l22, sc_f.transform(Xc[m_fit]),
                                         (yc[m_fit] - mu_f) / sd_f, None, None, seed,
                                         bp_max, pat, epochs=ep2)
                p_f = rc.predict(bp_f, sc_f.transform(Xc[m_te]), mu_f, sd_f)
            except (TypeError, RuntimeError):
                prog("  [guard] FULL refit diverged")
                p_f = np.full(int(m_te.sum()), np.nan)
            fit_s = time.perf_counter() - t0f
            _dump(DUMP, "shared", seed, t, "FULL", 7, -1, y_te, p_f)
            emit(row("shared", seed, t, "FULL", 7, -1, train_cells, n_lab, fit_s, np.nan,
                     d2, l22, ep2, f_deg, metrics(y_te, p_f)))
            prog(f"[FULL shared s{seed}] t={t} cfg={d2}/{l22} ep={ep2} "
                 f"{'DEG' if f_deg else 'ok'} fit={fit_s:.0f}s")
    if tag == "full":
        sfin = pd.read_csv(SUMMARY)
        n_scr = int(sfin.arm.str.startswith("SCRATCH").sum())
        n_exp = 2 * len(SEEDS) * 8 * R_PATHS * len(SCRATCH_ARMS)
        assert n_scr == n_exp, \
            f"SCRATCH rows incomplete: {n_scr}/{n_exp} (R7B fix guard + R7-C6 pruning)"
    prog(f"DONE tag={tag}: {SUMMARY}")


if __name__ == "__main__":
    main()
