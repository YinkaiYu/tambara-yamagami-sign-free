"""Exact small triangular torus with the microscopic temporal boundary weights."""

import csv
import json
import numpy as np

from .large import RESULTS


def dual_ed(L, beta, h):
    N = L**2
    ids = np.arange(1 << N)
    z = 1 - 2 * ((ids[:, None] >> np.arange(N)) & 1)
    mag = z.mean(axis=1)
    vtotal = np.zeros(11)
    flip = (1 << N) - 1
    X = np.zeros((len(ids), len(ids)))
    for i in range(N):
        X[ids, ids ^ (1 << i)] += 1
    B = (N * np.eye(len(ids)) + X) / 2
    for a in range(4):
        v = np.zeros(len(ids))
        for y in range(L):
            for x in range(L):
                for dx, dy in [(1, 0), (0, 1), (1, -1)]:
                    xx, yy = x + dx, y + dy
                    seam = int(xx >= L) + 2 * int(yy < 0 or yy >= L)
                    sign = (-1) ** ((seam & a).bit_count())
                    v += sign * z[:, y * L + x] * z[:, yy % L * L + xx % L]
        H = -B - h * np.diag(v)
        # Work separately in exact global spin-parity subspaces. This gives
        # a diagonal twist even within degenerate energy levels.
        basis = []
        values = []
        charges = []
        for parity in [1, -1]:
            T = np.zeros((len(ids), len(ids) // 2))
            i = ids[: len(ids) // 2]
            T[i, i] = 1 / np.sqrt(2)
            T[i ^ flip, i] = parity / np.sqrt(2)
            eig, u = np.linalg.eigh(T.T @ H @ T)
            basis.extend((T @ u).T)
            values.extend(eig)
            charges.extend([parity] * len(eig))
        U = np.array(basis).T
        E = np.array(values)
        charge = np.array(charges)
        w = np.exp(-beta * E)
        magop = U.T @ (mag[:, None] * U)
        # beta*N <(integral_0^1 m du)^2>. Time seam is fixed at tau=0.
        # Spectral kernel: integral_0^1 (1-u) exp[-delta*u] du.
        delta = beta * (E[None, :] - E[:, None])
        kernel = np.full_like(delta, 0.5)
        finite = abs(delta) > 1e-6
        kernel[finite] = (np.expm1(-delta[finite]) + delta[finite]) / delta[finite] ** 2
        chi = 2 * beta * N * np.sum(kernel * abs(magop) ** 2, axis=1)
        for t in (0, 1):
            weight = (4 if a == t == 0 else 2) / 2
            prob = weight * w * (charge if t else 1)
            Z = prob.sum()
            eq = abs(U) ** 2 @ prob
            vtotal += np.array(
                [
                    Z,
                    prob @ E,
                    prob @ E**2,
                    eq @ v / (3 * N),
                    prob @ np.diag(U.T @ B @ U) / N,
                    eq @ mag**2,
                    eq @ mag**4,
                    prob @ chi,
                    Z * (a != 0),
                    Z * t,
                    eq @ mag**2 * (a == 0),
                ]
            )
    Z, E, E2, z, B, m2, m4, chi, p, t, m20 = vtotal / vtotal[0]
    return dict(
        energy_per_face=E / N,
        Cv_per_face=beta**2 * (E2 - E**2) / N,
        z_edge=z,
        B=B,
        m2=m2,
        U4=1 - m4 / (3 * m2**2),
        chi=chi,
        p_winding=p,
        p_temporal=t,
        m2_a0=m20 / (1 - p),
    )


if __name__ == "__main__":
    rows = []
    for r in csv.DictReader((RESULTS / "cluster.csv").open()):
        if int(r["L"]) != 2:
            continue
        L, beta, h = int(r["L"]), float(r["beta"]), float(r["h"])
        ed = dual_ed(L, beta, h)
        pulls = {k: (float(r[k]) - v) / float(r[k + "_se"]) for k, v in ed.items()}
        rows.append(dict(L=L, beta=beta, h=h, ed=ed, pulls=pulls))
        print(pulls)
    (RESULTS / "cluster_ed.json").write_text(json.dumps(rows, indent=2) + "\n")
