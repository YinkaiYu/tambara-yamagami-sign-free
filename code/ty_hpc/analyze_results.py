"""Reproducible statistical analysis and verification pipeline for TY SSE results.

Computes pooled estimators, separated Binder-only vs. independent magnetization
scaling fits with bootstrap error propagation, twist-sector reweighting checks,
independent-chain clock moment/histogram audits, and full-space ED/two-seed
audits directly from the raw JSON/CSV archives in ``code/ty_hpc/results/``.

Usage (from repository root):
    python code/ty_hpc/analyze_results.py --write --verify
    python code/ty_hpc/analyze_results.py --verify
"""

import argparse
import collections
import glob
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import chi2 as chi2_dist


DEFAULT_RESULTS_DIR = Path("code/ty_hpc/results")
OMEGA_XY = 0.789
OMEGA_ISING = 0.83
BOOT_SEED = 20261207
N_BOOT = 500


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_json(path, payload):
    Path(path).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def chi2_pvalue(stat, dof):
    return float(chi2_dist.sf(stat, dof)) if dof > 0 else float("nan")


def pool_records(recs, key):
    """Pool independent MC chains with unbiased equal-chain weighting.

    Using equal chain weights avoids inverse-variance weighting (IVW) bias on
    nonlinear ratio observables (such as Binder cumulants U_4) when chain
    variance correlates with the chain estimate. For the equal-weight mean
    mu_eq = sum(v_i)/n, the independent within-chain contribution is
    se_within = sqrt(sum(s_i^2))/n, combined with Birge scaling and sample SE
    via max(se_eq, se_within * birge, se_within) to reflect inter-chain scatter.
    """
    if len(recs) == 1:
        r0 = recs[0]
        return float(r0[key]), float(r0.get(key + "_se", 0.0)), 0.0
    vals = np.array([r[key] for r in recs], dtype=float)
    ses = np.array([max(r.get(key + "_se", 0.0), 1e-30) for r in recs], dtype=float)
    mu_eq = float(np.mean(vals))
    se_eq = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    se_within = math.sqrt(float(np.sum(ses ** 2))) / len(recs)
    w = 1.0 / (ses ** 2)
    mu_ivw = float(np.sum(w * vals) / np.sum(w))
    chi2_ivw = float(np.sum(((vals - mu_ivw) / ses) ** 2))
    birge = math.sqrt(max(1.0, chi2_ivw / (len(recs) - 1)))
    return mu_eq, max(se_eq, se_within * birge, se_within), chi2_ivw


def fit_binder_only(pooled, key_y, window, min_L, max_L, corr, omega, p0_slope):
    """Fit Binder cumulant U_4(h, L) independently of magnetization."""
    sub = sorted(
        [p for p in pooled if min_L <= p["L"] <= max_L and window[0] - 1e-9 <= p["h"] <= window[1] + 1e-9],
        key=lambda p: (p["L"], p["h"]),
    )
    hs = np.array([p["h"] for p in sub], dtype=float)
    Ls = np.array([p["L"] for p in sub], dtype=float)
    ys = np.array([p[key_y] for p in sub], dtype=float)
    ses = np.array([p[key_y + "_se"] for p in sub], dtype=float)

    def model(hl, hc, nu, u_star, c1, c2, *b):
        x = 100.0 * (hl[0] - hc) * (hl[1] / 12.0) ** (1.0 / nu)
        val = u_star + c1 * x + c2 * x * x
        return val + b[0] * (hl[1] / 12.0) ** (-omega) if corr else val

    p0 = [0.5 * (window[0] + window[1]), 0.65, 0.30, p0_slope, 0.0] + ([0.05 if p0_slope < 0 else 0.0] if corr else [])
    par, cov = curve_fit(model, (hs, Ls), ys, sigma=ses, absolute_sigma=True, p0=p0, maxfev=25000)
    err = np.sqrt(np.diag(cov))
    res = (model((hs, Ls), *par) - ys) / ses
    chi2_u = float(res @ res)
    dof_u = len(ys) - len(par)
    return {
        "window": list(window),
        "min_L": min_L,
        "max_L": max_L,
        "corr": bool(corr),
        "omega": omega,
        "hc": float(par[0]),
        "hc_se": float(err[0]),
        "nu": float(par[1]),
        "nu_se": float(err[1]),
        "U4_star": float(par[2]),
        "U4_star_se": float(err[2]),
        "b_corr": float(par[5]) if corr else 0.0,
        "b_corr_se": float(err[5]) if corr else 0.0,
        "chi2_U": chi2_u,
        "dof_U": dof_u,
        "p_U": chi2_pvalue(chi2_u, dof_u),
        "chi2": chi2_u,
        "dof": dof_u,
    }


def _interp_quadratic_at(hs, ys, ses, h_target):
    """Weighted quadratic interpolation of y(h) at h_target and its variance."""
    dx = hs - h_target
    X = np.column_stack([np.ones_like(dx), dx, dx * dx])
    W = np.diag(1.0 / (ses ** 2))
    cov_c = np.linalg.inv(X.T @ W @ X)
    coef = cov_c @ (X.T @ W @ ys)
    return float(coef[0]), float(math.sqrt(max(cov_c[0, 0], 1e-30)))


