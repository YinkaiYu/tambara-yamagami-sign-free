from itertools import product
from math import prod

import numpy as np
import pytest

from audit import models
from cycles import balance, graph, matrix_defect, shortest_negative
from exact_ed import certify, fibonacci_exact
from fusion import Category
from honeycomb import Honeycomb, algebra, hexagon, local_extension, refined_embedding, spectrum
from ising_exact import exact_faces, rotation_certificate
from rotations import OneEdge, ProductProbe, haar
from semion import Triangular


@pytest.fixture(scope="module")
def ed():
    return list(models())


@pytest.mark.parametrize("name", ["Fibonacci", "Ising"])
def test_associator(name):
    cat = Category(name)
    assert cat.pentagon() < 1e-14
    for a, b, c, d in product(cat.labels, repeat=4):
        left = [e for e in cat.fuse(a, b) if d in cat.fuse(e, c)]
        right = [f for f in cat.fuse(b, c) if d in cat.fuse(a, f)]
        if left:
            m = np.array([[cat.F(a, b, c, d, e, f) for f in right] for e in left])
            np.testing.assert_allclose(m @ m.T, np.eye(len(left)), atol=1e-14, rtol=0)


@pytest.mark.parametrize(
    "idx,dim,counts,length",
    [
        (0, 175, [4, 4, 54, 64, 49], 3),
        (1, 528, [9, 4, 150, 196, 169], 4),
        (2, 36, [9, 2, 25], 4),
        (3, 10, [9, 1], 3),
    ],
)
def test_ed_and_shortest_cycles(ed, idx, dim, counts, length):
    cat, g, s, p = ed[idx]
    assert len(s) == dim and len(p) == g.lx * g.ly
    for m in p:
        assert m.shape == (dim, dim)
        assert np.max(abs(m - m.T)) < 1e-14
        assert np.max(abs(m @ m - m)) < 1e-14
        assert min(m.diagonal()) >= 0
    if len(p) > 1:
        assert max(algebra(p)) < 1e-14
    levels, residual = spectrum(p)
    assert levels == dict(zip(range(-len(p), 1), counts))
    assert residual < 3e-14
    for terms in [[m] for m in p] + [p, [sum(p)]]:
        adj = graph(terms)
        path = shortest_negative(adj)
        assert len(path) == length and not balance(adj)[2]
        assert all(v == path[(j + 1) % length][0] for j, (_, v, _) in enumerate(path))
        assert prod(terms[k][v, u] for u, v, k in path) < 0
    if idx == 2:
        assert len(Honeycomb(2, 1).states(cat)) == dim


def test_appendix_and_tension(ed):
    cat, g, s, p = ed[0]
    assert g.faces[0] == ((0, 4, 5, 9, 10, 2), (1, 8, 3, 7, 11, 6))
    assert (len(g.vertices), g.nedges, len(g.faces)) == (8, 12, 4)
    ids = [s.index(tuple(map(int, z))) for z in ("000101110111", "101110110111", "101111110111")]
    w = [p[0][v, u] for u, v in zip(ids, ids[1:] + ids[:1])]
    phi = cat.dims[1]
    np.testing.assert_allclose(
        w, np.array([-1 / phi, phi**-1.5, phi**-1.5]) / cat.total_d2, rtol=0, atol=1e-15
    )
    assert abs(prod(w) + phi**-4 / cat.total_d2**3) < 1e-17
    terms = [np.diag(0.37 * (np.array(s)[:, e] == 0)) for e in range(g.nedges)]
    assert max(np.max(abs(p[0] @ t - t @ p[0])) for t in terms) > 0.01
    for matrices in (p, [sum(p)]):
        with_tension = p + terms if len(matrices) > 1 else [sum(p) + sum(terms)]
        assert graph(matrices) == graph(with_tension)
        assert len(shortest_negative(graph(with_tension))) == 3


