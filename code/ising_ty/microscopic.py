"""Oriented cyclic Tambara--Yamagami input and microscopic honeycomb matrices."""

from collections import defaultdict
from functools import cache
from itertools import product
from math import sqrt

import numpy as np
from scipy.sparse import csr_matrix

from fusion import Category
from honeycomb import Honeycomb


class TY:
    pentagon = Category.pentagon

    def __init__(self, n, epsilon):
        self.n, self.epsilon = n, epsilon
        self.labels = range(n + 1)
        self.dims = [1.0] * n + [sqrt(n)]
        self.total_d2 = 2 * n
        self.inverse_sigma_dimension = 1 / sqrt(n)
        self.fourth_root = n**0.25
        self.prime = None
        self.roots = [
            complex(np.cos(2 * np.pi * k / n), np.sin(2 * np.pi * k / n))
            for k in range(n)
        ]
        if n == 2:
            self.roots = [1.0, -1.0]

    def dual(self, a):
        return a if a == self.n else -a % self.n

    @cache
    def fuse(self, a, b):
        if a == b == self.n:
            return tuple(range(self.n))
        if self.n in (a, b):
            return (self.n,)
        return ((a + b) % self.n,)

    @cache
    def F(self, a, b, c, d, e, f, conjugate=False):
        if (
            e not in self.fuse(a, b)
            or f not in self.fuse(b, c)
            or d not in self.fuse(e, c)
            or d not in self.fuse(a, f)
        ):
            return 0
        s = self.n
        sign = -1 if conjugate else 1
        if a == b == c == s:
            return (
                self.epsilon
                * self.roots[-sign * e * f % s]
                * self.inverse_sigma_dimension
            )
        if b == s and a != s and c != s:
            return self.roots[sign * a * c % s]
        if a == c == s and b != s:
            return self.roots[sign * b * d % s]
        return 1

    def hw(self, rim, new, ext, s):
        """Hahn-Wolf Eqs. (17)-(20), including the two vacuum bends.

        Arrows and letters are local to their Fig. (17). The square root
        follows by multiplying the individual corners preceding Eq. (19).
        """
        g, h, i, j, k, l = rim
        G, H, I, J, K, L = new
        a, b, c, d, e, f = ext
        D, F, bar = self.dims, self.F, self.dual
        u = bar(s)
        dimension_exponent = (g, h, I, j, k, L).count(self.n) - (
            G,
            H,
            i,
            J,
            K,
            l,
        ).count(self.n)
        if self.prime:
            factor = D[s] * pow(self.fourth_root, dimension_exponent, self.prime)
        else:
            factor = D[s] * self.fourth_root**dimension_exponent
        direct = (
            F(bar(g), u, s, bar(g), bar(G), 0)
            * F(s, j, d, I, J, i)
            * F(u, s, j, j, 0, J)
            * F(bar(a), bar(g), u, bar(L), bar(l), bar(G))
        )
        inverse = (
            F(bar(G), s, h, bar(b), bar(g), H, True)
            * F(s, h, bar(c), I, H, i, True)
            * F(bar(k), u, J, e, bar(K), j, True)
            * F(f, bar(k), u, bar(L), bar(l), bar(K), True)
        )
        return (
            (factor * direct * inverse) % self.prime
            if self.prime
            else factor * direct * inverse
        )

    def llb(self, rim, new, ext, s):
        """Lin-Levin-Burnell Eq. (31) in the positive Y gauge."""
        a, b, c, d, e, f = rim
        A, B, C, D, E, F = new
        i, j, k, l, m, n = ext
        dval, T, u = self.dims, self.F, self.dual(s)
        factor = dval[s] * sqrt(
            dval[f]
            * dval[a]
            * dval[c]
            * dval[d]
            * dval[B]
            * dval[E]
            / (dval[F] * dval[A] * dval[C] * dval[D] * dval[b] * dval[e])
        )
        direct = (
            T(u, c, k, B, C, b)
            * T(n, f, s, E, e, F)
            * T(D, u, c, l, d, C)
            * T(f, s, u, f, F, 0)
        )
        inverse = (
            T(u, a, j, B, A, b)
            * T(m, d, s, E, e, D)
            * T(d, s, u, d, D, 0)
            * T(F, u, a, i, f, A)
        )
        return factor * direct * np.conj(inverse)


