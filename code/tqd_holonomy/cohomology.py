"""Normalized bar cochains. An entry w denotes exp(2 pi i w / modulus)."""

from dataclasses import dataclass
from functools import cache
from itertools import product
from math import lcm

import numpy as np


def group_table(name):
    if name in ("Z2", "Z3", "Z4"):
        n = int(name[1:])
        return np.fromfunction(lambda x, y: (x + y) % n, (n, n), dtype=int)
    if name == "Z2^3":
        return np.bitwise_xor.outer(np.arange(8), np.arange(8))
    # r^i s^j, with s r s^-1 = r^-1 and s^2 = r^2 only for Q8.
    n = {"S3": 3, "D4": 4, "Q8": 4}[name]
    x, y = np.indices((2 * n, 2 * n))
    j, k = x // n, y // n
    carry = 2 * j * k if name == "Q8" else 0
    return (x % n + (1 - 2 * j) * (y % n) + carry) % n + n * (j ^ k)


def bar_matrix(mul):
    """Rows are d on normalized triples evaluated at nondegenerate quadruples."""
    n = len(mul)
    triples = list(product(range(1, n), repeat=3))
    index = {t: i for i, t in enumerate(triples)}
    matrix = np.zeros(((n - 1) ** 4, len(triples)), dtype=np.int32)
    for row, (a, b, c, d) in enumerate(product(range(1, n), repeat=4)):
        faces = [(b, c, d), (mul[a, b], c, d), (a, mul[b, c], d), (a, b, mul[c, d]), (a, b, c)]
        for j, face in enumerate(faces):
            if face in index:
                matrix[row, index[face]] += (-1) ** j
    return matrix


def bar_torsion(matrix, p, modulus, representatives=False):
    """Local Smith pivots of d3; optionally retain dual generators.

    Torsion of coker(boundary4) is H3 since im(boundary3) is free.
    The two transposed matrices have identical Smith factors. Transfer
    kills H3 by |G|, so one extra p-adic digit separates torsion from zero.
    For U d3 V diagonal, a pivot d gives the closed cochain V[:,i]/d.
    """
    work = matrix % modulus
    change = np.eye(work.shape[1], dtype=np.int32) if representatives else None
    pivots = []
    i = 0
    divisor = 1
    while i < min(work.shape) and divisor < modulus:
        tail = work[i:, i:]
        # Previously cleared pivots divide every entry in this block.
        candidates = np.any(tail % (divisor * p) != 0, axis=1)
        if not candidates.any():
            divisor *= p
            continue
        row = i + int(np.argmax(candidates))
        col = i + int(np.argmax(work[row, i:] % (divisor * p) != 0))
        work[[i, row], i:] = work[[row, i], i:]
        work[i:, [i, col]] = work[i:, [col, i]]
        unit = int(work[i, i]) // divisor
        work[i, i:] = work[i, i:] * pow(unit, -1, modulus) % modulus
        rows = np.flatnonzero(work[i + 1 :, i]) + i + 1
        factors = work[rows, i : i + 1] // divisor
        work[rows, i:] = (work[rows, i:] - factors * work[i, i:]) % modulus
        if change is not None:
            change[:, [i, col]] = change[:, [col, i]]
            factors = work[i, i + 1 :] // divisor
            change[:, i + 1 :] = (change[:, i + 1 :] - change[:, i : i + 1] * factors) % modulus
        # Clearing the pivot row by column operations leaves the tail intact.
        if divisor > 1:
            vector = change[:, i].copy() % divisor if representatives else None
            pivots.append((divisor, vector))
        i += 1
    return pivots


@dataclass
class Family:
    mul: np.ndarray
    orders: tuple
    factors: tuple
    generators: np.ndarray

    @property
    def modulus(self):
        return lcm(*self.orders)

    def classes(self):
        for label in product(*(range(d) for d in self.orders)):
            yield label, np.tensordot(label, self.generators, axes=1) % self.modulus


@cache
def family(name):
    mul = group_table(name)
    n = len(mul)
    matrix = bar_matrix(mul)
    factors = []
    for p in (2, 3):
        if n % p:
            continue
        power = p
        while n % (power * p) == 0:
            power *= p
        factors.extend(bar_torsion(matrix, p, power * p, name == "Q8"))
    a, b, c = np.indices((n, n, n))
    if name in ("Z2", "Z3", "Z4"):
        orders, gens = (n,), [a * ((b + c) // n)]
    elif name in ("S3", "D4"):
        m = n // 2
        i, j, k = a % m, b % m, c % m
        s, t, u = a // m, b // m, c // m
        # Cup the rotation crossed homomorphism with its signed carry.
        rotation = i * (1 - 2 * s) * ((j + (1 - 2 * t) * k) // m)
        if name == "S3":
            orders, gens = (2, 3), [s * t * u, rotation]
        else:
            orders, gens = (4, 2, 2), [rotation, s * t * u, (i % 2) * t * u]
    elif name == "Q8":
        ((order, vector),) = factors
        generator = np.zeros((n, n, n), dtype=int)
        generator[1:, 1:, 1:] = vector.reshape((n - 1,) * 3)
        orders, gens = (order,), [generator]
    else:
        orders = (2,) * 7
        x, y, z = [[v >> i & 1 for i in range(3)] for v in (a, b, c)]
        gens = [x[i] * y[i] * z[i] for i in range(3)]
        gens += [x[i] * y[j] * z[j] for i, j in ((0, 1), (0, 2), (1, 2))]
        gens += [x[0] * y[1] * z[2]]
    modulus = lcm(*orders)
    tables = np.stack([g * (modulus // d) % modulus for g, d in zip(gens, orders)])
    return Family(mul, orders, tuple(d for d, _ in factors), tables)


def cyclic_restrictions(mul, w, modulus):
    """Integral bar cycles sum_j [g | g^j | g] distinguish classes on <g>."""
    values = []
    for g in range(1, len(mul)):
        power, total = g, 0
        while power:
            total += int(w[g, power, g])
            power = mul[power, g]
        values.append(total % modulus)
    return tuple(values)


def normalized_cocycle(mul, w, modulus):
    a, b, c, d = np.ogrid[tuple(slice(0, len(mul)) for _ in range(4))]
    dw = w[b, c, d] - w[mul[a, b], c, d] + w[a, mul[b, c], d] - w[a, b, mul[c, d]] + w[a, b, c]
    return not (w[0].any() or w[:, 0].any() or w[:, :, 0].any() or (dw % modulus).any())