def fit_magnetization_scaling(pooled, key_y, power_mult, hc, hc_se, window, min_L, max_L, corr, omega, n_boot=N_BOOT):
    """Independent weighted power-law fit to interpolated M^2(h_c, L) or |m|(h_c, L).

    Fits A * (L/12)^{-power_mult * (beta/nu)} * [1 + c (L/12)^{-omega}].
    Total uncertainty propagates both interpolated magnetization SEs and
    sigma(h_c) from the Binder-only fit via parametric bootstrap.
    """
    Ls_list = sorted({p["L"] for p in pooled if min_L <= p["L"] <= max_L})
    sub_by_L = {}
    ys_c, ses_c = [], []
    for L in Ls_list:
        pts = sorted(
            [p for p in pooled if p["L"] == L and window[0] - 1e-9 <= p["h"] <= window[1] + 1e-9],
            key=lambda p: p["h"],
        )
        hs = np.array([p["h"] for p in pts], dtype=float)
        ym = np.array([p[key_y] for p in pts], dtype=float)
        sm = np.array([p[key_y + "_se"] for p in pts], dtype=float)
        sub_by_L[L] = (hs, ym, sm)
        val, se = _interp_quadratic_at(hs, ym, sm, hc)
        ys_c.append(val)
        ses_c.append(se)

    Ls = np.array(Ls_list, dtype=float)
    ys = np.array(ys_c, dtype=float)
    ses = np.array(ses_c, dtype=float)
    dof_m = len(Ls) - (3 if corr else 2)
    if dof_m < 0:
        return None

    def model(L_arr, amp, beta_nu, *c):
        base = amp * (L_arr / 12.0) ** (-power_mult * beta_nu)
        return base * (1.0 + c[0] * (L_arr / 12.0) ** (-omega)) if corr else base

    p0 = [float(np.median(ys)), 0.52] + ([0.0] if corr else [])
    par, cov = curve_fit(model, Ls, ys, sigma=ses, absolute_sigma=True, p0=p0, maxfev=25000)
    res = (model(Ls, *par) - ys) / ses
    chi2_m = float(res @ res)
    fit_se = float(np.sqrt(cov[1, 1])) if dof_m > 0 and np.isfinite(cov[1, 1]) else float("nan")

    rng = np.random.default_rng(BOOT_SEED)
    boot_vals = []
    for _ in range(n_boot):
        hc_b = hc + rng.normal(0.0, hc_se)
        yb = []
        for L in Ls_list:
            hs, ym, sm = sub_by_L[L]
            ym_b = ym + rng.normal(0.0, sm)
            vb, _ = _interp_quadratic_at(hs, ym_b, sm, hc_b)
            yb.append(vb)
        try:
            pb, _ = curve_fit(model, Ls, np.array(yb), sigma=ses, absolute_sigma=True, p0=par, maxfev=10000)
            boot_vals.append(float(pb[1]))
        except Exception:
            pass
    boot_se = float(np.std(boot_vals, ddof=1)) if len(boot_vals) > 1 else float("nan")

    return {
        "observable": key_y,
        "corr": bool(corr),
        "omega": omega if corr else None,
        "beta_over_nu": float(par[1]),
        "fit_se": fit_se,
        "boot_se": boot_se,
        "c_corr": float(par[2]) if corr else 0.0,
        "chi2_M": chi2_m,
        "dof_M": dof_m,
        "p_M": chi2_pvalue(chi2_m, dof_m),
        "interpolated_values": [
            {"L": int(L), "value": float(v), "se": float(s)} for L, v, s in zip(Ls_list, ys, ses)
        ],
    }


def analyze_pillar_a_xy(results_dir):
    files = (
        sorted(glob.glob(str(results_dir / "pillar_a_xy" / "*.json")))
        + sorted(glob.glob(str(results_dir / "pillar_a_xy_ext" / "*.json")))
        + sorted(glob.glob(str(results_dir / "overnight" / "xy30" / "*.json")))
    )
    raw = [load_json(f) for f in files]
    grp = collections.defaultdict(list)
    for r in raw:
        if not (r["d"] == 2 and r["fixed_space"] == 0 and r["fixed_time"] == 0):
            raise ValueError(f"Unexpected sector in Pillar A XY record: {r}")
        grp[(r["L"], round(r["h"], 6))].append(r)

    pooled = []
    for (L, h), recs in sorted(grp.items()):
        u4, u4_se, u4_chi2 = pool_records(recs, "U4_clock_w0")
        mk2, mk2_se, _ = pool_records(recs, "mK2_w0")
        mk4, mk4_se, _ = pool_records(recs, "mK4_w0")
        c6, c6_se, _ = pool_records(recs, "cos6theta_w0")
        rm6, rm6_se, _ = pool_records(recs, "Re_mK6_w0")
        amk, amk_se, _ = pool_records(recs, "abs_mK_w0")
        pooled.append(
            {
                "L": L,
                "h": h,
                "n_seeds": len(recs),
                "sweeps_list": sorted({r["sweeps"] for r in recs}),
                "U4": u4,
                "U4_se": u4_se,
                "U4_chain_chi2": u4_chi2,
                "mK2": mk2,
                "mK2_se": mk2_se,
                "mK4": mk4,
                "mK4_se": mk4_se,
                "cos6": c6,
                "cos6_se": c6_se,
                "Re_mK6": rm6,
                "Re_mK6_se": rm6_se,
                "abs_mK": amk,
                "abs_mK_se": amk_se,
            }
        )

    def build_fit(win, min_L, max_L, corr):
        f = fit_binder_only(pooled, "U4", win, min_L, max_L, corr, OMEGA_XY, p0_slope=-0.25)
        mag = {}
        for key, mult in (("mK2", 2.0), ("abs_mK", 1.0)):
            for mcorr in (False, True):
                tag = f"{key}_{'corrected' if mcorr else 'uncorrected'}"
                mag[tag] = fit_magnetization_scaling(
                    pooled, key, mult, f["hc"], f["hc_se"], win, min_L, max_L, mcorr, OMEGA_XY
                )
        f["mag_fits"] = mag
        f["beta_over_nu"] = mag["mK2_uncorrected"]["beta_over_nu"]
        f["beta_over_nu_se"] = mag["mK2_uncorrected"]["boot_se"]
        return f

    windows = ([-0.312, -0.296], [-0.308, -0.296], [-0.312, -0.292])
    size_ranges = ((6, 30), (9, 30), (12, 30), (6, 24), (9, 24), (9, 18), (12, 24))
    fits = []
    for win in windows:
        for min_L, max_L in size_ranges:
            for corr in (True, False):
                fits.append(build_fit(win, min_L, max_L, corr))

    primary = next(
        f for f in fits if f["window"] == [-0.312, -0.296] and f["min_L"] == 6 and f["max_L"] == 30 and f["corr"]
    )
    return {
        "ensemble": {
            "d": 2,
            "fixed_space": 0,
            "fixed_time": 0,
            "beta_over_L": 2.0,
            "n_raw_files": len(raw),
            "n_pooled_points": len(pooled),
            "sizes": sorted({p["L"] for p in pooled}),
            "pooling_rule": "equal_chain mean with max(se_chain, se_within*birge, se_within)",
            "bootstrap_draws": N_BOOT,
            "bootstrap_seed": BOOT_SEED,
        },
        "primary_fit": primary,
        "pooled": pooled,
        "fits": fits,
    }


