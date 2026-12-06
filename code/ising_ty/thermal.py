"""Full product-space ED, grade-fiber dimensions and positive trace exponential."""

from collections import Counter, defaultdict
from math import sqrt

import numpy as np
from scipy.sparse import csr_matrix, eye
from scipy.sparse.csgraph import connected_components

from honeycomb import Honeycomb
from .microscopic import matrices, oriented_parts, projector


def boundary_masks(lat):
    masks = []
    for rim, _ in lat.faces:
        b = 0
        for edge in rim:
            b ^= 1 << edge
        masks.append(b)
    return masks


def winding(lat, x):
    # Number of occupied edges crossing each wrap of the primal lattice.
    ax = sum((x >> lat.edge(0, y, 1)) & 1 for y in range(lat.ly)) % 2
    ay = sum((x >> lat.edge(u, 0, 2)) & 1 for u in range(lat.lx)) % 2
    return ax + 2 * ay


def trace_integer(value):
    n = int(np.rint(value.real))
    if abs(value - n) > 1e-9:
        raise ArithmeticError(f"nonintegral fiber trace {value}")
    return n


def sum_selected(mask, weights, size):
    weights = np.broadcast_to(np.asarray(weights, dtype=float), (size,))
    return sum(w * ((mask >> j) & 1) for j, w in enumerate(weights))


