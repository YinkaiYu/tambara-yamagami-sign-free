"""Integer certificates for the finite Ising examples, in Q(sqrt(2),i)."""

from collections import deque
from itertools import product

import numpy as np
from scipy.sparse import csr_matrix, eye

from fusion import Category
from honeycomb import Honeycomb, loop_terms, refined_embedding


def exact_faces():
    """Use a common denominator at each size; (a,b) denotes a+b sqrt(2)."""
    cat = Category("Ising")
    fine, strip, cell = Honeycomb(2, 2), Honeycomb(1, 2), Honeycomb(1, 1)
    states = fine.states(cat)
    matrices = []
    for face in fine.faces:
        coeff = np.zeros((2, len(states), len(states)), dtype=np.int64)
        for i, j, loop, factors in loop_terms(cat, states, face):
            # Every admissible F is a sign times 1 or 1/sqrt(2).
            exponent = int(loop == 2) - sum(abs(f) != 1 for f in factors)
            sign = (-1) ** sum(f < 0 for f in factors)
            coeff[exponent % 2, i, j] += sign * (1 << (3 + exponent // 2))
        matrices.append(tuple(csr_matrix(part) for part in coeff))
    yield fine, states, matrices, 32

    def merge(left, right, rows):
        a, b = [m[rows, :] for m in left]
        c, d = [m[:, rows] for m in right]
        return a @ c + 2 * (b @ d), a @ d + b @ c

    rows = refined_embedding(cat, strip, fine, states)
    folded = [merge(matrices[k], matrices[k + 1], rows) for k in (0, 2)]
    states = strip.states(cat)
    yield strip, states, folded, 32**2 // 4
    small = cell.states(cat)
    rows = [states.index((a, b, c, c, 0, c)) for a, b, c in small]
    yield cell, small, [merge(*folded, rows)], (32**2 // 4) ** 2 // 4


def signed_unit(a, b):
    """Exact sign of the real number a+b sqrt(2), using integer comparisons."""
    if a == 0 or b == 0 or (a > 0) == (b > 0):
        return int(np.sign(a or b))
    return int(np.sign(a)) if a * a > 2 * b * b else int(np.sign(b))


def phase_octant(a, b, c, d):
    """Return k when z/|z|=exp(i k pi/4); z=a+b sqrt(2)+i(c+d sqrt(2))."""
    if c == d == 0:
        return 0 if signed_unit(a, b) > 0 else 4
    if a == b == 0:
        return 2 if signed_unit(c, d) > 0 else 6
    if (a, b) == (c, d):
        return 1 if signed_unit(a, b) > 0 else 5
    if (a, b) == (-c, -d):
        return 7 if signed_unit(a, b) > 0 else 3
    raise ValueError("Phase is outside the eighth roots")


def incidence(states, probes, pattern):
    """Unnormalized I/H/Y product basis. Omitted column factors are positive."""
    old, new = np.asarray(states), np.asarray(probes)
    turns = np.zeros((len(old), len(new)), dtype=int)
    allowed = np.ones_like(turns, dtype=bool)
    for e, basis in enumerate(pattern):
        a, b = old[:, e, None], new[None, :, e]
        if basis == "I":
            allowed &= a == b
        elif basis in ("H", "Y"):
            allowed &= (a == 2) == (b == 2)
            turns += 2 * ((a == 1) & (b == 1))
            if basis == "Y":
                turns += a == 1
        else:
            raise ValueError(basis)
    re, im = np.array([1, 0, -1, 0]), np.array([0, 1, 0, -1])
    return csr_matrix(re[turns % 4] * allowed), csr_matrix(im[turns % 4] * allowed)


def exact_graph(pattern, terms):
    """Build the exact term-labelled off-diagonal graph in the rotated full space.

    Each term has its own supported configurations and positive common denominator.
    """
    probes = list(product(range(3), repeat=len(pattern)))
    adj = [[] for _ in probes]
    for k, (states, pair) in enumerate(terms):
        x, y = incidence(states, probes, pattern)
        parts = []
        for m in pair:
            mx, my = m @ x, m @ y
            parts.append((x.T @ mx + y.T @ my).toarray())
            parts.append((x.T @ my - y.T @ mx).toarray())
        real, imag, real_sqrt, imag_sqrt = parts
        nonzero = np.logical_or.reduce([a != 0 for a in parts])
        for v, u in zip(*np.nonzero(np.triu(nonzero, 1))):
            phase = phase_octant(*(int(a[v, u]) for a in (real, real_sqrt, imag, imag_sqrt)))
            adj[u].append((v, k, phase))
            adj[v].append((u, k, (-phase) % 8))
    return adj


def exact_balance(adj):
    """Number of components, conflicting directed edges, and nonzero edge phases."""
    gauge = {}
    components = conflicts = phased = 0
    for root in range(len(adj)):
        if root in gauge:
            continue
        gauge[root] = 0
        components += 1
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, _, phase in adj[u]:
                phased += phase != 0
                expected = (gauge[u] + phase) % 8
                if v not in gauge:
                    gauge[v] = expected
                    queue.append(v)
                conflicts += gauge[v] != expected
    return components, conflicts, phased


def identity_term(states):
    m = eye(len(states), dtype=np.int64, format="csr")
    return states, (m, 0 * m)


def rotation_certificate(lattice, states, matrices, pattern):
    terms = [(states, m) for m in matrices]
    probes = list(product(range(3), repeat=lattice.nedges))
    cat = Category("Ising")
    vertices = [
        identity_term([s for s in probes if s[k] in cat.fuse(s[i], s[j])])
        for i, j, k in lattice.vertices
    ]
    results = []
    for group in (terms, terms + [identity_term(states)], terms + vertices):
        adj = exact_graph(pattern, group)
        results.append((sum(map(len, adj)) // 2, *exact_balance(adj)))
    return results
