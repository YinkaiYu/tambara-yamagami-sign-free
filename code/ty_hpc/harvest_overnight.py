"""Harvest and analyze overnight HPC production runs (`yyk_ov_*`) from the remote cluster.

Usage (from repository root):
    python code/ty_hpc/harvest_overnight.py --host iopcas --jobs 2044511,2044512,2044513,2044514
    python code/ty_hpc/harvest_overnight.py --check-only --jobs 2044511,2044512,2044513,2044514
    python code/ty_hpc/harvest_overnight.py --analyze-only

Note: Contains internal host defaults for Yin-Kai Yu's group cluster; exclude from public release branches if needed.
"""

import argparse
import glob
import json
import math
import subprocess
from collections import defaultdict
from pathlib import Path


DEFAULT_REMOTE_BASE = "/home/zxli_1/yyk2026/2612_Levin-Wen/runs_overnight"
DEFAULT_LOCAL_BASE = Path("code/ty_hpc/results/overnight")
ARRAYS = ("xy30", "fm24", "fs_d3", "fs_L6")
EXPECTED_COUNTS = {"xy30": 60, "fm24": 80, "fs_d3": 30, "fs_L6": 8}


def run_ssh(host, cmd):
    return subprocess.check_output(["ssh", host, cmd], text=True)


def check_remote(host, remote_base, jobs):
    job_filter = f"-j {jobs}" if jobs else ""
    cmd = (
        f"squeue -u $USER | grep yyk_ov_ || echo 'NO_ACTIVE_OV_JOBS'; "
        + (f"echo '---sacct---'; sacct {job_filter} --format=JobID%14,JobName%12,State%12,Elapsed -n | head -n 40; " if jobs else "")
        + "echo '---counts---'; "
        + "; ".join(f"echo -n '{name}: '; ls -1 {remote_base}/{name}/*.json 2>/dev/null | wc -l" for name in ARRAYS)
    )
    print(run_ssh(host, cmd))


def pull_results(host, remote_base, local_base):
    local_base.mkdir(parents=True, exist_ok=True)
    for name in ARRAYS:
        dst = local_base / name
        dst.mkdir(parents=True, exist_ok=True)
        remote_list = [
            Path(line.strip()).name
            for line in run_ssh(host, f"ls -1 {remote_base}/{name}/*.json 2>/dev/null").splitlines()
            if line.strip()
        ]
        exp = EXPECTED_COUNTS[name]
        if len(remote_list) != exp:
            raise RuntimeError(f"Expected {exp} remote JSON files in {name}, found {len(remote_list)}")
        print(f"Pulling {name}: {len(remote_list)} JSON files...")
        subprocess.run(["scp", "-q", f"{host}:{remote_base}/{name}/*.json", str(dst)], check=True)
        local_list = sorted(p.name for p in dst.glob("*.json"))
        if set(local_list) != set(remote_list) or len(local_list) != exp:
            raise RuntimeError(
                f"Inventory mismatch in {dst}: expected {exp} matching remote files, "
                f"missing={sorted(set(remote_list) - set(local_list))}, extra={sorted(set(local_list) - set(remote_list))}"
            )
        print(f"  Local {dst}: {len(local_list)} verified files")


def pool_records(recs, key):
    import numpy as np
    vals = np.array([r[key] for r in recs], dtype=float)
    ses = np.array([max(r[key + "_se"], 1e-12) for r in recs], dtype=float)
    if len(recs) == 1:
        return float(vals[0]), float(ses[0])
    se_within = math.sqrt(float(np.sum(ses ** 2))) / len(recs)
    w = 1.0 / (ses ** 2)
    mu_ivw = float(np.sum(w * vals) / np.sum(w))
    chi2 = float(np.sum(((vals - mu_ivw) / ses) ** 2))
    birge = math.sqrt(max(1.0, chi2 / (len(recs) - 1)))
    mu_eq = float(np.mean(vals))
    se_b = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    return mu_eq, max(se_within * birge, se_b, se_within)


