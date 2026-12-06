"""Real, multiplicity-free associators. Label zero is the tensor unit."""

from functools import cache
from itertools import product
from math import sqrt


class Category:
    def __init__(self, name):
        self.name = name
        if name == "Fibonacci":
            self.dims = (1, (1 + sqrt(5)) / 2)
        elif name == "Ising":
            self.dims = (1, 1, sqrt(2))  # unit, psi, sigma
        else:
            raise ValueError(name)
        self.labels = range(len(self.dims))
        self.total_d2 = sum(d * d for d in self.dims)

    @cache
    def fuse(self, a, b):
        if a == 0 or b == 0:
            return (a + b,)
        if self.name == "Fibonacci":
            return (0, 1)
        if a == b == 2:
            return (0, 1)
        return (0,) if a == b else (2,)

    @cache
    def F(self, a, b, c, d, e, f):
        """((ab)e c)d -> (a (bc)f)d."""
        if (
            e not in self.fuse(a, b)
            or d not in self.fuse(e, c)
            or f not in self.fuse(b, c)
            or d not in self.fuse(a, f)
        ):
            return 0.0
        if self.name == "Fibonacci" and a == b == c == d == 1:
            phi = self.dims[1]
            if e != f:
                return 1 / sqrt(phi)
            return (1 - 2 * e) / phi
        if self.name == "Ising":
            if a == b == c == d == 2:
                return (-1 if e == f == 1 else 1) / sqrt(2)
            if (a, b, c, d) in ((1, 2, 1, 2), (2, 1, 2, 1)):
                return -1.0
        return 1.0

    def pentagon(self):
        """Compare both paths from (((ab)e c)f d)t to (a (b (cd)g)h)t."""
        worst = 0.0
        for a, b, c, d in product(self.labels, repeat=4):
            for e in self.fuse(a, b):
                for f in self.fuse(e, c):
                    for t in self.fuse(f, d):
                        for g in self.fuse(c, d):
                            for h in self.fuse(b, g):
                                if t not in self.fuse(a, h):
                                    continue
                                short = self.F(e, c, d, t, f, g) * self.F(a, b, g, t, e, h)
                                long = sum(
                                    self.F(a, b, c, f, e, k)
                                    * self.F(a, k, d, t, f, h)
                                    * self.F(b, c, d, h, k, g)
                                    for k in self.fuse(b, c)
                                )
                                worst = max(worst, abs(long - short))
        return worst
