"""Compare exact integer spectral moments of the full SU(2)_2 Hamiltonians."""

from collections import Counter
from decimal import Decimal, localcontext
from math import factorial
import json
from pathlib import Path

import numpy as np
from scipy.sparse import diags
from scipy.sparse.csgraph import connected_components

from .microscopic import TY, projector
from .thermal import Space, reduced_blocks


def integer_operator(space):
    """Diagonal similarity removes sqrt(2) from each microscopic matrix entry."""
    p = sum(projector(space.cat, v) for v in space.ops).tocsr()
    power = np.full(p.shape[0], -1)
    for root in range(len(power)):
        if power[root] >= 0:
            continue
        power[root] = 0
        stack = [root]
        while stack:
            i = stack.pop()
            for off in range(p.indptr[i], p.indptr[i + 1]):
                j = p.indices[off]
                v = p.data[off] * 8
                odd = abs(v - round(v)) > 1e-10
                bit = power[i] ^ int(odd)
                if power[j] == -1:
                    power[j] = bit
                    stack.append(j)
                else:
                    assert power[j] == bit
    # Each individual B is a sum of known rational or sqrt(2) corner
    # products. Certify the inferred rational entries independently modulo 1201.
    scale = np.sqrt(2.0) ** power
    integer = diags(1 / scale) @ p @ diags(scale) * 400
    assert max(abs(integer.data - np.rint(integer.data))) < 1e-10
    integer.data = np.rint(integer.data).astype(np.int64)
    from .verify import ResidueTY

    mod = ResidueTY(2, space.cat.epsilon)
    modular = Space(mod, 2, 2)
    assert np.array_equal(space.support, modular.support)
    ref = sum(projector(mod, v) for v in modular.ops)
    left = diags(np.where(power, pow(mod.dims[2], -1, mod.prime), 1), dtype=np.int64)
    right = diags(np.where(power, mod.dims[2], 1), dtype=np.int64)
    delta = integer - 400 * left @ ref @ right
    assert np.all(delta.data % mod.prime == 0)
    return integer


def moments(M, order):
    """Sparse-by-dense arbitrary-integer multiplication, no floating point."""
    n = len(M)
    if n == 1:
        return [int(M[0, 0]) ** k for k in range(order + 1)]
    rows = [[(int(j), int(row[j])) for j in np.flatnonzero(row)] for row in M]
    current = np.eye(n, dtype=object)
    out = [n]
    for k in range(order):
        nxt = np.empty_like(current)
        for i, row in enumerate(rows):
            nxt[i] = sum(
                (v * current[j] for j, v in row), start=np.zeros(n, dtype=object)
            )
        current = nxt
        out.append(int(np.trace(current)))
    return out


def compute(order=44, beta=0.45, h=0.14, K=0.38, epsilon=-1):
    # The diagonal couplings and the rationalized loop amplitudes are integral
    # in units of 1/400 at each of the reported parameter points.
    scale = 400
    s = Space(TY(2, epsilon), 2, 2)
    db, dh, dK = map(lambda x: Decimal(str(x)), (beta, h, K))
    assert scale * dh == int(scale * dh) and scale * dK == int(scale * dK)
    h_int, K_int = int(scale * dh), int(scale * dK)
    norm_bound = db * (dK * 8 + 4 + dh * 12)
    if order is None:
        order = int(norm_bound) + 1
        while (
            s.dimension
            * norm_bound ** (order + 1)
            / factorial(order + 1)
            / (1 - norm_bound / (order + 2))
        ) > Decimal("1e-25"):
            order += 1
    Q = np.array([int(v).bit_count() for v in s.q])
    V = np.array([s.edges - 2 * int(v).bit_count() for v in s.x])
    diag = K_int * Q + h_int * V
    orig = integer_operator(s) + diags(diag[s.support], dtype=np.int64)
    _, labels = connected_components(orig, directed=False)
    count = Counter()

    def record(arr, mult=1):
        a = np.ascontiguousarray(arr, dtype=np.int64)
        count[(a.shape[0], a.tobytes())] += mult

    for d, mult in Counter(diag[s.good == 0].tolist()).items():
        record([[d]], mult)
    for label in np.unique(labels):
        i = np.flatnonzero(labels == label)
        record(orig[i, :][:, i].toarray())

    def total():
        summed = [0] * (order + 1)
        for (dim, payload), mult in count.items():
            matrix = np.frombuffer(payload, dtype=np.int64).reshape(dim, dim)
            vals = moments(matrix, order)
            summed = [a + mult * b for a, b in zip(summed, vals)]
        return summed

    micro = total()
    count.clear()
    fibers, w = s.fibers()
    for (q, d, z, all_faces, double), mult in reduced_blocks(s, fibers, w).items():
        v = np.tile(z, 2 if double else 1)
        ids = np.arange(len(v))
        A = np.diag(K_int * q + h_int * v + 200 * d)
        for i in range(d - int(all_faces)):
            A[ids, ids ^ (1 << i)] += 200
        if all_faces:
            A[ids, ids ^ (len(v) - 1)] += 200
        record(A, mult)
    reduced = total()
    assert micro == reduced
    with localcontext() as ctx:
        ctx.prec = 55

        # Shift -H by h*Nedges; the reduced Taylor expansion is nonnegative.
        # The equal unshifted moments imply equality after this binomial shift.
        trace = sum(
            Decimal(t) * (db / scale) ** k / factorial(k) for k, t in enumerate(micro)
        )
        b = norm_bound
        tail = (
            s.dimension
            * b ** (order + 1)
            / factorial(order + 1)
            / (1 - b / (order + 2))
        )
        return dict(
            beta=beta,
            h=h,
            K=K,
            epsilon=epsilon,
            dimension=s.dimension,
            orders_equal=order,
            partial_trace=str(trace),
            single_trace_error_bound=str(tail),
            absolute_difference_bound=str(2 * tail),
        )


if __name__ == "__main__":
    out = compute(44)
    print(out)
    (Path(__file__).parent / "results" / "precision.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    from .benchmark import POINTS

    checks = [compute(None, *p, epsilon=1) for p in POINTS]
    (Path(__file__).parent / "results" / "benchmark_moments.json").write_text(
        json.dumps(checks, indent=2) + "\n"
    )