def summarize_xy30(local_base):
    import numpy as np
    from scipy.optimize import curve_fit
    base_files = sorted(glob.glob("code/ty_hpc/results/pillar_a_xy/*.json")) + sorted(
        glob.glob("code/ty_hpc/results/pillar_a_xy_ext/*.json")
    )
    ov_files = sorted((local_base / "xy30").glob("*.json"))
    print(f"\n=== Overnight Pillar A XY (L=27, 30): {len(ov_files)} new files (+ {len(base_files)} existing) ===")
    if not ov_files:
        return None
    groups = defaultdict(list)
    for p in base_files + [str(x) for x in ov_files]:
        r = json.loads(Path(p).read_text(encoding="utf-8"))
        if r.get("d", 2) == 2 and r.get("fixed_space", 0) == 0 and r.get("fixed_time", 0) == 0:
            groups[(r["L"], round(r["h"], 5))].append(r)

    pooled = []
    for (L, h), recs in sorted(groups.items()):
        u4, u4_se = pool_records(recs, "U4_clock_w0")
        mk2, mk2_se = pool_records(recs, "mK2_w0")
        c6, c6_se = pool_records(recs, "cos6theta_w0")
        pooled.append({"L": L, "h": h, "n": len(recs), "U4": u4, "U4_se": u4_se, "mK2": mk2, "mK2_se": mk2_se, "cos6": c6})
        if L >= 24 and -0.313 <= h <= -0.295:
            print(f"  L={L:2d} h={h:7.4f} (n={len(recs)}): U4={u4:.4f}({u4_se:.4f}) mK2={mk2:.5f}({mk2_se:.5f}) cos6={c6:+.4f}")

    # Refit L=6..30 and L=9..30 on [-0.312, -0.296]
    omega = 0.789
    fits = []
    for minL in (6, 9, 12):
        for corr in (True, False):
            sub = [p for p in pooled if minL <= p["L"] <= 30 and -0.312 <= p["h"] <= -0.296]
            if len({p["L"] for p in sub}) < (4 if corr else 3):
                continue
            hs = np.array([p["h"] for p in sub])
            Ls = np.array([p["L"] for p in sub], dtype=float)
            ys = np.array([p["U4"] for p in sub])
            ses = np.array([p["U4_se"] for p in sub])

            def mod(hl, hc, nu, c0, c1, c2, *b):
                x = 10.0 * (hl[0] - hc) * (hl[1] / 12.0) ** (1.0 / nu)
                v = c0 + c1 * x + c2 * x * x
                return v + b[0] * (hl[1] / 12.0) ** (-omega) if corr else v

            p0 = [-0.3025, 0.67, 0.25, -2.5, 0.0] + ([0.05] if corr else [])
            par, cov = curve_fit(mod, (hs, Ls), ys, sigma=ses, absolute_sigma=True, p0=p0, maxfev=15000)
            err = np.sqrt(np.diag(cov))
            res = (mod((hs, Ls), *par) - ys) / ses
            chi2, dof = float(res @ res), len(ys) - len(par)
            print(f"  Fit L={minL}..30 corr={str(corr):5s}: hc={par[0]:.5f}({err[0]:.5f}) nu={par[1]:.4f}({err[1]:.4f}) chi2/dof={chi2:.2f}/{dof}")
            fits.append({"min_L": minL, "max_L": 30, "corr": corr, "hc": float(par[0]), "hc_se": float(err[0]), "nu": float(par[1]), "nu_se": float(err[1]), "chi2": chi2, "dof": dof})
    return {"pooled_L27_30": [p for p in pooled if p["L"] >= 27], "fits": fits}


def summarize_fm24(local_base):
    import numpy as np
    from scipy.optimize import curve_fit
    base_files = sorted(glob.glob("code/ty_hpc/results/pillar_b/*.json"))
    ov_files = sorted((local_base / "fm24").glob("*.json"))
    print(f"\n=== Overnight Pillar B FM (L=21, 24; d=2,3): {len(ov_files)} new files (+ {len(base_files)} existing) ===")
    if not ov_files:
        return None
    groups = defaultdict(list)
    for p in base_files + [str(x) for x in ov_files]:
        r = json.loads(Path(p).read_text(encoding="utf-8"))
        groups[(r["d"], r["L"], round(r["h"], 5))].append(r)

    fits = {}
    for d in (2, 3):
        d_fits = []
        pooled = []
        for (dd, L, h), recs in sorted(groups.items()):
            if dd != d:
                continue
            u4, u4_se = pool_records(recs, "U4_FM_w0")
            m2, m2_se = pool_records(recs, "M2_w0")
            pooled.append({"L": L, "h": h, "n": len(recs), "U4": u4, "U4_se": u4_se, "M2": m2, "M2_se": m2_se})
            if L >= 21:
                print(f"  d={d} L={L:2d} h={h:.4f} (n={len(recs)}): U4={u4:.4f}({u4_se:.4f}) M2={m2:.5f}({m2_se:.5f})")

        for minL in (6, 9, 12):
            for corr in (True, False):
                sub = [p for p in pooled if p["L"] >= minL and 0.1040 <= p["h"] <= 0.1060]
                if len({p["L"] for p in sub}) < (4 if corr else 3):
                    continue
                hs = np.array([p["h"] for p in sub])
                Ls = np.array([p["L"] for p in sub], dtype=float)
                ys = np.array([p["U4"] for p in sub])
                ses = np.array([p["U4_se"] for p in sub])

                def mod(hl, hc, nu, c0, c1, c2, *b):
                    x = 100.0 * (hl[0] - hc) * (hl[1] / 12.0) ** (1.0 / nu)
                    v = c0 + c1 * x + c2 * x * x
                    return v + b[0] * (hl[1] / 12.0) ** (-0.83) if corr else v

                p0 = [0.1048, 0.63, 0.34, 0.6, 0.0] + ([0.0] if corr else [])
                par, cov = curve_fit(mod, (hs, Ls), ys, sigma=ses, absolute_sigma=True, p0=p0, maxfev=15000)
                err = np.sqrt(np.diag(cov))
                res = (mod((hs, Ls), *par) - ys) / ses
                chi2, dof = float(res @ res), len(ys) - len(par)
                print(f"  d={d} Fit L={minL}..24 corr={str(corr):5s}: hc={par[0]:.5f}({err[0]:.5f}) nu={par[1]:.4f}({err[1]:.4f}) chi2/dof={chi2:.2f}/{dof}")
                d_fits.append({"min_L": minL, "corr": corr, "hc": float(par[0]), "hc_se": float(err[0]), "nu": float(par[1]), "nu_se": float(err[1]), "chi2": chi2, "dof": dof})
        fits[f"d={d}"] = d_fits
    return fits


