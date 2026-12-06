"""Run from code/ with python -m tqd_holonomy.audit to regenerate the JSON."""

from collections import Counter
from fractions import Fraction
from functools import cache
import json
from math import gcd, prod
from pathlib import Path

import numpy as np

from .cohomology import cyclic_restrictions, family, normalized_cocycle
from .lattice import Torus
from .torus import abelian_projector_ranks, commuting_triples, phi, twisted_double_gsd


GROUPS = ("Z2", "Z3", "Z4", "S3", "D4", "Q8", "Z2^3")
RESULT = Path(__file__).parent / "results" / "holonomy_audit.json"


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def sector_energies(signs, torus):
    """One row per pair, one column per global shift on the Abelian flat orbit."""
    e0 = -len(torus.vertices) - len(torus.triangles)
    spectrum = Counter()
    for row in signs:
        full, partial = abelian_projector_ranks(len(row), len(torus.vertices), row)
        if full:
            spectrum[e0] += 1
        else:
            check(partial - full == 1, "one-defect projector has no state")
            spectrum[e0 + 1] += 1
    return {str(k): v for k, v in sorted(spectrum.items())}


@cache
def group_audit(name):
    f = family(name)
    n, m = len(f.mul), f.modulus
    triples = commuting_triples(f.mul)
    pairs = np.unique(triples[:, :2], axis=0)
    untwisted = twisted_double_gsd(f.mul, np.zeros((n, n, n), dtype=int), m)
    torus = Torus(3)
    chains = torus.loop_chains(f.mul, triples)
    check(prod(f.orders) == prod(f.factors), "class count differs from bar complex")
    signatures = set()
    outcomes = Counter()
    named = {}
    energies = None
    for label, w in f.classes():
        check(normalized_cocycle(f.mul, w, m), f"{name} {label}: cocycle identity")
        signatures.add(cyclic_restrictions(f.mul, w, m))
        phases = phi(w, m, triples)
        direct = (chains @ w.ravel()) % m
        check(np.array_equal(phases, direct), f"{name} {label}: lattice mismatch")
        check(not ((2 * phases) % m).any(), "non-real torus phase in audit")
        negative = phases != 0
        bad = len(np.unique(triples[negative, :2], axis=0))
        gsd = twisted_double_gsd(f.mul, w, m)
        check((not negative.any()) == (gsd == untwisted), "GSD equivalence failed")
        check(len(triples) - 2 * negative.sum() == n * gsd, "DW trace differs from GSD")
        key = (gsd, int(negative.sum()), bad)
        outcomes[key] += 1

        if name in ("Z2", "Z3", "S3") and any(label):
            named[str(label)] = {"gsd": gsd, "negative_triples": key[1]}
        if name == "D4":
            # Etingof–Kinser–Walton, arXiv:1906.02828, (4.33) and Ex. 5.3.
            # H8 is trivial on the central involution and all reflections,
            # nontrivial on <r>. These restrictions uniquely select its class.
            r, center, _, *reflections = cyclic_restrictions(f.mul, w, m)
            if r and not center and not any(reflections):
                check("Rep(H8)" not in named, "ambiguous Kac–Paljutkin class")
                named["Rep(H8)"] = {"label": list(label), "gsd": gsd, "negative_triples": key[1]}
        if name == "Z2^3":
            # Integer labels 1,2,4 are the three coordinate vectors.
            a, b, c = triples.T
            determinant = (a != 0) & (b != 0) & (a != b)
            determinant &= (c != 0) & (c != a) & (c != b) & (c != (a ^ b))
            check(
                np.array_equal(negative, determinant & bool(label[-1])),
                "Type-III determinant mismatch",
            )
            if label[-1]:
                signs = (1 - 2 * direct).reshape(n * n, n)
                energies = sector_energies(signs, torus)
                check(energies == {"-27": 22, "-26": 42}, "sector minimum mismatch")

    if name == "Q8":
        # H3 = C8 from the bar pivots. Every even multiple restricts to
        # order <= 2 on C4. A primitive C4 restriction proves order eight.
        rotation = cyclic_restrictions(f.mul, f.generators[0], m)[0]
        check(f.factors == (8,) and m // gcd(rotation, m) == 4, "Q8 generator order")
    else:
        check(len(signatures) == prod(f.factors), "cohomologous representatives")
    result = {
        "bar_primary_factors": list(f.factors),
        "classes": prod(f.factors),
        "commuting_pairs": len(pairs),
        "commuting_triples": len(triples),
        "untwisted_gsd": untwisted,
        "lattice_triple_class_checks": sum(outcomes.values()) * len(triples),
        "outcomes": [
            dict(classes=count, gsd=gsd, negative_triples=neg, anomalous_pairs=bad)
            for (gsd, neg, bad), count in sorted(outcomes.items())
        ],
    }
    if named:
        result["named_cases"] = named
    if energies:
        result["sector_minimum_counts_per_type_III_class_L3"] = energies
    return result


@cache
def size_audit(size):
    torus = Torus(size)
    f = family("Z2^3")
    triples = commuting_triples(f.mul)
    w = f.generators[-1]
    direct = torus.loop_chains(f.mul, triples) @ w.ravel() % 2
    check(np.array_equal(direct, phi(w, 2, triples)), "size-dependent phase mismatch")
    witness = int(direct[np.all(triples == (1, 2, 4), axis=1)].item())
    check(witness == 1, "missing negative SSE word")
    return {
        "L": size,
        "vertices": len(torus.vertices),
        "edges": len(torus.steps),
        "triangles": len(torus.triangles),
        "checked_triples": len(triples),
        "phase_at_1_2_4": 1 - 2 * witness,
        "sector_minimum_counts": sector_energies((1 - 2 * direct).reshape(64, 8), torus),
    }


def negative_sse_word():
    """Matrix-element product of nine averaged A_v, with all intermediate edges fixed."""
    f = family("Z2^3")
    torus = Torus(3)
    inv = np.arange(8)
    w = f.generators[-1]
    initial = torus.configuration(f.mul, inv, 1, 2, [0] * 9)
    state, weight = initial, Fraction(1)
    for v in torus.vertices:
        targets = []
        for h in range(8):
            edges = state.copy()
            terms = torus.vertex_move(edges, v, h, f.mul, inv)
            exponent = sum(sign * w[x, y, z] for x, y, z, sign in terms)
            targets.append((edges, 1 - 2 * int(exponent % 2)))
        target, _ = targets[4]
        amplitude = sum(sign for edges, sign in targets if edges == target)
        check(state != target and torus.is_flat(f.mul, target), "invalid SSE step")
        weight *= Fraction(amplitude, 8)
        state = target
    check(state == initial, "SSE word failed to close")
    return {
        "L": 3,
        "encoded_triple": [1, 2, 4],
        "order": len(torus.vertices),
        "averaged_vertex_matrix_element_product": str(weight),
        "thermal_prefactor": "beta^9 / 9!",
    }


def summary():
    groups = {name: group_audit(name) for name in GROUPS}
    outcomes = [row for g in groups.values() for row in g["outcomes"]]
    return {
        "total_classes": sum(g["classes"] for g in groups.values()),
        "classes_with_trivial_phi": sum(
            r["classes"] for r in outcomes if not r["negative_triples"]
        ),
        "L3_class_triple_comparisons": sum(
            g["lattice_triple_class_checks"] for g in groups.values()
        ),
        "groups": groups,
        "torus": "Flat HWW edge basis, periodic L x L square grid with two triangles per cell, unit couplings.",
        "twisted_Rep_S3_label": [0, 1],
        "H8_identification": "D4 pointed presentation, cyclic restrictions in https://arxiv.org/abs/1906.02828 (4.33), Example 5.3.",
        "shackleton_low_rank_classes": "All nonzero labels in Z2, Z3, S3 (Section VII, https://arxiv.org/abs/2509.03708).",
        "pure_type_III_lattice": [size_audit(size) for size in (3, 4, 5)],
        "pure_type_III_negative_sse_word": negative_sse_word(),
    }


if __name__ == "__main__":
    data = summary()
    RESULT.parent.mkdir(exist_ok=True)
    RESULT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {data['total_classes']} cohomology classes; wrote {RESULT}")