def allowed_states(cat, lat):
    # At each A vertex edge type 1 is the output. Enforce B vertices
    # once both their neighboring A triples have been assigned.
    triples = [
        (a, b, c) for a, c in product(cat.labels, repeat=2) for b in cat.fuse(a, c)
    ]
    checks = defaultdict(list)
    for i, j, k in lat.vertices[1::2]:
        checks[max(i, j, k) // 3].append((i, j, k))
    states = [()]
    for p in range(len(lat.cells)):
        candidates = (prefix + triple for prefix in states for triple in triples)
        states = [
            s
            for s in candidates
            if all(s[j] in cat.fuse(s[i], s[k]) for i, j, k in checks[p])
        ]
    return sorted(states)


def oriented_parts(cat, states, face, hw=False):
    rim, legs = face
    outside = sorted(set(range(len(states[0]))) - set(rim))
    fibers = defaultdict(list)
    for idx, state in enumerate(states):
        fibers[tuple(state[i] for i in outside)].append(
            (idx, tuple(state[i] for i in rim))
        )
    kernel = cat.hw if hw else cat.llb

    def reverse(labels, indices):
        return tuple(cat.dual(v) if i in indices else v for i, v in enumerate(labels))

    rows = [[] for _ in cat.labels]
    cols = [[] for _ in cat.labels]
    data = [[] for _ in cat.labels]
    for fiber in fibers.values():
        legs0 = tuple(states[fiber[0][0]][i] for i in legs)
        if hw:
            legs0 = reverse(legs0, (2, 3, 4))
            fiber = [(idx, reverse(old, (0, 1, 2))) for idx, old in fiber]
        for (ii, new), (jj, old) in product(fiber, repeat=2):
            for s in cat.labels:
                z = kernel(old, new, legs0, s)
                if z:
                    rows[s].append(ii)
                    cols[s].append(jj)
                    data[s].append(z)
    return [
        csr_matrix((data[s], (rows[s], cols[s])), shape=(len(states),) * 2)
        for s in cat.labels
    ]


def reduce_entries(cat, mat):
    if cat.prime:
        mat.data %= cat.prime
        mat.eliminate_zeros()
    return mat


def projector(cat, parts):
    weighted = sum(d * b for d, b in zip(cat.dims, parts))
    if cat.prime:
        return reduce_entries(cat, weighted * pow(cat.total_d2, -1, cat.prime))
    return weighted / cat.total_d2


def matrices(cat, lx, ly, hw=True):
    fine = Honeycomb(2, 2)
    states = allowed_states(cat, fine)
    fine_ops = [oriented_parts(cat, states, f, hw) for f in fine.faces]
    if (lx, ly) == (2, 2):
        return states, fine_ops
    thin = Honeycomb(1, 2)
    strip = allowed_states(cat, thin)
    index = {s: i for i, s in enumerate(states)}
    rows = []
    for s in strip:
        z = [0] * 12
        for x, y in thin.cells:
            for t in range(3):
                z[fine.edge(2 * x, y, t)] = s[thin.edge(x, y, t)]
            through = s[thin.edge(x + 1, y, 1)]
            z[fine.edge(2 * x + 1, y, 0)] = z[fine.edge(2 * x + 1, y, 1)] = through
        rows.append(index[tuple(z)])
    # Fuse the fine faces. The vacuum-link embedding V has normalization
    # D B_r V. B_r commutes with the retained loop and is idempotent.
    ops = []
    for p in [0, 2]:
        right = cat.total_d2 * projector(cat, fine_ops[p + 1])[:, rows]
        ops.append([reduce_entries(cat, b[rows, :] @ right) for b in fine_ops[p]])
    if (lx, ly) == (1, 2):
        return strip, ops
    if (lx, ly) != (1, 1):
        raise ValueError((lx, ly))
    one = allowed_states(cat, Honeycomb(1, 1))
    rows = [strip.index((a, b, c, cat.dual(c), 0, c)) for a, b, c in one]
    # Along y the inserted type 1 edge is vacuum, so t0 and t2 are dual.
    # Choose labels on the three through segments consistent with t1=t0+t2.
    return one, [
        [
            reduce_entries(
                cat, cat.total_d2 * b[rows, :] @ projector(cat, ops[1])[:, rows]
            )
            for b in ops[0]
        ]
    ]