def _reweight_pair(r2, r3):
    """Compute exact d=2 -> d=3 twist-sector predictions and covariance variants."""
    p2w, p2w_se = r2["P_w_nonzero"], r2["P_w_nonzero_se"]
    p20, p20_se = r2["P_w00"], r2["P_w00_se"]
    p2t, p2t_se = r2["P_t1_given_w0"], r2["P_t1_given_w0_se"]
    p2t_tot, p2t_tot_se = r2["P_t1"], r2["P_t1_se"]

    p3w, p3w_se = r3["P_w_nonzero"], r3["P_w_nonzero_se"]
    p3t, p3t_se = r3["P_t1_given_w0"], r3["P_t1_given_w0_se"]
    p3t_tot, p3t_tot_se = r3["P_t1"], r3["P_t1_se"]

    p2_000 = p20 * (1.0 - p2t)
    p2_000_se_uncorr = math.hypot((1.0 - p2t) * p20_se, p20 * p2t_se)
    denom = 1.0 + 0.5 * p2_000

    pred_w = p2w / denom
    pred_t_tot = p2t_tot / denom
    den_cond = 1.5 - 0.5 * p2t
    pred_t_cond = p2t / den_cond
    pred_t_cond_se = (1.5 / (den_cond ** 2)) * p2t_se

    # 1. Uncorrelated quadrature propagating P_2(w!=0), P_2(w00), P_2(t=1|w=0)
    pred_w_se_uncorr = math.hypot(p2w_se / denom, p2w * 0.5 * p2_000_se_uncorr / (denom ** 2))
    pred_t_tot_se_uncorr = math.hypot(p2t_tot_se / denom, p2t_tot * 0.5 * p2_000_se_uncorr / (denom ** 2))

    # 2. Exact derivative accounting for normalization P_2(w00) = 1 - P_2(w!=0)
    df_dp2w = (1.0 + 0.5 * (1.0 - p2t)) / (denom ** 2)
    df_dp2t = p2w * 0.5 * (1.0 - p2w) / (denom ** 2)
    pred_w_se_corr = math.hypot(df_dp2w * p2w_se, df_dp2t * p2t_se)

    # 3. Fixed-denominator approximation (matches legacy pillar_b_summary checks)
    pred_w_se_fixed = p2w_se / denom
    pred_t_tot_se_fixed = p2t_tot_se / denom

    def pull(meas, mse, pred, pse):
        comb = math.hypot(mse, pse)
        return (meas - pred) / comb if comb > 0 else 0.0

    return {
        "L": r2["L"],
        "h": round(r2["h"], 6),
        "P2_w_nonzero": p2w,
        "P2_w_nonzero_se": p2w_se,
        "P2_w00": p20,
        "P2_w00_se": p20_se,
        "P2_000": p2_000,
        "P2_000_se": p2_000_se_uncorr,
        "P2_t1": p2t_tot,
        "P2_t1_se": p2t_tot_se,
        "P2_t1_given_w0": p2t,
        "P2_t1_given_w0_se": p2t_se,
        "P3_w_meas": p3w,
        "P3_w_meas_se": p3w_se,
        "P3_w_from_d2": pred_w,
        "P3_w_from_d2_se_uncorr": pred_w_se_uncorr,
        "P3_w_from_d2_se_corr": pred_w_se_corr,
        "P3_w_from_d2_se_fixed": pred_w_se_fixed,
        "z_w": pull(p3w, p3w_se, pred_w, pred_w_se_uncorr),
        "z_w_corr": pull(p3w, p3w_se, pred_w, pred_w_se_corr),
        "z_w_fixed_denom": pull(p3w, p3w_se, pred_w, pred_w_se_fixed),
        "P3_t1_meas": p3t_tot,
        "P3_t1_meas_se": p3t_tot_se,
        "P3_t1_from_d2": pred_t_tot,
        "P3_t1_from_d2_se_uncorr": pred_t_tot_se_uncorr,
        "z_t1": pull(p3t_tot, p3t_tot_se, pred_t_tot, pred_t_tot_se_uncorr),
        "z_t1_fixed_denom": pull(p3t_tot, p3t_tot_se, pred_t_tot, pred_t_tot_se_fixed),
        "P3_t1_given_w0": p3t,
        "P3_t1_given_w0_se": p3t_se,
        "pred_P3_t1_given_w0": pred_t_cond,
        "pred_P3_t1_given_w0_se": pred_t_cond_se,
        "z_t1_given_w0": pull(p3t, p3t_se, pred_t_cond, pred_t_cond_se),
    }