def test_folded_isometries(ed):
    cat, f, s, p = ed[1]
    _, g, t, q = ed[2]
    _, _, z, b = ed[3]
    rows = refined_embedding(cat, g, f, s)
    w = cat.total_d2 * p[1] @ p[3][:, rows]
    assert abs(np.trace(p[1] @ p[3]) - len(t)) < 1e-14
    assert np.max(abs(w.T @ w - np.eye(len(t)))) < 1e-14
    for i in range(2):
        assert np.max(abs(p[2 * i] @ w - w @ q[i])) < 1e-14
    rows = [t.index((a, b, c, c, 0, c)) for a, b, c in z]
    w = np.sqrt(cat.total_d2) * q[1][:, rows]
    assert abs(q[1].trace() - len(z)) < 1e-14
    assert np.max(abs(w.T @ w - np.eye(len(z)))) < 1e-14
    assert np.max(abs(q[0] @ w - w @ b[0])) < 1e-14


def test_integer_field_and_rotated_certificates(ed):
    fib, den = fibonacci_exact()
    t = ed[0][0].dims[1] ** -0.5
    for coeff, m in zip(fib, ed[0][-1]):
        exact = sum(t**k * a.toarray() for k, a in enumerate(coeff)) / den
        np.testing.assert_allclose(exact, m, rtol=0, atol=1e-15)
    assert certify(fib, den, (1, 0, -1, 0))[1] == spectrum(ed[0][-1])[0]
    for idx, (g, s, p, den) in enumerate(exact_faces(), start=1):
        _, _, states, floats = ed[idx]
        assert states == s
        for (a, b), m in zip(p, floats):
            exact = (a.toarray() + np.sqrt(2) * b.toarray()) / den
            np.testing.assert_allclose(m, exact, atol=1e-15, rtol=0)
        assert certify(p, den, (2, 0))[1] == spectrum(floats)[0]
        if idx == 2:
            assert rotation_certificate(g, s, p, "YYIYYI") == [
                (112, 702, 0, 72),
                (168, 686, 0, 112),
                (544, 462, 144, 504),
            ]
        if idx == 3:
            assert rotation_certificate(g, s, p, "YYY") == [
                (3, 24, 0, 0),
                (7, 23, 0, 0),
                (11, 23, 0, 0),
            ]


@pytest.mark.parametrize("idx", [0, 2, 3])
def test_single_edge_obstruction(ed, idx):
    cat, g, s, p = ed[idx]
    if idx == 0:
        valid, original = s, p
        s, p = local_extension(cat, g)
        ids = [s.index(z) for z in valid]
        for local, physical in zip(p, original):
            np.testing.assert_array_equal(local[np.ix_(ids, ids)], physical)
    d = len(cat.dims)
    rng = np.random.default_rng(12)
    for edge in range(g.nedges):
        one = OneEdge(s, p, edge, d)
        u = haar(d, "full", rng)
        for terms in (p, [sum(p)]):
            path = one.protected_cycle(terms)
            assert path is not None
            nodes = [a for a, _, _ in path]
            probes = []
            factor = 1.0
            for a in nodes:
                state = list(s[a])
                row = u[state[edge]]
                state[edge] = int(np.argmax(abs(row)))
                factor *= abs(row[state[edge]]) ** 2
                probes.append(state)
            us = [np.eye(d)] * g.nedges
            us[edge] = u
            rotated = ProductProbe(s, terms, probes).rotated(us)
            old = prod(terms[k][v, a] for a, v, k in path)
            new = prod(rotated[k][(j + 1) % len(nodes), j] for j, (_, _, k) in enumerate(path))
            assert old < 0 and factor >= d ** -len(path) - 1e-14
            assert abs(new - old * factor) < 1e-15


