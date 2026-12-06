"""Triangular Z2 gauge-matter torus. Bits one and zero mean Z=-1 and +1."""

from itertools import product


class Triangular:
    def __init__(self, length):
        if length < 2:
            raise ValueError("Choose at least two sites in each direction")
        self.n = length**2
        site = lambda x, y: (y % length) * length + x % length
        edge = lambda x, y, t: 3 * site(x, y) + t
        self.bonds = []
        self.triangles = []
        self.rings = [[] for _ in range(self.n)]
        self.stars = [0] * self.n
        for y, x in product(range(length), repeat=2):
            a, b, c, d = site(x, y), site(x + 1, y), site(x, y + 1), site(x + 1, y + 1)
            for t, (v, dx, dy) in enumerate(((b, 1, 0), (c, 0, 1), (d, 1, 1))):
                e = edge(x, y, t)
                self.bonds.append((a, v, (x + dx) // length, (y + dy) // length))
                self.stars[a] |= 1 << e
                self.stars[v] |= 1 << e
            for vertices, opposite in (
                ((a, b, d), (edge(x + 1, y, 1), edge(x, y, 2), edge(x, y, 0))),
                ((a, c, d), (edge(x, y + 1, 0), edge(x, y, 2), edge(x, y, 1))),
            ):
                self.triangles.append(sum(1 << e for e in opposite))
                for v, e in zip(vertices, opposite):
                    self.rings[v].append(e)

    def dressed(self, spins, tau):
        return tau ^ sum(
            ((((spins >> a) ^ (spins >> b)) & 1) << i) for i, (a, b, _, _) in enumerate(self.bonds)
        )

    def flat_fields(self):
        """Two torus twists times site gauge functions with site zero fixed."""
        for hx, hy in product(range(2), repeat=2):
            seam = sum(
                (((hx * wx) ^ (hy * wy)) << i) for i, (_, _, wx, wy) in enumerate(self.bonds)
            )
            for potentials in range(0, 1 << self.n, 2):
                yield self.dressed(potentials, seam)

    def graph(self, full=True, J=0.4):
        fields = list(self.flat_fields())
        assert len(set(fields)) == 2 ** (self.n + 1)
        assert all((field & tri).bit_count() % 2 == 0 for field in fields for tri in self.triangles)
        # In the quotient the only coordinates are sigma_j tau_jk sigma_k.
        states = [(s, t) for t in fields for s in range(1 << self.n if full else 1)]
        index = {state: i for i, state in enumerate(states)}
        adj = [[] for _ in states]
        for i, (s, t) in enumerate(states):
            links = self.dressed(s, t)
            for e in range(len(self.bonds)):
                diagonal = J * (1 + (1 - 2 * ((links >> e) & 1)))
                assert diagonal >= 0  # bondwise constant added to -H
            for j, ring in enumerate(self.rings):
                aligned = sum(1 - ((links >> e) & 1) for e in ring)
                assert aligned % 2 == 0
                sign = (-1) ** (aligned // 2)  # i^(-aligned)
                flip = 1 << j
                dest = (s ^ flip, t) if full else (0, t ^ self.stars[j])
                adj[i].append((index[dest], j, sign))
                gauss = (s ^ flip, t ^ self.stars[j]) if full else (s, t)
                adj[i].append((index[gauss], self.n + j, 1))
        return adj
