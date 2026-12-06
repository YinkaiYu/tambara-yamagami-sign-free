"""Microscopic edge basis and plaquette loop insertion on a periodic honeycomb."""

from collections import defaultdict
from itertools import combinations, product
from math import prod

import numpy as np


class Honeycomb:
    def __init__(self, lx, ly):
        self.lx, self.ly = lx, ly
        self.cells = [(x, y) for y in range(ly) for x in range(lx)]
        self.nedges = 3 * lx * ly
        self.vertices = []
        self.faces = []
        E = self.edge
        for x, y in self.cells:
            self.vertices.extend(
                [(E(x, y, 0), E(x, y, 1), E(x, y, 2)), (E(x, y, 0), E(x + 1, y, 1), E(x, y + 1, 2))]
            )
            rim = (
                E(x, y, 0),
                E(x + 1, y, 1),
                E(x + 1, y, 2),
                E(x + 1, y - 1, 0),
                E(x + 1, y - 1, 1),
                E(x, y, 2),
            )
            legs = (
                E(x, y, 1),
                E(x, y + 1, 2),
                E(x + 1, y, 0),
                E(x + 2, y - 1, 1),
                E(x + 1, y - 1, 2),
                E(x, y - 1, 0),
            )
            self.faces.append((rim, legs))

    def edge(self, x, y, t):
        return 3 * ((y % self.ly) * self.lx + x % self.lx) + t

    def states(self, cat):
        return [
            s
            for s in product(cat.labels, repeat=self.nedges)
            if all(s[k] in cat.fuse(s[i], s[j]) for i, j, k in self.vertices)
        ]


def loop_terms(cat, states, face):
    rim, legs = face
    if len(set(rim)) != 6 or set(rim).intersection(legs):
        raise ValueError("A folded face needs recoupling before loop insertion")
    outside = sorted(set(range(len(states[0]))) - set(rim))
    fibers = defaultdict(list)
    for i, s in enumerate(states):
        fibers[tuple(s[e] for e in outside)].append(i)
    for fiber in fibers.values():
        for i, j in product(fiber, repeat=2):
            old, new = states[j], states[i]
            for loop in cat.labels:
                factors = tuple(
                    cat.F(
                        old[leg], old[rim[k - 1]], loop, new[rim[k]], old[rim[k]], new[rim[k - 1]]
                    )
                    for k, leg in enumerate(legs)
                )
                if all(factors):
                    yield i, j, loop, factors


def hexagon(cat, states, face):
    matrix = np.zeros((len(states), len(states)))
    for i, j, loop, factors in loop_terms(cat, states, face):
        matrix[i, j] += cat.dims[loop] * prod(factors)
    matrix /= cat.total_d2
    return matrix


def local_extension(cat, lattice):
    """Project on the six incident vertices only; spectators may carry defects."""
    full = list(product(cat.labels, repeat=lattice.nedges))
    supports = []
    for rim, legs in lattice.faces:
        triples = [(rim[k - 1], rim[k], leg) for k, leg in enumerate(legs)]
        supports.append(
            [s for s in full if all(s[k] in cat.fuse(s[i], s[j]) for i, j, k in triples)]
        )
    states = sorted(set().union(*supports))
    index = {s: i for i, s in enumerate(states)}
    matrices = []
    for subset, face in zip(supports, lattice.faces):
        ids = [index[s] for s in subset]
        m = np.zeros((len(states), len(states)))
        m[np.ix_(ids, ids)] = hexagon(cat, subset, face)
        matrices.append(m)
    return states, matrices


def refined_embedding(cat, coarse, fine, fine_states):
    """Split each t=1 edge into three segments and fix the new transverse link to 0."""
    if fine.lx != 2 * coarse.lx or fine.ly != coarse.ly:
        raise ValueError("Expected a doubled x direction")
    index = {s: i for i, s in enumerate(fine_states)}
    rows = []
    for s in coarse.states(cat):
        z = [0] * fine.nedges
        for x, y in coarse.cells:
            for t in range(3):
                z[fine.edge(2 * x, y, t)] = s[coarse.edge(x, y, t)]
            through = s[coarse.edge(x + 1, y, 1)]
            z[fine.edge(2 * x + 1, y, 0)] = through
            z[fine.edge(2 * x + 1, y, 1)] = through
        rows.append(index[tuple(z)])
    return rows


def thin_faces(cat, coarse, fine, states, matrices):
    rows = refined_embedding(cat, coarse, fine, states)
    return [
        cat.total_d2 * matrices[2 * y][rows, :] @ matrices[2 * y + 1][:, rows]
        for y in range(coarse.ly)
    ]


def one_cell_face(cat, thin, thin_states, matrices):
    """Repeat vacuum-link refinement along y for the last coarse face."""
    if (thin.lx, thin.ly) != (1, 2):
        raise ValueError("Expected the 1 by 2 strip")
    rows = [thin_states.index((a, b, c, c, 0, c)) for a, b, c in Honeycomb(1, 1).states(cat)]
    return cat.total_d2 * matrices[0][rows, :] @ matrices[1][:, rows]


def algebra(matrices):
    maximum = lambda a: float(np.max(np.abs(a)))
    return (
        max(maximum(p - p.T.conj()) for p in matrices),
        max(maximum(p @ p - p) for p in matrices),
        max(maximum(p @ q - q @ p) for p, q in combinations(matrices, 2)),
    )


def spectrum(matrices):
    values = np.linalg.eigvalsh(-sum(matrices))
    integers = np.rint(values).astype(int)
    levels, counts = np.unique(integers, return_counts=True)
    return dict(zip(levels.tolist(), counts.tolist())), float(max(abs(values - integers)))
