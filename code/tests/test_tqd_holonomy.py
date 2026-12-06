"""End-to-end class enumeration, local vertex moves and flat-sector spectroscopy."""

from fractions import Fraction
from itertools import combinations, product
import json

import numpy as np
import pytest

from tqd_holonomy.audit import RESULT, group_audit, negative_sse_word, size_audit, summary
from tqd_holonomy.cohomology import family, normalized_cocycle
from tqd_holonomy.lattice import Torus
from tqd_holonomy.torus import commuting_triples, phi


@pytest.mark.parametrize(
    "name,classes,pairs,triples,gsd",
    [
        ("Z2", 2, 4, 8, 4),
        ("Z3", 3, 9, 27, 9),
        ("Z4", 4, 16, 64, 16),
        ("S3", 6, 18, 48, 8),
        ("D4", 16, 40, 176, 22),
        ("Q8", 8, 40, 176, 22),
    ],
)
def test_rank_two_and_cyclic_subgroups(name, classes, pairs, triples, gsd):
    data = group_audit(name)
    assert data["classes"] == classes
    assert (data["commuting_pairs"], data["commuting_triples"]) == (pairs, triples)
    assert data["lattice_triple_class_checks"] == triples * classes
    assert data["outcomes"] == [
        dict(classes=classes, gsd=gsd, negative_triples=0, anomalous_pairs=0)
    ]


def test_all_rank_three_classes():
    data = group_audit("Z2^3")
    assert data["lattice_triple_class_checks"] == 128 * 512
    assert data["bar_primary_factors"] == [2] * 7
    assert data["outcomes"] == [
        dict(classes=64, gsd=22, negative_triples=168, anomalous_pairs=42),
        dict(classes=64, gsd=64, negative_triples=0, anomalous_pairs=0),
    ]
    assert data["sector_minimum_counts_per_type_III_class_L3"] == {"-27": 22, "-26": 42}


def test_named_low_rank_and_morita_presentations():
    for name, labels, expected_gsd in (
        ("Z2", [(1,)], 4),
        ("Z3", [(1,), (2,)], 9),
        ("S3", [(0, 1), (0, 2), (1, 0), (1, 1), (1, 2)], 8),
    ):
        cases = group_audit(name)["named_cases"]
        assert cases == {
            str(label): {"gsd": expected_gsd, "negative_triples": 0} for label in labels
        }
    assert group_audit("D4")["named_cases"]["Rep(H8)"] == {
        "label": [2, 0, 0],
        "gsd": 22,
        "negative_triples": 0,
    }


def walk(torus, f, w, initial, word):
    edges = initial.copy()
    inv = np.argmin(f.mul, axis=1)
    exponent = 0
    for v, h in word:
        tetrahedra = torus.vertex_move(edges, v, h, f.mul, inv)
        exponent += sum(sign * w[x, y, z] for x, y, z, sign in tetrahedra)
        assert torus.is_flat(f.mul, edges)
    return edges, exponent % f.modulus


@pytest.mark.parametrize("name,holonomies", [("S3", (1, 2)), ("D4", (2, 5)), ("Z2^3", (1, 2))])
def test_microscopic_group_action(name, holonomies):
    torus = Torus(3)
    f = family(name)
    inv = np.argmin(f.mul, axis=1)
    n = len(inv)
    frames = [0, 3, 1, 2, 2, 5, 3, 1, 4]
    state = torus.configuration(f.mul, inv, *holonomies, frames)
    w = f.generators.sum(axis=0) % f.modulus

    def holonomy(path):
        result = 0
        for u, v in zip(path, path[1:]):
            edge = state[u, v] if u < v else inv[state[v, u]]
            result = f.mul[result, edge]
        return result

    assert (holonomy([0, 1, 2, 0]), holonomy([0, 3, 6, 0])) == holonomies
    for h, k in product(range(n), repeat=2):
        for v in torus.vertices:
            assert walk(torus, f, w, state, [(v, k), (v, h)]) == walk(
                torus, f, w, state, [(v, f.mul[h, k])]
            )
    for u, v in combinations(torus.vertices, 2):
        word = [(u, 1), (v, n - 1)]
        assert walk(torus, f, w, state, word) == walk(torus, f, w, state, reversed(word))


