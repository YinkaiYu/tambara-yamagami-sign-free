"""Rebuild the spectra and witnesses. Run 'uv run python audit.py [rotations]'."""

import sys
from itertools import product
from math import prod

import numpy as np
from scipy.optimize import minimize

from cycles import balance, graph, matrix_defect, shortest_negative
from exact_ed import certify, fibonacci_exact
from fusion import Category
from honeycomb import (
    Honeycomb,
    algebra,
    hexagon,
    local_extension,
    one_cell_face,
    spectrum,
    thin_faces,
)
from ising_exact import exact_faces, rotation_certificate
from rotations import OneEdge, ProductProbe, haar, optimize_one, probe_states, special, unitary
from semion import Triangular


def models():
    fine, thin, cell = Honeycomb(2, 2), Honeycomb(1, 2), Honeycomb(1, 1)
    for name in ("Fibonacci", "Ising"):
        cat = Category(name)
        states = fine.states(cat)
        matrices = [hexagon(cat, states, f) for f in fine.faces]
        yield cat, fine, states, matrices
        if name == "Ising":
            strips = thin_faces(cat, thin, fine, states, matrices)
            small = thin.states(cat)
            yield cat, thin, small, strips
            yield cat, cell, cell.states(cat), [one_cell_face(cat, thin, small, strips)]


def cycle_summary(matrices):
    adj = graph(matrices)
    path = shortest_negative(adj)
    return (
        sum(map(len, adj)) // 2,
        balance(adj)[:2],
        path,
        prod(matrices[k][v, u] for u, v, k in path) if path else None,
    )


def single_edge_search(states, matrices, d, rng):
    for group in ("full", "block") if d == 3 else ("full",):
        samples, fits, fixed, protected, summed = [], [], [], [], []
        for e in range(len(states[0])):
            one = OneEdge(states, matrices, e, d)
            for name, u in special(d).items():
                fixed.append((name, one.loss(u)))
            samples.extend(one.loss(haar(d, group, rng)) for _ in range(32))
            fits.append(optimize_one(one.loss, d, group, rng, starts=3)[0])
            for target, terms in ((protected, matrices), (summed, [sum(matrices)])):
                path = one.protected_cycle(terms)
                if path is None:
                    raise ArithmeticError("No protected cycle found")
                target.append(float(prod(terms[k][v, u] for u, v, k in path)))
        print(
            "one edge",
            group,
            "haar min",
            min(samples),
            "fit range",
            min(fits),
            max(fits),
            "special minima",
            {key: min(v for k, v in fixed if k == key) for key, _ in fixed},
            "protected and summed weights",
            set(np.round(protected, 12)),
            set(np.round(summed, 12)),
            flush=True,
        )


def product_search(states, matrices, physical, d, rng):
    edges = len(states[0])
    training = probe_states(physical, d, rng, 44)
    heldout = probe_states(physical, d, rng, 144)
    # Include a known physical witness at the identity in both sets.
    indices = [states.index(z) for z in physical]
    projected = [m[np.ix_(indices, indices)] for m in matrices]
    known = [physical[u] for u, _, _ in shortest_negative(graph(projected))]
    train = ProductProbe(states, matrices, list(dict.fromkeys(training + known)))
    valid = ProductProbe(states, matrices, list(dict.fromkeys(heldout + known)))

    for group in ("full", "block") if d == 3 else ("full",):
        for independent in (False, True):
            scores, defects = [], []
            for _ in range(24):
                us = (
                    [haar(d, group, rng) for _ in range(edges)]
                    if independent
                    else [haar(d, group, rng)] * edges
                )
                scores.append(train.loss(us))
                defects.append(matrix_defect(valid.rotated(us)))
            print(
                "product",
                group,
                "independent" if independent else "shared",
                "Haar",
                "samples",
                len(scores),
                "min training loss",
                min(scores),
                "min validation defect",
                min(defects),
                flush=True,
            )
        for name, loss in (("stoquastic", train.loss), ("four-step", train.walk_loss)):
            value, u = optimize_one(
                lambda a: loss([a] * edges), d, group, rng, starts=2, maxiter=45
            )
            print(
                "product",
                group,
                name,
                "shared fit",
                value,
                "defect",
                matrix_defect(valid.rotated([u] * edges)),
                flush=True,
            )
            # Start the independent-site search from the shared optimum, perturbing
            # every factor. A coordinate sweep visits each edge once.
            n = 5 if group == "block" else d * d
            us = [u @ unitary(rng.normal(scale=0.12, size=n), d, group) for _ in range(edges)]
            for e in range(edges):
                base = us[e]

                def objective(x):
                    us[e] = base @ unitary(x, d, group)
                    return loss(us)

                fit = minimize(
                    objective,
                    np.zeros(n),
                    method="L-BFGS-B",
                    options={"maxiter": 12, "ftol": 1e-11},
                )
                us[e] = base @ unitary(fit.x, d, group)
            print(
                "product",
                group,
                name,
                "independent fit",
                loss(us),
                "defect",
                matrix_defect(valid.rotated(us)),
                flush=True,
            )


