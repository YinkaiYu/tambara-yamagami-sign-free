"""Reproduce independent full-space ED and full-trace Ising SSE benchmarks."""

import json
from pathlib import Path
import numpy as np
from .microscopic import TY
from .thermal import Space, reduced_blocks, thermal, positive_trace
from .full_sse import full_sampler, summarize_bins

RESULTS = Path(__file__).resolve().parent / "results"
POINTS = [(0.7, 0.21, 0.75), (1.4, 0.11, 1.4), (2.1, 0.12, 1.4)]


def main():
    s = Space(TY(2, 1), 2, 2)
    fibers, w = s.fibers()
    b = reduced_blocks(s, fibers, w)
    rows = []
    for j, (beta, h, K) in enumerate(POINTS):
        e = thermal(s.spectrum(h, K), beta, s)
        valid = thermal(s.spectrum(h, K, admissible=True), beta, s)
        positive = positive_trace(s, b, beta, h, K)
        row = dict(beta=beta, h=h, K=K, full=e, admissible=valid, positive_Z=positive)
        groups = []
        allowed = {
            key: m for key, m in fibers.items() if key[0] == (1 << (2 * s.np)) - 1
        }
        valid_blocks = reduced_blocks(s, allowed, w)
        row["admissible_positive_Z"] = positive_trace(s, valid_blocks, beta, h, K)
        for name, bins, seed in [
            ("pilot", 128, [20261206, 1, j]),
            ("production", 1024, [20261206, 2, j]),
        ]:
            result, raw = full_sampler(
                s,
                fibers,
                w,
                beta,
                h,
                K,
                np.random.SeedSequence(seed),
                bins=bins,
                return_bins=True,
            )
            groups.append(raw)
            result["pull"] = {
                k: (result[k] - e[k]) / result[k + "_se"] for k in ["E", "z", "B", "Cv"]
            }
            row[name] = dict(seed=seed, **result)
            print(name, j, result["pull"], flush=True)
        pooled = summarize_bins(np.concatenate(groups), beta)
        pooled["pull"] = {
            k: (pooled[k] - e[k]) / pooled[k + "_se"] for k in ["E", "z", "B", "Cv"]
        }
        row["pooled"] = dict(
            **pooled, bins=sum(map(len, groups)), bin_size=4096, sign=1
        )
        print("pooled", j, pooled["pull"], flush=True)
        rows.append(row)
    (RESULTS / "full_trace.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
