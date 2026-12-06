"""Edge rotations of the zero extension of a constrained weight operator.

The embedding uses an honest tensor-product space, with a zero block on
vertex defects. No projected rotation is treated as a unitary.
"""

from itertools import product

import numpy as np
from scipy.linalg import block_diag, expm
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.stats import unitary_group

from cycles import graph, shortest_negative


def violation(values):
    """Squared distance to the nonnegative real axis."""
    return np.minimum(values.real, 0) ** 2 + values.imag**2


class OneEdge:
    def __init__(self, states, matrices, edge, d):
        self.d = d
        other = [s[:edge] + s[edge + 1 :] for s in states]
        envs, env = np.unique(other, axis=0, return_inverse=True)
        self.unique = np.bincount(env, minlength=len(envs))[env] == 1
        blocks = {}
        labels = np.array(states)[:, edge]
        for k, m in enumerate(matrices):
            for i, j in zip(*np.nonzero(abs(m) > 1e-14)):
                key = (k, env[i], env[j])
                if key not in blocks:
                    blocks[key] = np.zeros((d, d))
                blocks[key][labels[i], labels[j]] = m[i, j]
        raw = np.stack(list(blocks.values()))
        on_diag = np.array([a == b for _, a, b in blocks])
        self.blocks, self.weights, self.diag = [], [], []
        for flag in (False, True):
            unique, counts = np.unique(raw[on_diag == flag], axis=0, return_counts=True)
            self.blocks.extend(unique)
            self.weights.extend(counts)
            self.diag.extend([flag] * len(counts))
        self.blocks = np.array(self.blocks)
        self.weights = np.array(self.weights)
        self.diag = np.array(self.diag)
        self.norm2 = np.sum(raw**2)

    def loss(self, u):
        rotated = u.conj().T @ self.blocks @ u
        for k in range(self.d):
            rotated[self.diag, k, k] = 0
        return float(self.weights @ violation(rotated).sum(axis=(1, 2)) / self.norm2)

    def protected_cycle(self, matrices):
        keep = np.flatnonzero(self.unique)
        restricted = [m[np.ix_(keep, keep)] for m in matrices]
        path = shortest_negative(graph(restricted))
        if path:
            return [(int(keep[u]), int(keep[v]), k) for u, v, k in path]
        return None


def unitary(params, d, group):
    """Exponential of a general Hermitian generator, or its 2+1 subalgebra."""
    n = 2 if group == "block" else d
    h = np.diag(params[:n]).astype(complex)
    it = iter(params[n:])
    for a in range(n):
        for b in range(a):
            h[a, b] = next(it) + 1j * next(it)
            h[b, a] = h[a, b].conj()
    u = expm(1j * h)
    return block_diag(u, np.exp(1j * next(it))) if group == "block" else u


def haar(d, group, rng):
    if group == "block":
        return block_diag(unitary_group.rvs(2, random_state=rng), np.exp(2j * np.pi * rng.random()))
    return unitary_group.rvs(d, random_state=rng)


def special(d):
    choices = {"identity": np.eye(d)}
    h = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    choices["Hadamard"] = h if d == 2 else block_diag(h, 1)
    if d == 3:
        choices["sigma phase"] = np.diag([1, 1, np.exp(0.37j)])
    return choices


class ProductProbe:
    """Exact principal submatrices in selected rotated product states."""

    def __init__(self, states, matrices, probes):
        self.states, self.probes = np.array(states), np.array(probes)
        self.matrices = [csr_matrix(m) for m in matrices]

    def rotated(self, unitaries):
        w = np.ones((len(self.states), len(self.probes)), dtype=complex)
        for e, u in enumerate(unitaries):
            w *= u[self.states[:, e, None], self.probes[None, :, e]]
        return [w.conj().T @ (m @ w) for m in self.matrices]

    def loss(self, unitaries):
        mats = self.rotated(unitaries)
        denom = sum(np.vdot(m, m).real for m in mats)
        for m in mats:
            np.fill_diagonal(m, 0)
        return float(sum(violation(m).sum() for m in mats) / max(denom, 1e-300))

    def walk_loss(self, unitaries):
        """Normalized deficit of four-step closed weights; diagonal steps allowed."""
        mats = self.rotated(unitaries)
        unsigned = sum(abs(m) for m in mats)
        signed = sum(mats)
        unsigned2, signed2 = unsigned @ unsigned, signed @ signed
        total = np.vdot(unsigned2, unsigned2).real
        return float(1 - np.vdot(signed2, signed2).real / max(total, 1e-300))


def probe_states(states, d, rng, count):
    all_states = list(product(range(d), repeat=len(states[0])))
    if len(all_states) <= count:
        return all_states

    def sample(pool, n):
        return [pool[i] for i in rng.choice(len(pool), min(n, len(pool)), replace=False)]

    return list(dict.fromkeys(sample(states, count // 2) + sample(all_states, count - count // 2)))


def optimize_one(loss, d, group, rng, starts, maxiter=80):
    """Multistart search, with independent general Hermitian generators."""
    n = 5 if group == "block" else d * d
    best = (np.inf, None)
    for _ in range(starts):
        x = rng.normal(size=n)
        fit = minimize(
            lambda v: loss(unitary(v, d, group)),
            x,
            method="L-BFGS-B",
            options={"maxiter": maxiter, "ftol": 1e-13, "gtol": 1e-8},
        )
        if fit.fun < best[0]:
            best = (fit.fun, unitary(fit.x, d, group))
    return best
