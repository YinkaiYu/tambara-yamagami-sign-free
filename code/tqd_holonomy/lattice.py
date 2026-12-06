"""Microscopic Hu–Wan–Wu vertex moves on a periodically triangulated square."""

from itertools import combinations
from random import Random

import numpy as np


class Torus:
    def __init__(self, size):
        if size < 3:
            raise ValueError("simple triangulation requires L >= 3")
        self.size = size
        self.vertices = range(size**2)
        self.steps = []
        self.triangles = []
        self.stars = [[] for _ in self.vertices]
        self.incident = [[] for _ in self.vertices]
        for v in self.vertices:
            x, y = v % size, v // size
            east, north, diagonal = [
                (x + dx) % size + size * ((y + dy) % size) for dx, dy in ((1, 0), (0, 1), (1, 1))
            ]
            for dest, dx, dy in ((east, 1, 0), (north, 0, 1), (diagonal, 1, 1)):
                self.steps.append((v, dest, x + dx == size, y + dy == size))
                edge = tuple(sorted((v, dest)))
                for end in edge:
                    self.incident[end].append(edge)
            for face in ((v, east, diagonal), (v, diagonal, north)):
                sign = (-1) ** sum(i > j for i, j in combinations(face, 2))
                face = tuple(sorted(face))
                self.triangles.append(face)
                for pos, end in enumerate(face):
                    self.stars[end].append((face, pos, sign))

    def configuration(self, mul, inv, a, b, frames):
        """Seam holonomies in a vertex-dependent frame; frames[0]=1 fixes the base."""
        if mul[a, b] != mul[b, a]:
            raise ValueError("spatial holonomies must commute")
        edges = {}
        for u, v, crosses_x, crosses_y in self.steps:
            link = mul[a if crosses_x else 0, b if crosses_y else 0]
            link = mul[mul[frames[u], link], inv[frames[v]]]
            if u < v:
                edges[u, v] = link
            else:
                edges[v, u] = inv[link]
        return edges

    def is_flat(self, mul, edges):
        return all(mul[edges[u, v], edges[v, w]] == edges[u, w] for u, v, w in self.triangles)

    def vertex_move(self, edges, v, h, mul, inv):
        """Return oriented tetrahedra and update every incident link in place.

        Insert v' immediately before v, with g(v',v)=h. Ordered tetrahedron
        edges below are read on the current slice. Its orientation is the
        oriented face sign times (-1)^position from the boundary formula.
        """
        terms = []
        hi = inv[h]
        for (i, j, k), pos, sign in self.stars[v]:
            first, second = edges[i, j], edges[j, k]
            if pos == 0:
                terms.append((h, first, second, sign))
            elif pos == 1:
                terms.append((mul[first, hi], h, second, -sign))
            else:
                terms.append((first, mul[second, hi], h, sign))
        for edge in self.incident[v]:
            label = edges[edge]
            edges[edge] = mul[h, label] if edge[0] == v else mul[label, hi]
        return terms

    def loop_chains(self, mul, triples, seed=43):
        """Build signed tetrahedron counts without consulting the 3-cocycle.

        Each row can be evaluated on any twist of the group. Random frames
        and vertex order are deterministic, with the base frame fixed.
        """
        rng = Random(seed)
        n = len(mul)
        inv = np.argmin(mul, axis=1)
        chains = np.zeros((len(triples), n**3), dtype=np.int32)
        for index, (a, b, c) in enumerate(triples):
            frames = [0] + [rng.randrange(n) for _ in self.vertices[1:]]
            initial = self.configuration(mul, inv, a, b, frames)
            if not self.is_flat(mul, initial):
                raise ArithmeticError("initial configuration has local flux")
            edges = initial.copy()
            for v in rng.sample(self.vertices, len(self.vertices)):
                shift = mul[mul[frames[v], c], inv[frames[v]]]
                for x, y, z, sign in self.vertex_move(edges, v, shift, mul, inv):
                    chains[index, (x * n + y) * n + z] += sign
            if edges != initial:
                raise ArithmeticError("transported gauge shift did not close")
        return chains
