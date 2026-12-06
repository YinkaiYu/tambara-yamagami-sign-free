"""Projector identities and integer multiplicities in the real fusion fields."""

from itertools import combinations
from math import comb

import numpy as np
from scipy.sparse import csr_matrix

from fusion import Category
from honeycomb import Honeycomb, loop_terms


def power_coefficients(relation, maximum):
    """Coordinates of 1,t,... given t^n=sum_i relation[i]*t^i."""
    relation = np.array(relation, dtype=np.int64)
    coeff = np.zeros(len(relation), dtype=np.int64)
    coeff[0] = 1
    powers = [coeff]
    for _ in range(maximum):
        coeff = np.r_[0, coeff[:-1]] + coeff[-1] * relation
        powers.append(coeff)
    return powers


def fibonacci_exact():
    cat = Category("Fibonacci")
    g = Honeycomb(2, 2)
    states = g.states(cat)
    powers = power_coefficients((1, 0, -1, 0), 14)
    result = []
    for face in g.faces:
        tensor = np.zeros((4, len(states), len(states)), dtype=np.int64)
        for i, j, loop, factors in loop_terms(cat, states, face):
            exponent = 0
            for f in factors:
                if abs(f) != 1:
                    exponent += 2 if abs(f) == 1 / cat.dims[1] else 1
            sign = (-1) ** sum(f < 0 for f in factors)
            # 5 d_s/D^2 = 2-t^2 (vacuum) or 1+2t^2 (tau).
            c0, c2 = (2, -1) if loop == 0 else (1, 2)
            tensor[:, i, j] += sign * (c0 * powers[exponent] + c2 * powers[exponent + 2])
        result.append(tuple(csr_matrix(m) for m in tensor))
    return result, 5


def field_product(left, right, powers):
    coeff = [0 * left[0] for _ in left]
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            m = a @ b
            for k, v in enumerate(powers[i + j]):
                if v:
                    coeff[k] = coeff[k] + v * m
    return coeff


def certify(matrices, denominator, relation):
    powers = power_coefficients(relation, 2 * len(relation) - 2)
    for p in matrices:
        assert all((a - a.T).count_nonzero() == 0 for a in p)
        square = field_product(p, p, powers)
        assert all((a - denominator * b).count_nonzero() == 0 for a, b in zip(square, p))
    for p, q in combinations(matrices, 2):
        pq, qp = field_product(p, q, powers), field_product(q, p, powers)
        assert all((a - b).count_nonzero() == 0 for a, b in zip(pq, qp))
    count = len(matrices)
    moments = [matrices[0][0].shape[0]]
    for k in range(1, count + 1):
        total = 0
        for subset in combinations(matrices, k):
            value = subset[0]
            for m in subset[1:]:
                value = field_product(value, m, powers)
            traces = [int(a.diagonal().sum()) for a in value]
            assert all(t == 0 for t in traces[1:])
            rank, remainder = divmod(traces[0], denominator**k)
            assert remainder == 0
            total += rank
        moments.append(total)
    # Sum of ranks of k-fold intersections = sum_m binom(m,k) g(-m).
    multiplicities = {}
    for m in range(count, -1, -1):
        multiplicities[-m] = moments[m] - sum(comb(-e, m) * g for e, g in multiplicities.items())
    return moments, multiplicities
