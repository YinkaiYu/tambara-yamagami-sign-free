"""Regenerate cluster benchmark tables from independent SeedSequence streams."""

import argparse
import csv
import io
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE / ".work"
RESULTS = HERE / "results"
FIELDS = (
    "energy_per_face",
    "z_edge",
    "B",
    "Cv_per_face",
    "m2",
    "U4",
    "chi",
    "m2_a0",
    "U4_a0",
    "chi_a0",
    "p_winding",
    "p_temporal",
    "winding_change",
)


def statistics(raw, L, beta, h):
    n, n2, nb, ns, m2, m4, integ2, p, m20, m40, integ20, t, changes, _ = raw.T
    N = L**2
    return np.array(
        [
            3 * h - n / (beta * N),
            nb / (3 * beta * h * N) - 1 if h else np.zeros_like(nb),
            ns / (beta * N),
            (n2 - n * n - n) / N,
            m2,
            1 - m4 / (3 * m2 * m2),
            beta * N * integ2,
            m20 / p,
            1 - m40 * p / (3 * m20 * m20),
            beta * N * integ20 / p,
            1 - p,
            t,
            changes,
        ]
    ).T


def sample(args):
    L, beta, h, rep, bins = args
    seed = int(
        np.random.SeedSequence(
            [20261206, L, beta, round(h * 1e6), rep] + ([bins] if bins != 48 else [])
        ).generate_state(1, dtype=np.uint64)[0]
    )
    cmd = [str(WORK / "cluster.exe"), L, beta, h, seed, 768, bins, 128]
    out = subprocess.check_output(list(map(str, cmd)), text=True)
    return np.loadtxt(io.StringIO(out))


def summarize_point(p, raw, reps):
    # Each delete-one group comprises 128 consecutive measurements.
    av = raw.mean(axis=0)
    deletes = statistics((len(raw) * av - raw) / (len(raw) - 1), *p)
    vals = len(raw) * statistics(av, *p) - (len(raw) - 1) * deletes.mean(axis=0)
    err = deletes.std(axis=0, ddof=0) * np.sqrt(len(raw) - 1)
    row = dict(
        zip(("L", "beta", "h"), p),
        chains=reps,
        warm_per_chain=768,
        bins=len(raw),
        sweeps_per_bin=128,
        mean_sign=1,
    )
    for k, v, e in zip(FIELDS, vals, err):
        row[k] = v
        row[k + "_se"] = e
    return row


def main():
    WORK.mkdir(exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++11",
            str(HERE / "cluster.cpp"),
            "-o",
            str(WORK / "cluster.exe"),
        ],
        check=True,
    )
    points = [
        (L, 2 * L, h)
        for L in [6, 8, 12, 16]
        for h in [0.092, 0.102, 0.104, 0.105, 0.106, 0.108, 0.120]
    ]
    points += [(L, 4 * L, 0.105) for L in [6, 8, 12, 16]] + [
        (2, 4, 0.105),
        (2, 8, 0.12),
    ]
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "run",
        choices=["cluster", "temperature", "scaling", "heat_capacity", "saturation"],
        default="cluster",
        nargs="?",
    )
    run = parser.parse_args().run
    bins = 48
    if run == "temperature":
        points = [(L, r * L, 0.105) for L in (6, 8, 12, 16) for r in (8, 16)]
        points += [
            (6, 192, 0.105),
            (6, 384, 0.105),
            (8, 256, 0.105),
            (6, 24, 0.092),
            (6, 48, 0.092),
            (6, 24, 0.12),
            (6, 48, 0.12),
        ]
    elif run == "saturation":
        points = [
            (L, r * L, 0.105)
            for L in (8, 12, 16)
            for r in (32, 64)
            if (L, r) != (8, 32)
        ]
        bins = 16
    elif run == "heat_capacity":
        points = [(L, b, 0.105) for L in (6, 8, 12, 16) for b in (2, 4, 8)]
    elif run == "scaling":
        points = [
            (L, 2 * L, h)
            for L in (6, 8, 12, 16)
            for h in (0.104, 0.1045, 0.105, 0.1055, 0.106)
        ]
        bins = 320
    # Start the most expensive points first.
    points.sort(key=lambda p: -(p[0] ** 2) * p[1])
    reps = 4
    with ThreadPoolExecutor(max_workers=7) as pool:
        jobs = {
            p: [pool.submit(sample, (*p, r, bins)) for r in range(reps)] for p in points
        }
        rows = []
        for p, futures in jobs.items():
            raw = np.concatenate([f.result() for f in futures])
            row = summarize_point(p, raw, reps)
            rows.append(row)
            np.savez_compressed(WORK / (run + "_bins_%d_%d_%.4f.npz" % p), bins=raw)
            print(p, flush=True)
    rows.sort(key=lambda r: (r["L"], r["beta"], r["h"]))
    with (RESULTS / (run + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
