"""Integer torus traces certified by specialization of the cyclotomic entries."""

from itertools import combinations
from pathlib import Path
import json

import numpy as np
from scipy.sparse import eye

from .microscopic import TY, matrices, projector, reduce_entries
from .thermal import Space, positive_trace, reduced_blocks, thermal, winding
from honeycomb import Honeycomb


class ResidueTY(TY):
    """Reduce the exact formulas into F_1201, with chosen fourth root and character."""

    def __init__(self, n, epsilon):
        super().__init__(n, epsilon)
        p = self.prime = 1201
        self.fourth_root = next(i for i in range(1, p) if pow(i, 4, p) == n)
        self.dims = [1] * n + [pow(self.fourth_root, 2, p)]
        self.inverse_sigma_dimension = pow(self.dims[n], -1, p)
        omega = next(i for i in range(2, p) if pow(i, n, p) == 1)
        self.roots = [pow(omega, k, p) for k in range(n)]


def max_entry(matrix):
    return float(max(abs(matrix.data), default=0))


def microscopic(n, eps, lx, ly):
    cat = TY(n, eps)
    states, ops = matrices(cat, lx, ly)
    P = [projector(cat, v) for v in ops]
    pairs = list(combinations(P, 2))
    algebra = dict(
        hermiticity=max(max_entry(p - p.conj().T) for p in P),
        projector=max(max_entry(p @ p - p) for p in P),
        commutator=max((max_entry(p @ q - q @ p) for p, q in pairs), default=0.0),
    )
    spectrum = np.linalg.eigvalsh(-sum(P).toarray())
    e, count = np.unique(np.rint(spectrum).astype(int), return_counts=True)
    # Exact integer certification. Rank and trace of a Hermitian involution are
    # bounded by the dimension of the microscopic grade fiber (<p/2 below).
    mod = ResidueTY(n, eps)
    states2, ops2 = matrices(mod, lx, ly)
    assert states == states2
    prime = mod.prime
    W = A = eye(len(states), format="csr", dtype=np.int64)
    ground = W.copy()
    for v in ops2:
        W = reduce_entries(mod, W @ v[n] * mod.inverse_sigma_dimension)
        A = reduce_entries(mod, A @ sum(v[:n]) * pow(n, -1, prime))
        ground = reduce_entries(mod, ground @ projector(mod, v))
    lat = Honeycomb(lx, ly)
    grades = (np.asarray(states) == n).astype(int) @ (1 << np.arange(lat.nedges))
    sectors = {}
    for x in np.unique(grades):
        keep = grades == x
        assert 2 * sum(keep) < prime
        rank = int(A.diagonal()[keep].sum() % prime)
        tr = int(W.diagonal()[keep].sum() % prime)
        if tr > prime // 2:
            tr -= prime
        a = winding(lat, int(x))
        if a in sectors:
            assert sectors[a]["pair"] == [rank, tr]
        else:
            sectors[a] = dict(pair=[rank, tr], grades=0)
        sectors[a]["grades"] += 1
    g = int(ground.diagonal().sum() % prime)
    assert g == sum((v["pair"][0] + v["pair"][1]) // 2 for v in sectors.values())
    out = dict(
        n=n,
        epsilon=eps,
        lx=lx,
        ly=ly,
        dimension=len(states),
        pentagon=cat.pentagon(),
        **algebra,
        gsd=g,
        spectrum=dict(zip(map(str, e), map(int, count))),
        sectors=sectors,
    )
    if (n, lx, ly) == (3, 1, 2):
        path = [
            (0, 0, 0, 0, 0, 0),
            (3, 3, 1, 3, 3, 0),
            (0, 0, 0, 1, 1, 0),
            (3, 3, 0, 3, 3, 0),
        ]
        ids = [states.index(x) for x in path]
        steps = list(zip(ids, ids[1:] + ids[:1]))
        out["walk"] = {"states": path}
        for tag, b in [("plaquette", P[0]), ("summed", sum(P))]:
            entries = [complex(b[j, i]) for i, j in steps]
            w = np.prod(entries)
            out["walk"][tag] = dict(
                entries=[[z.real, z.imag] for z in entries], product=[w.real, w.imag]
            )
        # Check omega/6^4 and 4 omega/6^4 by exact specialization.
        for factor, b in [
            (1, projector(mod, ops2[0])),
            (4, sum(projector(mod, v) for v in ops2)),
        ]:
            val = 1
            for i, j in steps:
                val = val * int(b[j, i]) % prime
            assert val * 6**4 % prime == factor * mod.roots[1] % prime
    return out


def ordinary_hexagon_witness():
    cat = TY(3, 1)
    states, ops = matrices(cat, 2, 2)
    path = ["000303330033", "303330330313", "000303330133", "303330330303"]
    idx = [states.index(tuple(map(int, w))) for w in path]
    step = list(zip(idx, idx[1:] + idx[:1]))
    out = dict(states=path)
    for name, b in [
        ("plaquette", projector(cat, ops[0])),
        ("summed", sum(projector(cat, v) for v in ops)),
    ]:
        entries = np.array([b[j, i] for i, j in step])
        target = np.array([1, cat.roots[1], 1, 1]) / (6 * np.sqrt(3))
        np.testing.assert_allclose(entries, target, rtol=0, atol=1e-15)
        out[name] = [[z.real, z.imag] for z in entries]
    return out


def main():
    cases = [(3, 1, 1, 1), (3, 1, 1, 2), (2, -1, 1, 2), (2, -1, 2, 2)]
    out = [microscopic(*case) for case in cases]
    out[1]["ordinary_hexagon"] = ordinary_hexagon_witness()
    for row in out:
        n, ep, lx, ly = [row[k] for k in ("n", "epsilon", "lx", "ly")]
        s = Space(TY(n, ep), lx, ly)
        f, w = s.fibers()
        beta, h, K = 0.45, 0.14, 0.38
        e = thermal(s.spectrum(h, K), beta, s)
        z = positive_trace(s, reduced_blocks(s, f, w), beta, h, K)
        row["thermal"] = dict(
            beta=beta,
            h=h,
            K=K,
            dimension=s.dimension,
            ED=e["Z"],
            SSE=z,
            absolute_difference=abs(z - e["Z"]),
            relative_difference=abs(z / e["Z"] - 1),
        )
    target = Path(__file__).parent / "results" / "microscopic.json"
    target.write_text(json.dumps(out, indent=2) + "\n")
    for row in out:
        print(
            row["n"], row["lx"], row["ly"], row["gsd"], row["sectors"], row["thermal"]
        )


if __name__ == "__main__":
    main()
