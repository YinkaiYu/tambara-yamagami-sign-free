"""Parallel benchmark & production 3D SSE runner for Model 2 (H_0^(2)) across
the 3D confinement transition (GSD=8 -> 1 into 3-fermion Walker-Wang).
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from .sse_driver import run_lattice3d_sse

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def _run_job(args: Tuple[str, int, float, float, float, float, float, Sequence[float], int, int, int, int, Path, int]):
    name, L, beta, h2, lam2, J, g, grid, therm, meas, nbins, seed, out_csv, init_mode = args
    t0 = time.perf_counter()
    rows = run_lattice3d_sse(L, beta, h2, lam2, J, g, grid, therm, meas, nbins, seed, out_csv, init_mode)
    return name, time.perf_counter() - t0, rows


def run_calibration() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pg_grid = [0.0, 0.4, 0.7, 0.85, 0.92, 0.96, 0.98, 0.99, 1.00, 1.01, 1.02, 1.04, 1.08, 1.15, 1.30]
    cp_grid = [0.0, 0.3, 0.5, 0.65, 0.72, 0.75, 0.77, 0.79, 0.81, 0.83, 0.86, 0.90, 0.96, 1.05, 1.20]
    cdir = RESULTS_DIR / "calib"
    cdir.mkdir(parents=True, exist_ok=True)

    tasks = [
        ("pg_L4_m0", 4, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid, 8000, 40000, 20, 101, cdir / "pg_L4_m0.csv", 0),
        ("pg_L4_m1", 4, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid, 8000, 40000, 20, 102, cdir / "pg_L4_m1.csv", 1),
        ("l2_0.0_L4", 4, 2.0, 1.0, 0.0, 0.2, 0.2, cp_grid, 8000, 40000, 20, 103, cdir / "l2_0.0_L4.csv", 2),
        ("l2_0.1_L4", 4, 2.0, 1.0, 0.1, 0.2, 0.2, cp_grid, 8000, 40000, 20, 104, cdir / "l2_0.1_L4.csv", 2),
        ("l2_0.5_L4", 4, 2.0, 1.0, 0.5, 0.2, 0.2, cp_grid, 8000, 40000, 20, 105, cdir / "l2_0.5_L4.csv", 2),
    ]
    with ThreadPoolExecutor(max_workers=5) as ex:
        results = list(ex.map(_run_job, tasks))
    for name, dt, rows in results:
        print(f"\n=== {name} (dt={dt:.1f}s, pt_acc={rows[0]['pt_acc']:.3f}) ===")
        for r in rows:
            print(
                f"  lam1={r['lam1']:.2f}: CV={r['CV_per_site']:.3f}+-{r['CV_err']:.3f} "
                f"Z1={r['Z1']:.4f} Bp={r['Bp']:.4f} chiB={r['chiB']:.2f} chiZ={r['chiZ']:.2f} "
                f"Mt={r['M_torus']:.3f} M2x2={r['M2x2']:.4f}"
            )


def run_production() -> None:
    """Large-scale unbiased 3D SSE production suite on L = 4, 6, 8, 10:
      (b)  Pure-gauge limit: h2=1.0, J=0.0, g=0.0, lam2=0.0 (exact self-dual lambda_{1,c}=1.0)
      (a1) Coupled 1-form-preserving: h2=1.0, J=0.2, g=0.2, lam2=0.0
      (a2) Coupled non-integrable 1-form-breaking: h2=1.0, J=0.2, g=0.2, lam2=0.1
      (a3) Strong 1-form-breaking comparison: h2=1.0, J=0.2, g=0.2, lam2=0.5 (L=4,6)
      plus temperature-sweep C_V(T)/L^3 check on L=4,6 at beta=0.7..4.0.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    pg_grid_4 = [0.0, 0.4, 0.7, 0.85, 0.92, 0.96, 0.98, 0.99, 1.00, 1.01, 1.02, 1.04, 1.08, 1.15, 1.30]
    pg_grid_6 = [0.0, 0.4, 0.7, 0.85, 0.92, 0.96, 0.975, 0.985, 0.992, 0.998, 1.004, 1.012, 1.025, 1.05, 1.10, 1.25]
    pg_grid_8 = [0.85, 0.91, 0.95, 0.97, 0.985, 0.992, 0.997, 1.002, 1.008, 1.015, 1.03, 1.06, 1.12]
    pg_grid_10 = [0.90, 0.95, 0.975, 0.988, 0.995, 1.000, 1.005, 1.012, 1.025, 1.05, 1.10]

    cp_grid_4 = [0.0, 0.3, 0.55, 0.70, 0.75, 0.77, 0.785, 0.80, 0.815, 0.83, 0.85, 0.89, 0.96, 1.08, 1.25]
    cp_grid_6 = [0.0, 0.3, 0.55, 0.68, 0.74, 0.77, 0.785, 0.795, 0.805, 0.815, 0.83, 0.86, 0.92, 1.02, 1.18]
    cp_grid_8 = [0.65, 0.72, 0.76, 0.78, 0.79, 0.80, 0.808, 0.816, 0.825, 0.84, 0.87, 0.92, 1.00]
    cp_grid_10 = [0.70, 0.76, 0.785, 0.795, 0.805, 0.815, 0.83, 0.86, 0.92]

    tasks = [
        # (b) Pure gauge across L = 4, 6, 8, 10 at beta = 2.0
        ("pg_L4_b2", 4, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid_4, 10000, 60000, 25, 2001, RESULTS_DIR / "pg_L4_b2.csv", 2),
        ("pg_L6_b2", 6, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid_6, 6000, 22000, 20, 2002, RESULTS_DIR / "pg_L6_b2.csv", 2),
        ("pg_L8_b2", 8, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid_8, 3500, 10000, 16, 2003, RESULTS_DIR / "pg_L8_b2.csv", 2),
        ("pg_L10_b2", 10, 2.0, 1.0, 0.0, 0.0, 0.0, pg_grid_10, 2500, 6000, 12, 2004, RESULTS_DIR / "pg_L10_b2.csv", 2),

        # (a1) Coupled lam2=0, J=0.2, g=0.2 across L = 4, 6, 8 at beta = 2.0
        ("cp0_L4_b2", 4, 2.0, 1.0, 0.0, 0.2, 0.2, cp_grid_4, 10000, 60000, 25, 2101, RESULTS_DIR / "cp0_L4_b2.csv", 2),
        ("cp0_L6_b2", 6, 2.0, 1.0, 0.0, 0.2, 0.2, cp_grid_6, 6000, 22000, 20, 2102, RESULTS_DIR / "cp0_L6_b2.csv", 2),
        ("cp0_L8_b2", 8, 2.0, 1.0, 0.0, 0.2, 0.2, cp_grid_8, 3500, 10000, 16, 2103, RESULTS_DIR / "cp0_L8_b2.csv", 2),

        # (a2) Coupled non-integrable lam2=0.1, J=0.2, g=0.2 across L = 4, 6, 8, 10 at beta = 2.0
        ("cp1_L4_b2", 4, 2.0, 1.0, 0.1, 0.2, 0.2, cp_grid_4, 10000, 60000, 25, 2201, RESULTS_DIR / "cp1_L4_b2.csv", 2),
        ("cp1_L6_b2", 6, 2.0, 1.0, 0.1, 0.2, 0.2, cp_grid_6, 6000, 22000, 20, 2202, RESULTS_DIR / "cp1_L6_b2.csv", 2),
        ("cp1_L8_b2", 8, 2.0, 1.0, 0.1, 0.2, 0.2, cp_grid_8, 3500, 10000, 16, 2203, RESULTS_DIR / "cp1_L8_b2.csv", 2),
        ("cp1_L10_b2", 10, 2.0, 1.0, 0.1, 0.2, 0.2, cp_grid_10, 2500, 5000, 10, 2204, RESULTS_DIR / "cp1_L10_b2.csv", 2),

        # (a3) Strong 1-form breaking lam2=0.5, J=0.2, g=0.2 on L = 4, 6
        ("cp5_L4_b2", 4, 2.0, 1.0, 0.5, 0.2, 0.2, [0.0, 0.4, 0.7, 0.85, 0.92, 0.96, 0.99, 1.02, 1.05, 1.10, 1.20], 8000, 40000, 20, 2301, RESULTS_DIR / "cp5_L4_b2.csv", 2),
        ("cp5_L6_b2", 6, 2.0, 1.0, 0.5, 0.2, 0.2, [0.70, 0.85, 0.92, 0.96, 0.985, 1.005, 1.03, 1.07, 1.15], 5000, 16000, 16, 2302, RESULTS_DIR / "cp5_L6_b2.csv", 2),

        # Low-T check at beta = 3.0 on L = 4 for coupled lam2 = 0.1 (hysteresis bracket check m0 vs m1 -> m2)
        ("cp1_L4_b3", 4, 3.0, 1.0, 0.1, 0.2, 0.2, [0.55, 0.70, 0.75, 0.77, 0.785, 0.80, 0.815, 0.83, 0.86, 0.94], 8000, 30000, 20, 2401, RESULTS_DIR / "cp1_L4_b3.csv", 2),
    ]

    t_all = time.perf_counter()
    with ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(_run_job, tasks))

    summary: Dict[str, Dict] = {}
    for name, dt, rows in results:
        print(f"Finished {name} in {dt:.1f}s (pt_acc={rows[0]['pt_acc']:.3f})", flush=True)
        for r in rows:
            m11, m12, m21, m22 = r["M1x1"], r["M1x2"], r["M2x1"], r["M2x2"]
            if m11 > 0 and m12 > 0 and m21 > 0 and m22 > 0:
                r["creutz2"] = -math.log((m22 * m11) / (m21 * m12))
            else:
                r["creutz2"] = float("nan")
            if r["L"] >= 3:
                m22, m23, m32, m33 = r["M2x2"], r["M2x3"], r["M3x2"], r["M3x3"]
                if m22 > 0 and m23 > 0 and m32 > 0 and m33 > 0:
                    r["creutz3"] = -math.log((m33 * m22) / (m32 * m23))
                else:
                    r["creutz3"] = float("nan")
        summary[name] = {
            "runtime_s": round(dt, 2),
            "pt_acc": rows[0]["pt_acc"],
            "rows": rows,
        }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"ALL PRODUCTION RUNS COMPLETE in {time.perf_counter() - t_all:.1f}s")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["calib", "prod"], required=True)
    args = parser.parse_args()
    if args.phase == "calib":
        run_calibration()
    else:
        run_production()


if __name__ == "__main__":
    main()
