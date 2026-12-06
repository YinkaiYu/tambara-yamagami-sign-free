"""Resolve exponentially small spatial winding probabilities by free-energy ratios."""

import csv
from concurrent.futures import ThreadPoolExecutor
import subprocess

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

from .large import HERE, RESULTS, WORK


def orders(args):
    L, h, a, rep = args
    seed = np.random.SeedSequence(
        [20261206, 8, L, round(1e6 * h), a, rep]
    ).generate_state(1, dtype=np.uint64)[0]
    cmd = [WORK / "sector.exe", L, 2 * L, h, seed, 768, 32, 128, a]
    out = subprocess.check_output(list(map(str, cmd)), text=True)
    return np.fromstring(out, dtype=int, sep=" ").reshape(32, 128)


def main():
    WORK.mkdir(exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++11",
            str(HERE / "cluster.cpp"),
            "-o",
            str(WORK / "sector.exe"),
        ],
        check=True,
    )
    hs = np.array([0.106, 0.108, 0.110, 0.112, 0.114, 0.116, 0.118, 0.120])
    anchor = {
        int(r["L"]): r
        for r in csv.DictReader((RESULTS / "cluster.csv").open())
        if float(r["h"]) == hs[0] and int(r["beta"]) == 2 * int(r["L"])
    }
    result = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for L in (12, 16):
            jobs = {
                (a, j): [pool.submit(orders, (L, h, a, r)) for r in range(4)]
                for a in (0, 1)
                for j, h in enumerate(hs)
            }
            samples = {
                k: np.concatenate([f.result() for f in fs]) for k, fs in jobs.items()
            }
            p = float(anchor[L]["p_winding"])
            logratio = logit(p)
            err0 = float(anchor[L]["p_winding_se"]) / (p * (1 - p))
            terms = {k: np.zeros(len(v)) for k, v in samples.items()}
            for j in range(len(hs) - 1):
                r = np.log(hs[j + 1] / hs[j])
                overlap = []
                for a in (0, 1):
                    low = r * samples[a, j]
                    high = r * samples[a, j + 1]

                    def balance(x):
                        return expit(low - x).mean() - expit(x - high).mean()

                    df = brentq(
                        balance,
                        min(low.min(), high.min()) - 10,
                        max(low.max(), high.max()) + 10,
                    )
                    f, g = expit(low - df), expit(df - high)
                    derivative = (f * (1 - f)).mean() + (g * (1 - g)).mean()
                    sign = 2 * a - 1
                    logratio += sign * df
                    overlap.append(f.mean())
                    terms[a, j] += sign * f.mean(axis=1) / derivative
                    terms[a, j + 1] -= sign * g.mean(axis=1) / derivative
                se = np.sqrt(
                    err0**2 + sum(np.var(v, ddof=1) / len(v) for v in terms.values())
                )
                p = expit(logratio)
                result.append(
                    dict(
                        L=L,
                        beta=2 * L,
                        h=hs[j + 1],
                        anchor_h=hs[0],
                        log_odds=logratio,
                        log_odds_se=se,
                        p_winding=p,
                        p_winding_se=p * (1 - p) * se,
                        overlap_a0=overlap[0],
                        overlap_a1=overlap[1],
                        samples_per_sector_point=samples[0, 0].size,
                    )
                )
            print(L, result[-1], flush=True)
    with (RESULTS / "rare_winding.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=result[0])
        w.writeheader()
        w.writerows(result)


if __name__ == "__main__":
    main()