def _reweight_stats(rows):
    def summary_for(key):
        zs = [abs(r[key]) for r in rows]
        return {"rms": float(math.sqrt(np.mean(np.square(zs)))), "max_abs": float(max(zs))}

    return {
        "count": len(rows),
        "uncorr_quad": {"z_w": summary_for("z_w"), "z_t1": summary_for("z_t1")},
        "corr_pw0": {"z_w": summary_for("z_w_corr")},
        "fixed_denom": {"z_w": summary_for("z_w_fixed_denom"), "z_t1": summary_for("z_t1_fixed_denom")},
    }


def analyze_pillar_b(results_dir):
    files = sorted(glob.glob(str(results_dir / "pillar_b" / "*.json"))) + sorted(
        glob.glob(str(results_dir / "overnight" / "fm24" / "*.json"))
    )
    raw = [load_json(f) for f in files]
    grp = collections.defaultdict(list)
    for r in raw:
        grp[(r["d"], r["L"], round(r["h"], 6))].append(r)

    fits_out = {}
    window = [0.104, 0.106]
    for d in (2, 3):
        pooled = []
        for (dd, L, h), recs in sorted(grp.items()):
            if dd != d:
                continue
            u4, u4_se, _ = pool_records(recs, "U4_FM_w0")
            m2, m2_se, _ = pool_records(recs, "M2_w0")
            pooled.append({"L": L, "h": h, "n_seeds": len(recs), "U4": u4, "U4_se": u4_se, "M2": m2, "M2_se": m2_se})

        d_fits = []
        for max_L, mins in ((24, (6, 9, 12)), (18, (6, 9))):
            for min_L in mins:
                for corr in (True, False):
                    f = fit_binder_only(pooled, "U4", window, min_L, max_L, corr, OMEGA_ISING, p0_slope=0.5)
                    f["correction"] = f.pop("corr")
                    mag = {}
                    for mcorr in (False, True):
                        tag = f"M2_{'corrected' if mcorr else 'uncorrected'}"
                        mag[tag] = fit_magnetization_scaling(
                            pooled, "M2", 2.0, f["hc"], f["hc_se"], window, min_L, max_L, mcorr, OMEGA_ISING
                        )
                    f["mag_fits"] = mag
                    f["beta_over_nu"] = mag["M2_uncorrected"]["beta_over_nu"]
                    f["beta_over_nu_se"] = mag["M2_uncorrected"]["boot_se"]
                    d_fits.append(f)
        fits_out[f"d={d}"] = d_fits

    # Build paired d=2 vs d=3 reweighting table
    by_pair = {}
    for (d, L, h), recs in sorted(grp.items()):
        u_w, u_w_se, _ = pool_records(recs, "P_w_nonzero")
        u_0, u_0_se, _ = pool_records(recs, "P_w00")
        u_t, u_t_se, _ = pool_records(recs, "P_t1_given_w0")
        u_tt, u_tt_se, _ = pool_records(recs, "P_t1")
        by_pair[(d, L, h)] = {
            "L": L, "h": h,
            "P_w_nonzero": u_w, "P_w_nonzero_se": u_w_se,
            "P_w00": u_0, "P_w00_se": u_0_se,
            "P_t1_given_w0": u_t, "P_t1_given_w0_se": u_t_se,
            "P_t1": u_tt, "P_t1_se": u_tt_se,
        }

    checks = []
    for (d, L, h), r2 in sorted(by_pair.items()):
        if d == 2 and (3, L, h) in by_pair:
            checks.append(_reweight_pair(r2, by_pair[(3, L, h)]))

    thresh = [c for c in checks if c["P3_w_meas"] > 0.01]
    s_all = _reweight_stats(checks)
    s_thr = _reweight_stats(thresh)
    return {
        "fit_window": window,
        "omega_correction": OMEGA_ISING,
        "n_raw_files": len(raw),
        "fits": fits_out,
        "reweighting_identity": {
            "formula": "P_3(w!=0) = P_2(w!=0) / (1 + 0.5 * P_2(0,0,0)); P_3(t=1) = P_2(t=1) / (1 + 0.5 * P_2(0,0,0))",
            "covariance_note": (
                "Reports both uncorr_quad (treating P_2(w!=0), P_2(w00), P_2(t=1|w=0) as independent), "
                "corr_pw0 (using exact normalization P_2(w00) = 1 - P_2(w!=0)), and fixed_denom (p2_se / denom)."
            ),
            "threshold_rule": "P_3(w!=0) > 0.01",
            "all_pairs_count": len(checks),
            "num_pairs_with_signal": len(thresh),
            "all_pairs_stats": s_all,
            "threshold_stats": s_thr,
            "max_z_w": s_thr["uncorr_quad"]["z_w"]["max_abs"],
            "rms_z_w": s_thr["uncorr_quad"]["z_w"]["rms"],
            "max_z_t1": s_thr["uncorr_quad"]["z_t1"]["max_abs"],
            "rms_z_t1": s_thr["uncorr_quad"]["z_t1"]["rms"],
            "checks": checks,
        },
    }