def discrete_patterns(states, matrices):
    """A failed principal-submatrix check rejects a basis. Verify survivors in full."""
    edges = len(states[0])
    dimension = 3**edges
    options = special(3)
    ihy = (options["identity"], options["Hadamard"], np.diag([1, 1j, 1]) @ options["Hadamard"])
    probe = ProductProbe(states, matrices, states)
    wins = []
    size = min(3, edges) if edges == 12 else edges
    for pattern in product(range(3), repeat=size):
        pattern = pattern * (edges // size)
        us = [ihy[x] for x in pattern]
        if matrix_defect(probe.rotated(us)) > 1e-7:
            continue
        if dimension > 729:
            raise ArithmeticError("Larger-volume candidate needs full-space verification")
        full = ProductProbe(states, matrices, list(product(range(3), repeat=edges)))
        if matrix_defect(full.rotated(us)) < 1e-7:
            wins.append(pattern)
    print(
        "I/H passing",
        sum(2 not in pat for pat in wins),
        "of",
        2**size,
        "I/H/Y passing",
        len(wins),
        "of",
        3**size,
        flush=True,
    )


def twelve_edge_masks(states, matrices):
    """Test every inhomogeneous I/H and I/Y mask on the 2x2 zero extension."""
    rng = np.random.default_rng(5572)

    def random_states(n):
        return [states[k] for k in rng.choice(len(states), size=n, replace=False)]

    small = ProductProbe(states, matrices[:1], random_states(65))
    medium = ProductProbe(states, matrices, random_states(145))
    large = ProductProbe(states, matrices, states)
    h = special(3)["Hadamard"]
    for name, basis in (("Y", np.diag([1, 1j, 1]) @ h), ("H", h)):
        passed = [0, 0, 0]
        for mask in product(range(2), repeat=12):
            us = [basis if bit else np.eye(3) for bit in mask]
            for stage, probe in enumerate((small, medium, large)):
                if matrix_defect(probe.rotated(us)) > 1e-7:
                    break
                passed[stage] += 1
        print("I/" + name, "of 4096 masks, successive submatrix survivors", passed, flush=True)


def run():
    search = "rotations" in sys.argv[1:]
    rng = np.random.default_rng(20261206)
    for cat, lattice, states, matrices in models():
        print(
            cat.name,
            (lattice.lx, lattice.ly),
            len(states),
            "pentagon",
            cat.pentagon(),
            "spectrum",
            spectrum(matrices),
            flush=True,
        )
        if len(matrices) > 1:
            print("algebra", algebra(matrices))
        for name, terms in (("B0", matrices[:1]), ("all", matrices), ("summed", [sum(matrices)])):
            print(name, cycle_summary(terms))
        if cat.name == "Fibonacci":
            tension = np.diag(0.37 * np.sum(np.array(states) == 0, axis=1))
            print(
                "with tension",
                cycle_summary([*matrices, tension]),
                cycle_summary([sum(matrices) + tension]),
            )
        if search and cat.name == "Ising":
            discrete_patterns(states, matrices)
        if "masks" in sys.argv[1:] and cat.name == "Ising" and lattice.lx == 2:
            twelve_edge_masks(states, matrices)
        if search and (cat.name == "Fibonacci" or lattice.lx == 1):
            basis, weights = (
                local_extension(cat, lattice) if cat.name == "Fibonacci" else (states, matrices)
            )
            single_edge_search(basis, weights, len(cat.dims), rng)
            product_search(basis, weights, states, len(cat.dims), rng)
    for length, full in ((2, True), (3, False)):
        adj = Triangular(length).graph(full)
        print(
            "DS",
            length,
            len(adj),
            sum(map(len, adj)),
            balance(adj),
            "negative directed",
            sum(z < 0 for row in adj for _, _, z in row),
        )
    print("Fibonacci exact moments and multiplicities", certify(*fibonacci_exact(), (1, 0, -1, 0)))
    for g, s, p, den in exact_faces():
        print("Ising exact", g.lx, g.ly, "moments and multiplicities", certify(p, den, (2, 0)))
        if g.lx == 1:
            pattern = "YYIYYI" if g.ly == 2 else "YYY"
            print("exact", pattern, rotation_certificate(g, s, p, pattern))


if __name__ == "__main__":
    run()