def test_orientation_with_primitive_cube_root():
    # Six-term phases in the seven main groups happen to be real. This
    # separate control distinguishes the chosen orientation from its inverse.
    a, b = np.indices((27, 27))
    mul = sum(power * ((a // power + b // power) % 3) for power in (1, 3, 9))
    a, b, c = np.indices((27, 27, 27))
    w = (a % 3) * (b // 3 % 3) * (c // 9)
    triples = np.array([(1, 3, 9), (3, 1, 9)])
    assert list(phi(w, 3, triples)) == [1, 2]
    assert list(Torus(3).loop_chains(mul, triples) @ w.ravel() % 3) == [1, 2]


def test_coboundary_changes_local_phases_preserves_closed_walk():
    f = family("D4")
    n, m = len(f.mul), f.modulus
    eta = np.random.default_rng(37).integers(m, size=(n, n))
    eta[0, :] = eta[:, 0] = 0
    a, b, c = np.indices((n, n, n))
    delta = eta[b, c] - eta[f.mul[a, b], c] + eta[a, f.mul[b, c]] - eta[a, b]
    assert (delta % m).any()
    changed = (f.generators[0] + delta) % m
    assert normalized_cocycle(f.mul, changed, m)
    triples = commuting_triples(f.mul)
    assert not (Torus(3).loop_chains(f.mul, triples) @ delta.ravel() % m).any()
    assert np.array_equal(phi(changed, m, triples), phi(f.generators[0], m, triples))


def test_negative_matrix_element_product_of_averaged_vertices():
    example = negative_sse_word()
    assert example["encoded_triple"] == [1, 2, 4] and example["order"] == 9
    assert Fraction(example["averaged_vertex_matrix_element_product"]) == Fraction(-1, 8**9)


@pytest.mark.parametrize("size", [3, 4, 5])
def test_flat_sector_minima(size):
    data = size_audit(size)
    e0 = -3 * size**2
    assert data["phase_at_1_2_4"] == -1
    assert data["checked_triples"] == 512
    assert data["sector_minimum_counts"] == {str(e0): 22, str(e0 + 1): 42}


def test_two_remaining_vertex_projectors_as_exact_matrices():
    """Check the sector minima directly in a microscopic eight-state block.

    Average vertices 2,...,8 to define P. The eight normalized states
    P A_0^x |initial> have disjoint supports (the 0-to-1 link distinguishes
    x) and exhaust this block: the pinned subgroup acts freely and its
    eight orbits each supply one invariant state. A_0 shifts x regularly.
    For A_1^h the only matching bra has y=x+h. Its overlap is the phase
    obtained by shifting all seven pinned vertices by h to close the edges.
    The common normalization cancels the pinned subgroup average.
    """
    f = family("Z2^3")
    torus = Torus(3)
    w = f.generators[-1]
    inv = np.arange(8)
    first = np.ones((8, 8), dtype=int)  # matrices below are 8 times A_v
    for a, b in product(range(8), repeat=2):
        initial = torus.configuration(f.mul, inv, a, b, [0] * 9)
        second = np.zeros_like(first)
        for x, h in product(range(8), repeat=2):
            y = x ^ h
            word = [(0, x), *((v, h) for v in range(1, 9)), (0, y)]
            edges, exponent = walk(torus, f, w, initial, word)
            assert edges == initial
            second[y, x] = 1 - 2 * exponent
        assert np.array_equal(second.T, second)
        assert np.array_equal(second @ second, 8 * second)
        assert second.trace() == 8
        if a and b and a != b:
            # Orthogonal projectors attain one of the two remaining terms.
            # Any lower energy would satisfy all vertices and lie in P.
            assert not (first @ second).any()
        else:
            # The common +1 eigenspace attains both remaining terms.
            assert np.array_equal(first, second)


def test_published_summary_is_reproducible():
    data = summary()
    assert data["total_classes"] == 167
    assert data["classes_with_trivial_phi"] == 103
    assert json.loads(RESULT.read_text(encoding="utf-8")) == data