def analyze_pillar_a_pt(results_dir):
    files = sorted(glob.glob(str(results_dir / "pillar_a_pt" / "*.json"))) + sorted(
        glob.glob(str(results_dir / "pillar_a_pt_ext" / "*.json"))
    )
    raw = [load_json(f) for f in files]
    grp = collections.defaultdict(list)
    for r in raw:
        grp[(r["d"], r["L"], round(r["h"], 6))].append(r)

    keys = ("P_w_nonzero", "P_w00", "P_t1", "P_t1_given_w0")
    records = []
    by_key = {}
    for (d, L, h), recs in sorted(grp.items()):
        rec = {"d": d, "L": L, "h": h, "n_seeds": len(recs)}
        for k in keys:
            mu, se, _ = pool_records(recs, k)
            rec[k] = mu
            rec[k + "_se"] = se
        records.append(rec)
        by_key[(d, L, h)] = rec

    rew = []
    for (d, L, h), r2 in sorted(by_key.items()):
        if d == 2 and (3, L, h) in by_key:
            rew.append(_reweight_pair(r2, by_key[(3, L, h)]))

    return {
        "n_raw_files": len(raw),
        "pt_schedule": {
            "L=6": {"replicas": 32, "beta_min": 1.0, "beta_max": 12.0},
            "L=9": {"replicas": 48, "beta_min": 1.0, "beta_max": 18.0},
            "L=12": {"replicas": 64, "beta_min": 1.2, "beta_max": 24.0},
        },
        "reweighting_summary": {
            "num_pairs": len(rew),
            "uncorr_quad_rms_z_w": float(math.sqrt(np.mean([r["z_w"] ** 2 for r in rew]))),
            "uncorr_quad_max_abs_z_w": float(max(abs(r["z_w"]) for r in rew)),
            "corr_pw0_rms_z_w": float(math.sqrt(np.mean([r["z_w_corr"] ** 2 for r in rew]))),
            "corr_pw0_max_abs_z_w": float(max(abs(r["z_w_corr"]) for r in rew)),
            "rms_z_t1_given_w0": float(math.sqrt(np.mean([r["z_t1_given_w0"] ** 2 for r in rew]))),
            "max_abs_z_t1_given_w0": float(max(abs(r["z_t1_given_w0"]) for r in rew)),
        },
        "records": records,
        "reweighting": rew,
    }


def _audit_size_runs(rows):
    """Run two-seed (random vs valid), swap-rate, and finite-volume T_def audits for fixed L."""
    by_cfg = collections.defaultdict(dict)
    for r in rows:
        key = (r["d"], round(r["Kv"], 4), round(r["h"], 4), round(1.0 / r["beta"], 4))
        by_cfg[key][r.get("init", "unknown")] = r

    obs = ("E_per_face", "Cv_per_face", "Qv_mean", "p_all_valid", "Bp_mean", "Bp_ab_mean", "sign_x_mean")
    two_seed = []
    for (d, Kv, h, T), dm in sorted(by_cfg.items()):
        if "random" in dm and "valid" in dm:
            a, b = dm["random"], dm["valid"]
            pulls = {k: (a[k] - b[k]) / math.hypot(a[k + "_se"], b[k + "_se"]) for k in obs}
            sw_a = [v for k, v in a.items() if k.startswith("pt_swap_rate_") and not k.endswith("_se")]
            sw_b = [v for k, v in b.items() if k.startswith("pt_swap_rate_") and not k.endswith("_se")]
            two_seed.append(
                {
                    "d": d, "Kv": Kv, "h": h, "T": T,
                    "sw_min_rand": float(min(sw_a)),
                    "sw_min_valid": float(min(sw_b)),
                    "max_abs_z": float(max(abs(v) for v in pulls.values())),
                    "pulls": pulls,
                }
            )

    sw_all = [
        v for r in rows for k, v in r.items() if k.startswith("pt_swap_rate_") and not k.endswith("_se")
    ]
    curves = collections.defaultdict(list)
    for r in rows:
        if r.get("init") == "random":
            curves[(r["d"], round(r["Kv"], 4), round(r["h"], 4))].append(
                (round(1.0 / r["beta"], 4), r["p_all_valid"])
            )
    t_defs = []
    for (d, Kv, h), pts in sorted(curves.items()):
        pts.sort()
        t_lin = t_log = None
        for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
            if (p0 - 0.5) * (p1 - 0.5) <= 0 and p0 != p1:
                f = (0.5 - p0) / (p1 - p0)
                t_lin = t0 + f * (t1 - t0)
                t_log = math.exp(math.log(t0) + f * (math.log(t1) - math.log(t0)))
                break
        t_defs.append({"d": d, "Kv": Kv, "h": h, "T_def_linear": t_lin, "T_def_log": t_log})

    counts_by_di = collections.Counter((r["d"], r.get("init")) for r in rows)
    return {
        "files_count": len(rows),
        "breakdown": {f"d{d}_{init}": cnt for (d, init), cnt in sorted(counts_by_di.items())},
        "paired_count": len(two_seed),
        "max_abs_z": float(max(item["max_abs_z"] for item in two_seed)) if two_seed else 0.0,
        "min_swap_rate_paired_random": float(min(item["sw_min_rand"] for item in two_seed)) if two_seed else float("nan"),
        "min_swap_rate_paired_both": float(
            min(min(item["sw_min_rand"], item["sw_min_valid"]) for item in two_seed)
        ) if two_seed else float("nan"),
        "min_swap_rate_all": float(min(sw_all)) if sw_all else float("nan"),
        "T_def": t_defs,
        "two_seed_audit": two_seed,
    }