def summarize_fullspace(name, local_base):
    files = sorted((local_base / name).glob("*.json"))
    print(f"\n=== Overnight Full-Space ({name}): {len(files)} files ===")
    if not files:
        return None
    groups = defaultdict(dict)
    rows = []
    for p in files:
        r = json.loads(p.read_text(encoding="utf-8"))
        rows.append(r)
        key = (r["L"], r["d"], round(r["Kv"], 2), round(r["h"], 2), round(1.0 / r["beta"], 3))
        groups[key][r.get("init", "unknown")] = r
        sw = [v for k, v in r.items() if k.startswith("pt_swap_rate_") and not k.endswith("_se")]
        sw_min = min(sw) if sw else float("nan")
        print(
            f"  L={r['L']} d={r['d']} Kv={r['Kv']:.1f} h={r['h']:+.2f} T={1/r['beta']:.2f} ({r.get('init','?'):6s}) | "
            f"sw_min={sw_min:.3f} 1-Qv={1-r['Qv_mean']:.5f} Cv={r['Cv_per_face']:.3f}({r['Cv_per_face_se']:.3f}) "
            f"p_val={r['p_all_valid']:.4f} sign={r['sign']:.4f}"
        )

    obs = ("E_per_face", "Cv_per_face", "Qv_mean", "p_all_valid", "Bp_mean", "sign_x_mean")
    audits = []
    for key, dm in sorted(groups.items()):
        if "random" in dm and "valid" in dm:
            a, b = dm["random"], dm["valid"]
            pulls = {ok: (a[ok] - b[ok]) / math.hypot(a[ok + "_se"], b[ok + "_se"]) for ok in obs}
            mz = max(abs(v) for v in pulls.values())
            print(f"  2-seed check {key}: max |z| = {mz:.2f} | " + " ".join(f"{k[:4]}={pulls[k]:+.2f}s" for k in obs))
            audits.append({"key": list(key), "max_abs_z": mz, "pulls": pulls})
    return {"count": len(files), "two_seed_audits": audits}


def main():
    parser = argparse.ArgumentParser(description="Harvest and analyze overnight TY HPC runs.")
    parser.add_argument("--host", default="iopcas", help="SSH host alias for cluster.")
    parser.add_argument("--remote-base", default=DEFAULT_REMOTE_BASE, help="Remote overnight directory.")
    parser.add_argument("--local-base", type=Path, default=DEFAULT_LOCAL_BASE, help="Local destination directory.")
    parser.add_argument("--jobs", default="", help="Comma-separated SLURM Job IDs to inspect.")
    parser.add_argument("--check-only", action="store_true", help="Only print remote SLURM queue/counts without pulling or writing local files.")
    parser.add_argument("--analyze-only", action="store_true", help="Skip SSH/SCP and summarize local files.")
    args = parser.parse_args()

    if args.check_only:
        check_remote(args.host, args.remote_base, args.jobs)
        return

    if not args.analyze_only:
        check_remote(args.host, args.remote_base, args.jobs)
        pull_results(args.host, args.remote_base, args.local_base)

    summary = {
        "xy30": summarize_xy30(args.local_base),
        "fm24": summarize_fm24(args.local_base),
        "fs_d3": summarize_fullspace("fs_d3", args.local_base),
        "fs_L6": summarize_fullspace("fs_L6", args.local_base),
    }
    out = args.local_base / "overnight_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
