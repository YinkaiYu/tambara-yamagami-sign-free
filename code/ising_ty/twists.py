"""Record all eight spacetime twists in independent critical-point trajectories."""

import csv
import io
import subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from .large import HERE, WORK, RESULTS


def simulate(args):
    L, r = args
    seed = np.random.SeedSequence([20261206, 12, L, r]).generate_state(
        1, dtype=np.uint64
    )[0]
    cmd = [WORK / "twists.exe", L, 2 * L, 0.105, seed, 768, 48, 128, -1]
    return (
        np.loadtxt(io.StringIO(subprocess.check_output(list(map(str, cmd)), text=True)))
        / 128
    )


def main():
    WORK.mkdir(exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++11",
            str(HERE / "cluster.cpp"),
            "-o",
            str(WORK / "twists.exe"),
        ],
        check=True,
    )
    rows = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for L in (6, 8, 12, 16):
            raw = np.concatenate(list(pool.map(simulate, [(L, i) for i in range(4)])))
            assert np.all(raw.sum(axis=1) == 1)
            for t in range(8):
                rows.append(
                    dict(
                        L=L,
                        beta=2 * L,
                        h=0.105,
                        ax=t & 1,
                        ay=(t >> 1) & 1,
                        temporal=t >> 2,
                        probability=raw[:, t].mean(),
                        se=raw[:, t].std(ddof=1) / np.sqrt(len(raw)),
                    )
                )
    with (RESULTS / "twists.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