def analyze_pillar_c(results_dir):
    ed_all = load_json(results_dir / "L2_fullspace_ed.json")
    raw_c = [load_json(f) for f in sorted(glob.glob(str(results_dir / "pillar_c" / "*.json")))]
    raw_fs_d3 = [load_json(f) for f in sorted(glob.glob(str(results_dir / "overnight" / "fs_d3" / "*.json")))]
    raw_fs_L6 = [load_json(f) for f in sorted(glob.glob(str(results_dir / "overnight" / "fs_L6" / "*.json")))]

    obs_l2 = ("E_per_face", "Cv_per_face", "Bp_mean", "Bp_ab_mean", "Qv_mean", "sign_x_mean")
    l2_rows = []
    for r in [x for x in raw_c if x["L"] == 2]:
        ed_key = "d2_Kv0.75_hp0.12" if r["d"] == 2 else "d3_Kv1.40_hm0.21"
        T_val = round(1.0 / r["beta"], 4)
        ed_row = min(ed_all[ed_key], key=lambda c: abs(c["T"] - T_val))
        if abs(ed_row["T"] - T_val) >= 1e-4:
            raise ValueError(f"Missing matching ED temperature for T={T_val}")
        pulls = {k: (r[k] - ed_row[k]) / r[k + "_se"] for k in obs_l2}
        l2_rows.append({"d": r["d"], "T": T_val, "sse": r, "ed": ed_row, "pulls": pulls})

    l4_raw = [x for x in raw_c if x["L"] == 4] + raw_fs_d3
    l4 = _audit_size_runs(l4_raw)
    l4_d2_pairs = [t for t in l4["two_seed_audit"] if t["d"] == 2]
    l4_d3_pairs = [t for t in l4["two_seed_audit"] if t["d"] == 3]

    l6 = _audit_size_runs(raw_fs_L6) if raw_fs_L6 else None

    return {
        "L2_ed_vs_sse": l2_rows,
        "L2_max_abs_z": float(max(abs(v) for row in l2_rows for v in row["pulls"].values())),
        "L4_files_count": l4["files_count"],
        "L4_breakdown": l4["breakdown"],
        "L4_paired_count": l4["paired_count"],
        "L4_d2_paired_count": len(l4_d2_pairs),
        "L4_d3_paired_count": len(l4_d3_pairs),
        "L4_max_abs_z": l4["max_abs_z"],
        "L4_d2_max_abs_z": float(max(t["max_abs_z"] for t in l4_d2_pairs)),
        "L4_d3_max_abs_z": float(max(t["max_abs_z"] for t in l4_d3_pairs)) if l4_d3_pairs else 0.0,
        "L4_min_swap_rate_paired_random": l4["min_swap_rate_paired_random"],
        "L4_min_swap_rate_paired_both": l4["min_swap_rate_paired_both"],
        "L4_min_swap_rate_all": l4["min_swap_rate_all"],
        "L4_T_def": l4["T_def"],
        "L4_two_seed_audit": l4["two_seed_audit"],
        "L6_audit": l6,
    }