def test_complex_balance_and_parallel_edges():
    m = np.array([[0, 1], [1, 0.0]])
    assert len(shortest_negative(graph([m, -m]))) == 2
    z = np.exp(1j * np.array([0.3, 0.4, -0.6]))
    balanced = z[:, None] * z[None, :].conj()
    for expected in (True, False):
        assert bool(balance(graph([balanced]))[2]) == expected
        assert (matrix_defect([balanced]) < 1e-9) == expected
        balanced[1, 0] *= 1j
        balanced[0, 1] = balanced[1, 0].conjugate()


def test_product_symmetry_constraints(ed):
    for cat, g, states, _ in ed:
        s = np.array(states)
        for e in range(g.nedges):
            counts = np.bincount(s[:, e])
            if cat.name == "Fibonacci":
                assert counts[0] != counts[1]
            else:
                assert counts[0] == counts[1] != counts[2]
        if cat.name == "Ising":
            for vertex in g.vertices:
                triples = set(map(tuple, s[:, vertex]))
                assert {t for t in triples if 2 not in t} == {
                    (0, 0, 0),
                    (0, 1, 1),
                    (1, 0, 1),
                    (1, 1, 0),
                }


def test_vertex_term_cycle_after_strip_rotation(ed):
    cat, g, _, _ = ed[2]
    y = np.array([[1, 1, 0], [1j, -1j, 0], [0, 0, np.sqrt(2)]]) / np.sqrt(2)
    us = [y if k == "Y" else np.eye(3) for k in "YYIYYI"]
    pair = [tuple(map(int, z)) for z in ("000001", "110001")]
    weights = []
    for i, j, k in g.vertices[:2]:
        states = [s for s in product(cat.labels, repeat=6) if s[k] in cat.fuse(s[i], s[j])]
        (m,) = ProductProbe(states, [np.eye(len(states))], pair).rotated(us)
        weights.append(m[1, 0])
    np.testing.assert_allclose(weights, [0.5, -0.5], rtol=0, atol=1e-15)


@pytest.mark.parametrize(
    "length,full,n,directed,negative", [(2, True, 512, 4096, 1280), (3, False, 1024, 18432, 4608)]
)
def test_semion(length, full, n, directed, negative):
    lattice = Triangular(length)
    adj = lattice.graph(full, J=0.4)
    assert len(adj) == n and sum(map(len, adj)) == directed
    assert sum(z < 0 for row in adj for _, _, z in row) == negative
    assert balance(adj) == (4, 0, True)
    for i, row in enumerate(adj):
        for j, k, z in row:
            assert (i, k, z) in adj[j]
    # Independent flatness count for the unquotiented four-site torus.
    if full:
        exhaustive = {
            t
            for t in range(1 << len(lattice.bonds))
            if all((t & tri).bit_count() % 2 == 0 for tri in lattice.triangles)
        }
        assert exhaustive == set(lattice.flat_fields())


@pytest.mark.parametrize("idx", [0, 1])
def test_local_witness_on_larger_honeycomb(ed, idx):
    cat, small, s, p = ed[idx]
    path = shortest_negative(graph(p[:1]))
    rim = small.faces[0][0]
    for length in (4, 5):
        g = Honeycomb(length, length)
        boundary = g.faces[0][0]
        base = [0] * g.nedges
        for link in (boundary[2], boundary[4]):
            (neighbor,) = [r for r, _ in g.faces[1:] if link in r]
            for e in neighbor:
                base[e] = len(cat.dims) - 1
        patch = []
        for u, _, _ in path:
            state = base.copy()
            for small_e, large_e in zip(rim, boundary):
                state[large_e] = s[u][small_e]
            assert all(state[k] in cat.fuse(state[i], state[j]) for i, j, k in g.vertices)
            patch.append(tuple(state))
        m = hexagon(cat, patch, g.faces[0])
        np.testing.assert_allclose(
            [m[(j + 1) % len(path), j] for j in range(len(path))],
            [p[k][v, u] for u, v, k in path],
            rtol=0,
            atol=1e-15,
        )