class Space:
    """Store sparse plaquettes only on the union of their local supports."""

    def __init__(self, cat, lx, ly):
        self.cat = cat
        self.lat = lat = Honeycomb(lx, ly)
        self.np = len(lat.faces)
        self.edges = lat.nedges
        self.flip = boundary_masks(lat)
        base = cat.n + 1
        self.dimension = base**self.edges
        ids = np.arange(self.dimension)
        digits = np.array(
            [(ids // base**i) % base for i in range(self.edges)], dtype=np.uint8
        ).T
        valid = np.zeros((base, base, base), bool)
        for i in cat.labels:
            for k in cat.labels:
                valid[i, list(cat.fuse(i, k)), k] = True
        self.q = sum(
            valid[digits[:, i], digits[:, j], digits[:, k]].astype(int) << v
            for v, (i, j, k) in enumerate(lat.vertices)
        )
        self.x = (digits == cat.n).astype(np.int32) @ (
            1 << np.arange(self.edges, dtype=np.int32)
        )
        good = []
        for rim, legs in lat.faces:
            incident = {
                tuple(sorted((rim[i - 1], r, legs[i]))) for i, r in enumerate(rim)
            }
            bits = sum(
                1 << v
                for v, t in enumerate(lat.vertices)
                if tuple(sorted(t)) in incident
            )
            good.append((self.q & bits) == bits)
        self.support = ids[np.any(good, axis=0)]
        back = np.full(self.dimension, -1)
        back[self.support] = np.arange(len(self.support))
        self.good = sum(g.astype(int) << p for p, g in enumerate(good))
        self.ops = []
        if lx == 1:
            states, folded = matrices(cat, lx, ly)
            loc = back[np.asarray(states) @ (base ** np.arange(self.edges))]
            assert len(states) == len(self.support)
        for p, g in enumerate(good):
            if lx == 1:
                ops = folded[p]
            else:
                loc = back[ids[g]]
                subset = list(map(tuple, digits[g].tolist()))
                ops = oriented_parts(cat, subset, lat.faces[p], hw=True)
            assembled = []
            for op in ops:
                c = op.tocoo()
                assembled.append(
                    csr_matrix(
                        (c.data, (loc[c.row], loc[c.col])),
                        shape=(len(self.support),) * 2,
                    )
                )
            self.ops.append(assembled)

    def spectrum(self, h, K, admissible=False, J=1.0):
        """Independent microscopic spectral measure of H, sum V_e and sum B_p."""
        z = (
            self.edges
            - 2 * np.array([i.bit_count() for i in range(1 << self.edges)])[self.x]
        )
        q = np.array([i.bit_count() for i in range(1 << (2 * self.np))])[self.q]
        selected = (q == 2 * self.np) if admissible else np.ones(self.dimension, bool)
        frozen = (self.good == 0) & selected
        vertex = sum_selected(self.q, K, 2 * self.np)
        counts = Counter(zip(vertex[frozen].tolist(), z[frozen].tolist()))
        records = [
            (-nv - h * zz, zz, 0.0, weight) for (nv, zz), weight in counts.items()
        ]
        ind = np.flatnonzero(selected[self.support])
        local = [projector(self.cat, ops)[ind, :][:, ind] for ops in self.ops]
        p = sum(j * b for j, b in zip(np.broadcast_to(J, (self.np,)), local)).tocsr()
        unweighted = sum(local)
        # Eliminate exact-zero cancellations left by root-of-unity roundoff.
        p.data[abs(p.data) < 1e-13] = 0
        p.eliminate_zeros()
        nc, labels = connected_components(p, directed=False)
        z, vertex = z[self.support[ind]], vertex[self.support[ind]]
        groups = defaultdict(list)
        for i, k in enumerate(labels):
            groups[k].append(i)
        for idx in groups.values():
            if len(idx) == 1:
                i = idx[0]
                bp = p[i, i].real
                records.append(
                    (-vertex[i] - h * z[i] - bp, z[i], unweighted[i, i].real, 1)
                )
                continue
            bp = p[idx, :][:, idx].toarray()
            H = -bp - np.diag(vertex[idx] + h * z[idx])
            val, vec = np.linalg.eigh(H)
            zv = z[idx] @ abs(vec) ** 2
            bv = np.sum(vec.conj() * (unweighted[idx, :][:, idx] @ vec), axis=0).real
            records.extend(zip(val, zv, bv, np.ones(len(val))))
        return np.array(records, dtype=float)

    def fibers(self):
        """Rank of each good-face group-average projector or its complement."""
        cat = self.cat
        q, x = self.q[self.support], self.x[self.support]
        groups = defaultdict(list)
        for i, key in enumerate(zip(q.tolist(), x.tolist())):
            groups[key].append(i)
        av = [sum(op[: cat.n]) / cat.n for op in self.ops]
        W = eye(len(q), format="csr")
        for op in self.ops:
            W = W @ (op[cat.n] / sqrt(cat.n))
        diag = W.diagonal()
        # Key is (vertex syndrome, active mask, initial grade).
        frozen = self.good == 0
        fibers = Counter(
            (qq, 0, xx)
            for qq, xx in zip(self.q[frozen].tolist(), self.x[frozen].tolist())
        )
        holonomy = {}
        for (qq, xx), idx in groups.items():
            good = self.good[self.support[idx[0]]]
            I = np.eye(len(idx))
            prods = {0: I}
            for p, avg in enumerate(av):
                if good >> p & 1:
                    A = avg[idx, :][:, idx].toarray()
                    prods = {
                        mask | bit: new
                        for mask, old in prods.items()
                        for bit, new in [(0, old @ (I - A)), (1 << p, old @ A)]
                    }
            for mask, proj in prods.items():
                rank = trace_integer(np.trace(proj))
                if rank:
                    fibers[qq, mask, xx] = rank
                    if mask == (1 << self.np) - 1:
                        holonomy[xx] = trace_integer(diag[idx].sum())
        if sum(fibers.values()) != self.dimension:
            raise ArithmeticError("fiber enumeration lost microscopic states")
        return fibers, holonomy


def thermal(records, beta, space):
    E, z, B, weight = records.T
    w = np.exp(-np.longdouble(beta) * E) * weight
    Z = w.sum()
    prob = w / Z
    e = prob @ E
    return dict(
        Z=float(Z),
        E=float(e),
        z=float(prob @ z / space.edges),
        B=float(prob @ B / space.np),
        Cv=float(beta**2 * (prob @ (E - e) ** 2)),
    )


def reduced_blocks(space, fibers, wtrace):
    """Compress identical positive permutation representations by their multiplicity."""
    seen = set()
    blocks = Counter()
    for (q, mask, x), m in fibers.items():
        if (q, mask, x) in seen:
            continue
        active = [p for p in range(space.np) if mask >> p & 1]
        exceptional = len(active) == space.np
        independent = active[:-1] if exceptional else active
        orbit = [x]
        for p in independent:
            orbit += [g ^ space.flip[p] for g in orbit]
        assert len(set(orbit)) == len(orbit)
        for g in orbit:
            key = q, mask, g
            assert fibers[key] == m
            seen.add(key)
        z = tuple(space.edges - 2 * g.bit_count() for g in orbit)
        # Each fixed point of W gives one ordinary orbit. Each transposition
        # gives one double cover, on which the last face also flips the sheet.
        t = wtrace[x] if exceptional else m
        assert 0 <= t <= m and (m - t) % 2 == 0
        blocks[q.bit_count(), len(active), z, exceptional, False] += t
        if m > t:
            blocks[q.bit_count(), len(active), z, exceptional, True] += (m - t) // 2
    return blocks


def positive_trace(space, blocks, beta, h, K):
    """Direct nonnegative matrix-power SSE, summed through roundoff convergence."""
    result = np.longdouble(0)
    shift = abs(h) * space.edges
    for (q, d, z, exceptional, double), mult in blocks.items():
        if not mult:
            continue
        v = np.array(z * (2 if double else 1), dtype=np.longdouble)
        n = len(v)
        pref = np.exp(np.longdouble(beta) * (K * q + d / 2 - shift))
        if not d:
            result += pref * mult * np.exp(np.longdouble(beta) * (h * v[0] + shift))
            continue
        A = np.diag(h * v + shift)
        ids = np.arange(n)
        for p in range(d - int(exceptional)):
            A[ids, ids ^ (1 << p)] += 0.5
        if exceptional:
            A[ids, ids ^ (n - 1)] += 0.5
        A *= beta
        term = np.eye(n, dtype=np.longdouble)
        total = np.trace(term)
        for k in range(1, 1000):
            term = term @ A / k
            total += np.trace(term)
            # Bound entire remaining geometric tail by infinity norm.
            ratio = np.max(np.sum(A, axis=1)) / (k + 1)
            if (
                ratio < 0.5
                and n * np.max(np.sum(term, axis=1)) * ratio / (1 - ratio)
                < 2e-19 * total
            ):
                break
        else:
            raise ArithmeticError("unconverged exponential")
        result += pref * mult * total
    return float(result)