def analyze_clock_ms(results_dir):
    """Audit pillar_a_clock_ms across its 12 independent chains per field."""
    ms_dir = results_dir / "pillar_a_clock_ms"
    fields = {}
    for tag, h_val in (("clock_L15_hc", -0.3025), ("clock_L15_hm050", -0.50)):
        json_files = sorted(ms_dir.glob(f"{tag}_*.json"))
        csv_files = sorted(ms_dir.glob(f"{tag}_*.csv"))
        recs = [load_json(f) for f in json_files]

        def chain_stats(subset):
            arr = np.array([r["cos6theta_w0"] for r in subset], dtype=float)
            return {
                "n_chains": len(arr),
                "mean": float(arr.mean()),
                "chain_se": float(arr.std(ddof=1) / math.sqrt(len(arr))),
                "min": float(arr.min()),
                "max": float(arr.max()),
            }

        c_with0, c_no0 = [], []
        total_rows = zero_rows = n_bin0_75 = n_bin30_75 = n_bin0_15 = n_bin30_15 = 0
        naive_sum = naive_sq = 0.0
        for cf in csv_files:
            arr = np.loadtxt(cf, delimiter=",", skiprows=1)
            if not (np.all(arr[:, 1] == 0) and np.all(arr[:, 2] == 0)):
                raise ValueError(f"Nonzero twist in {cf}")
            re, im = arr[:, 3], arr[:, 4]
            zeros = (re == 0.0) & (im == 0.0)
            theta = np.arctan2(im, re)  # atan2(0, 0) = 0 -> cos(6*0) = +1
            c6 = np.cos(6.0 * theta)
            total_rows += len(c6)
            zero_rows += int(np.sum(zeros))
            c_with0.append(float(c6.mean()))
            c_no0.append(float(c6[~zeros].mean()))
            naive_sum += float(np.sum(c6))
            naive_sq += float(np.sum(c6 * c6))

            deg = np.degrees(theta) % 60.0
            n_bin0_75 += int(np.sum((deg < 7.5) | (deg > 52.5)))
            n_bin30_75 += int(np.sum((deg >= 22.5) & (deg <= 37.5)))
            n_bin0_15 += int(np.sum((deg < 15.0) | (deg > 45.0)))
            n_bin30_15 += int(np.sum((deg >= 15.0) & (deg <= 45.0)))

        cw = np.array(c_with0, dtype=float)
        cn = np.array(c_no0, dtype=float)
        naive_mean = naive_sum / total_rows
        naive_se = math.sqrt((naive_sq / total_rows - naive_mean ** 2) / (total_rows - 1))

        fields[tag] = {
            "h": h_val,
            "L": 15,
            "beta": 30.0,
            "fixed_space": 0,
            "fixed_time": 0,
            "json_moments": {
                "all_12": chain_stats(recs),
                "slice_average_6": chain_stats([r for r in recs if r["slice"] == "average"]),
                "slice_initial_6": chain_stats([r for r in recs if r["slice"] == "initial"]),
            },
            "csv_initial_slice_histograms": {
                "n_chains": len(csv_files),
                "rows_per_chain": total_rows // len(csv_files),
                "total_rows": total_rows,
                "zero_amplitude_vectors": zero_rows,
                "cos6_with_atan2_0_0_eq_0": {
                    "mean": float(cw.mean()),
                    "chain_se": float(cw.std(ddof=1) / math.sqrt(len(cw))),
                    "min_chain": float(cw.min()),
                    "max_chain": float(cw.max()),
                },
                "cos6_nonzero_only": {
                    "mean": float(cn.mean()),
                    "chain_se": float(cn.std(ddof=1) / math.sqrt(len(cn))),
                    "min_chain": float(cn.min()),
                    "max_chain": float(cn.max()),
                },
                "naive_row_se_underestimate": float(naive_se),
                "frac_within_pm_7_5_deg": {"0_mod_60": n_bin0_75 / total_rows, "30_mod_60": n_bin30_75 / total_rows},
                "frac_within_pm_15_deg": {"0_mod_60": n_bin0_15 / total_rows, "30_mod_60": n_bin30_15 / total_rows},
            },
        }

    # Supplementary L=21 deep-field chain statistics
    l21_dir = results_dir / "pillar_a_clock_L21"
    l21_summary = {}
    if l21_dir.exists():
        by_h = collections.defaultdict(list)
        for jf in sorted(l21_dir.glob("*.json")):
            r = load_json(jf)
            by_h[round(r["h"], 4)].append(r["cos6theta_w0"])
        for h_k, vals in sorted(by_h.items()):
            arr = np.array(vals, dtype=float)
            l21_summary[f"h={h_k:+.2f}"] = {
                "n_chains": len(arr),
                "mean_cos6theta_w0": float(arr.mean()),
                "chain_se": float(arr.std(ddof=1) / math.sqrt(len(arr))) if len(arr) > 1 else float("nan"),
            }
    return {"L15_clock_ms": fields, "L21_clock": l21_summary}


