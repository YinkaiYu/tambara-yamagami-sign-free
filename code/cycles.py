"""Signed and complex transition graphs of the SSE weight operators -H_b."""

from collections import deque

import numpy as np


def graph(matrices, tol=1e-12):
    """Off-diagonal adjacency (neighbor, term, phase), retaining parallel edges."""
    adj = [[] for _ in matrices[0]]
    for term, matrix in enumerate(matrices):
        if not np.allclose(matrix, matrix.T.conj(), atol=tol, rtol=0):
            raise ValueError("Non-Hermitian weight operator")
        i, j = np.nonzero(np.triu(np.abs(matrix) > tol, 1))
        for u, v in zip(i.tolist(), j.tolist()):
            z = matrix[v, u]
            phase = z / abs(z)
            adj[u].append((v, term, phase))
            adj[v].append((u, term, phase.conjugate()))
    return adj


def balance(adj, tol=1e-9):
    """Transport phases along a forest and test every transition against it."""
    phases = {}
    components = 0
    defect = 0.0
    for root in range(len(adj)):
        if root in phases:
            continue
        components += 1
        phases[root] = 1
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, _, z in adj[u]:
                prediction = phases[u] * z
                if v not in phases:
                    phases[v] = prediction
                    queue.append(v)
                defect = max(defect, abs(phases[v] - prediction))
    return components, float(defect), defect < tol


def matrix_defect(matrices, tol=1e-7):
    """Maximum phase disagreement on a spanning forest, with an amplitude cutoff."""
    size = len(matrices[0])
    ref = np.zeros((size, size), dtype=complex)
    for m in matrices:
        np.copyto(ref, m, where=abs(m) > abs(ref))
    np.fill_diagonal(ref, 0)
    phases = np.zeros(size, dtype=complex)
    for root in range(size):
        if phases[root]:
            continue
        phases[root] = 1
        queue = deque([root])
        while queue:
            u = queue.popleft()
            children = np.flatnonzero((phases == 0) & (abs(ref[:, u]) > tol))
            z = ref[children, u]
            phases[children] = phases[u] * z / abs(z)
            queue.extend(children)
    gauge = phases[:, None] * phases[None, :].conj()
    worst = 0.0
    for m in matrices:
        mask = abs(m) > tol
        np.fill_diagonal(mask, False)
        z = m[mask]
        worst = max(worst, np.max(abs(z / abs(z) - gauge[mask]), initial=0.0))
    return float(worst)


def shortest_negative(adj):
    """All-roots BFS in the two-sheet sign cover. Return (u,v,term) steps."""
    neighbors = []
    for row in adj:
        if any(abs(z.imag) > 1e-12 for _, _, z in row):
            raise ValueError("Sign-cover search requires real transition weights")
        neighbors.append([(v, term, int(z.real < 0)) for v, term, z in row])
    best = None
    for root in range(len(adj)):
        start = 2 * root
        parent = {start: None}
        queue = deque([(start, 0)])
        while queue:
            node, depth = queue.popleft()
            if best and depth + 1 >= len(best):
                break
            for v, term, neg in neighbors[node // 2]:
                nxt = 2 * v + ((node % 2) ^ neg)
                if nxt in parent:
                    continue
                parent[nxt] = (node, term)
                if nxt == start + 1:
                    path = []
                    while nxt != start:
                        prev, label = parent[nxt]
                        path.append((prev // 2, nxt // 2, label))
                        nxt = prev
                    best = path[::-1]
                    queue.clear()
                    break
                queue.append((nxt, depth + 1))
    return best
