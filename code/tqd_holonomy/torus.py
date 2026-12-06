"""Torus phase and GSD evaluated by two different finite-group computations."""

from collections import deque

import numpy as np


def commuting_triples(mul):
    commutes = mul == mul.T
    return np.argwhere(commutes[:, :, None] & commutes[:, None, :] & commutes[None, :, :])


def phi(w, modulus, triples):
    a, b, c = triples.T
    return (w[a, b, c] + w[b, c, a] + w[c, a, b] - w[b, a, c] - w[a, c, b] - w[c, b, a]) % modulus


def class_reps(mul, inv, subgroup):
    unseen = set(subgroup)
    while unseen:
        a = min(unseen)
        yield a
        unseen.difference_update(mul[mul[subgroup, a], inv[subgroup]])


def twisted_double_gsd(mul, w, modulus):
    """Count free coefficients of central elements in each twisted group algebra.

    For flux a, each equation e_c z = z e_c transports the phase of the
    coefficient of b to that of c b c^-1. A consistent conjugacy orbit
    gives one independent central element. Semisimplicity identifies the
    center dimension with the number of simple projective representations.
    This constructs the center using all conjugations, independently of phi.
    """
    inv = np.argmin(mul, axis=1)
    count = 0
    for a in class_reps(mul, inv, np.arange(len(mul))):
        subgroup = np.flatnonzero(mul[a] == mul[:, a])
        beta = (w[a, :, :] + w[:, :, a] - w[:, a, :]) % modulus
        for b in class_reps(mul, inv, subgroup):
            phases = {b: 0}
            queue = deque([b])
            consistent = True
            while queue:
                x = queue.popleft()
                for c in subgroup:
                    y = mul[mul[c, x], inv[c]]
                    phase = (phases[x] + beta[c, x] - beta[y, c]) % modulus
                    if y not in phases:
                        phases[y] = phase
                        queue.append(y)
                    elif phases[y] != phase:
                        consistent = False
            count += int(consistent)
    return count


def abelian_projector_ranks(n, vertices, stabilizer_signs):
    """Ranks on one flat Abelian orbit for all vertices and all except one.

    The orbit has n^(V-1) configurations: gauge transformations are transitive
    and the diagonal subgroup of order n fixes one configuration. In a product
    of averaged vertex projectors, the trace receives only closed shifts.
    With one vertex omitted only the identity shift closes, hence the partial
    rank is n^(V-1)/n^(V-1). With every vertex included, the n diagonal
    shifts close; each contributes its stabilizer phase on every orbit state.
    Commutativity then makes partial_rank - full_rank the rank with precisely
    the omitted vertex excited. These identities hold on any connected size.
    """
    if len(stabilizer_signs) != n or not set(stabilizer_signs) <= {-1, 1}:
        raise ValueError("expected one real stabilizer character value per element")
    dimension = n ** (vertices - 1)
    full, remainder = divmod(dimension * sum(map(int, stabilizer_signs)), n**vertices)
    if remainder or full not in (0, 1):
        raise ValueError("non-integral or invalid full projector rank")
    return full, dimension // n ** (vertices - 1)