def _assert_close(a, b, tol=1e-12, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a.keys()) != set(b.keys()):
            raise ValueError(f"Key mismatch at {path}: {set(a) ^ set(b)}")
        for k in a:
            _assert_close(a[k], b[k], tol, f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            raise ValueError(f"Len mismatch at {path}: {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            _assert_close(x, y, tol, f"{path}[{i}]")
    elif isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return
        if not (math.isfinite(a) and math.isfinite(b)):
            raise ValueError(f"Non-finite value mismatch at {path}: {a} vs {b}")
        if abs(a - b) > tol + tol * max(abs(a), abs(b)):
            raise ValueError(f"Mismatch at {path}: {a} vs {b}")
    else:
        if a != b:
            raise ValueError(f"Mismatch at {path}: {a!r} vs {b!r}")


def print_summary_table(xy, fm, pt, pc, clk):
    print(f"=== PILLAR A XY (d=2, w=t=0, beta=2L; {xy['ensemble']['n_raw_files']} files, L=6..30) ===")
    for f in xy["fits"]:
        if f["window"] == [-0.312, -0.296] and f["min_L"] in (6, 9, 12) and f["max_L"] == 30 and f["corr"]:
            print(
                f"  Binder L={f['min_L']}..30 corr: hc={f['hc']:.6f}({f['hc_se']:.6f}) "
                f"nu={f['nu']:.5f}({f['nu_se']:.5f}) U*={f['U4_star']:.5f}({f['U4_star_se']:.5f}) "
                f"chi2_U={f['chi2_U']:.3f}/{f['dof_U']} (p={f['p_U']:.3f})"
            )
            for tag, m in f["mag_fits"].items():
                print(
                    f"    {tag:22s}: b/nu={m['beta_over_nu']:.5f} "
                    f"(fit_se={m['fit_se']:.5f}, boot_se={m['boot_se']:.5f}) "
                    f"chi2_M={m['chi2_M']:.3f}/{m['dof_M']} (p={m['p_M']:.3f})"
                )

    print(f"\n=== PILLAR B FM (d=2,3, L=6..24, [0.104, 0.106]; {fm['n_raw_files']} files) ===")
    for dk in ("d=2", "d=3"):
        for f in fm["fits"][dk]:
            if f["max_L"] == 24 and f["correction"]:
                print(
                    f"  {dk} Binder L={f['min_L']}..24 corr: hc={f['hc']:.6f}({f['hc_se']:.6f}) "
                    f"nu={f['nu']:.5f}({f['nu_se']:.5f}) chi2_U={f['chi2_U']:.3f}/{f['dof_U']} (p={f['p_U']:.3f})"
                )
                for tag, m in f["mag_fits"].items():
                    print(
                        f"    {tag:16s}: b/nu={m['beta_over_nu']:.5f} "
                        f"(fit_se={m['fit_se']:.5f}, boot_se={m['boot_se']:.5f}) "
                        f"chi2_M={m['chi2_M']:.3f}/{m['dof_M']} (p={m['p_M']:.3f})"
                    )
    rw = fm["reweighting_identity"]
    for label, blk in (
        (f"all {rw['all_pairs_count']} pairs", rw["all_pairs_stats"]),
        (f"{rw['num_pairs_with_signal']} (P3>0.01)", rw["threshold_stats"]),
    ):
        uq = blk["uncorr_quad"]
        print(
            f"  FM Reweighting {label:14s}: uncorr rms(z_w)={uq['z_w']['rms']:.4f} max|z_w|={uq['z_w']['max_abs']:.5f} | "
            f"rms(z_t1)={uq['z_t1']['rms']:.4f} max|z_t1|={uq['z_t1']['max_abs']:.5f} | "
            f"corr_pw0 max|z_w|={blk['corr_pw0']['z_w']['max_abs']:.5f}"
        )

    print("\n=== PILLAR A PT (d=2,3, h<0, 24 pairs) ===")
    pts = pt["reweighting_summary"]
    print(
        f"  24 pairs: uncorr rms(z_w)={pts['uncorr_quad_rms_z_w']:.4f} max|z_w|={pts['uncorr_quad_max_abs_z_w']:.6f} | "
        f"corr_pw0 max|z_w|={pts['corr_pw0_max_abs_z_w']:.6f}"
    )

    print("\n=== PILLAR A CLOCK (L=15, 12 chains x 32,768 rows) ===")
    for tag, blk in clk["L15_clock_ms"].items():
        ch = blk["csv_initial_slice_histograms"]
        jm = blk["json_moments"]["all_12"]
        w0 = ch["cos6_with_atan2_0_0_eq_0"]
        nz = ch["cos6_nonzero_only"]
        print(
            f"  {tag} (zeros={ch['zero_amplitude_vectors']}): "
            f"CSV_with0={w0['mean']:+.6f}({w0['chain_se']:.6f}) CSV_nz={nz['mean']:+.6f}({nz['chain_se']:.6f}) "
            f"[naive_row_se={ch['naive_row_se_underestimate']:.6f}] | "
            f"JSON12={jm['mean']:+.6f}({jm['chain_se']:.6f})"
        )

    print("\n=== PILLAR C FULL-SPACE ===")
    print(
        f"  L=2 max|z|={pc['L2_max_abs_z']:.6f} | L=4 ({pc['L4_files_count']} files: "
        f"{pc['L4_d2_paired_count']} d=2 + {pc['L4_d3_paired_count']} d=3 pairs) "
        f"max|z|={pc['L4_max_abs_z']:.6f} (d=3 max|z|={pc['L4_d3_max_abs_z']:.3f}) | "
        f"min_sw_all={pc['L4_min_swap_rate_all']:.4f}"
    )
    if pc.get("L6_audit"):
        l6 = pc["L6_audit"]
        print(
            f"  L=6 (3^108 states; {l6['files_count']} files, {l6['paired_count']} d=2 pairs) "
            f"max|z|={l6['max_abs_z']:.3f} | min_sw_all={l6['min_swap_rate_all']:.4f} | "
            f"T_def={l6['T_def'][0]['T_def_linear']:.4f}"
        )


def main():
    parser = argparse.ArgumentParser(description="Recompute and verify all TY SSE statistical summaries.")
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    parser.add_argument("--write", action="store_true", help="Write updated summary JSONs to results directory.")
    parser.add_argument("--verify", action="store_true", help="Verify exact reproduction against saved summary JSONs.")
    args = parser.parse_args()

    rdir = args.results_dir
    xy = analyze_pillar_a_xy(rdir)
    fm = analyze_pillar_b(rdir)
    pt = analyze_pillar_a_pt(rdir)
    pc = analyze_pillar_c(rdir)
    clk = analyze_clock_ms(rdir)

    targets = {
        rdir / "pillar_a_xy_summary.json": xy,
        rdir / "pillar_b_summary.json": fm,
        rdir / "pillar_a_pt_summary.json": pt,
        rdir / "pillar_c_summary.json": pc,
        rdir / "pillar_a_clock_ms_summary.json": clk,
    }

    if args.write:
        for path, payload in targets.items():
            save_json(path, payload)
        print(f"Updated {len(targets)} summary JSONs in {rdir}/")

    if args.verify:
        for path, payload in targets.items():
            if not path.exists():
                raise FileNotFoundError(f"Missing summary file for verification: {path}")
            disk = load_json(path)
            _assert_close(payload, disk, tol=1e-7, path=path.name)
        print("VERIFICATION PASSED: All 5 summary JSONs match raw-data recomputation within 1e-7.")

    print_summary_table(xy, fm, pt, pc, clk)


if __name__ == "__main__":
    main()
