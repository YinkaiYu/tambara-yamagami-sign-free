"""Numerical regressions for oriented TY plaquettes and both positive samplers."""

import io
import shutil
import subprocess

import numpy as np
import pytest

from ising_ty.dual_ed import dual_ed
from ising_ty.full_sse import full_sampler
from ising_ty.large import FIELDS, HERE, WORK, statistics
from ising_ty.microscopic import TY, matrices, projector
from ising_ty.precision import compute
from ising_ty.thermal import Space, positive_trace, reduced_blocks, thermal
from ising_ty.verify import microscopic, max_entry


@pytest.mark.parametrize("n,ep", [(2, -1), (3, 1)])
def test_unitary_pentagon_and_indicator(n, ep):
    c = TY(n, ep)
    S = np.array([[c.F(n, n, n, n, a, b) for b in range(n)] for a in range(n)])
    np.testing.assert_allclose(S @ S.conj().T, np.eye(n), atol=1e-14)
    assert abs(S[0, 0] * np.sqrt(n) - ep) < 1e-14
    assert c.pentagon() < 1e-14


@pytest.mark.parametrize(
    "n,ep,lx,ly", [(3, 1, 1, 1), (3, 1, 1, 2), (2, -1, 1, 2), (2, -1, 2, 2)]
)
def test_modular_trace_and_projector_algebra(n, ep, lx, ly):
    r = microscopic(n, ep, lx, ly)
    assert max(r[k] for k in ["hermiticity", "projector", "commutator"]) < 1e-14
    assert r["gsd"] == {2: 9, 3: 15}[n]
    assert [r["sectors"][a]["pair"] for a in range(4)] == [[n * n, n]] + [[n, n]] * 3
    if (n, ly) == (3, 2):
        omega = np.exp(2j * np.pi / 3)
        for k, mult in [("plaquette", 1), ("summed", 4)]:
            assert abs(complex(*r["walk"][k]["product"]) - mult * omega / 6**4) < 1e-16


@pytest.mark.parametrize("n,ep", [(2, -1), (3, 1)])
def test_oriented_loop_fusion_and_independent_branching(n, ep):
    c = TY(n, ep)
    states, ops = matrices(c, 1, 2)
    _, other = matrices(c, 1, 2, hw=False)
    z = np.sum(1 - 2 * (np.asarray(states) == n), axis=1)
    for loops in ops:
        for a, A in enumerate(loops):
            assert max_entry(A.conj().T - loops[c.dual(a)]) < 1e-14
            for b, B in enumerate(loops):
                assert max_entry(A @ B - sum(loops[t] for t in c.fuse(a, b))) < 1e-14

    def energies(faces):
        return np.linalg.eigvalsh(
            -sum(projector(c, v).toarray() for v in faces) - np.diag(0.23 * z)
        )

    np.testing.assert_allclose(energies(ops), energies(other), atol=1e-13, rtol=0)


@pytest.mark.parametrize("n,ep", [(2, -1), (3, 1)])
def test_positive_full_strip_trace(n, ep):
    s = Space(TY(n, ep), 1, 2)
    f, w = s.fibers()
    assert sum(f.values()) == (n + 1) ** 6
    b = reduced_blocks(s, f, w)
    e = thermal(s.spectrum(0.14, 0.38), 0.45, s)
    assert abs(positive_trace(s, b, 0.45, 0.14, 0.38) - e["Z"]) / e["Z"] < 2e-15


def test_full_2x2_integer_trace():
    from decimal import Decimal

    out = compute(40)
    assert Decimal(out["absolute_difference_bound"]) < Decimal("1e-12")


def test_full_history_sampler():
    s = Space(TY(2, 1), 2, 2)
    f, w = s.fibers()
    beta, h, K = 1.4, 0.11, 1.4
    exact = thermal(s.spectrum(h, K), beta, s)
    obs = full_sampler(
        s, f, w, beta, h, K, np.random.SeedSequence(84071), bins=48, bin_size=1024
    )
    assert 0 < obs["p_all_odd"] < 1 and 0 < obs["p_admissible"] < 1 and obs["sign"] == 1
    for k in ("E", "z", "B", "Cv"):
        assert abs(obs[k] - exact[k]) < 5 * obs[k + "_se"]


@pytest.mark.skipif(shutil.which("g++") is None, reason="requires a C++11 compiler")
def test_three_twist_cluster_against_ed():
    WORK.mkdir(exist_ok=True)
    exe = WORK / "cluster_test.exe"
    subprocess.run(
        ["g++", "-std=c++11", "-O3", str(HERE / "cluster.cpp"), "-o", str(exe)],
        check=True,
    )
    args = list(map(str, [exe, 2, 4, 0.105, 2828549, 512, 128, 128]))
    raw = np.loadtxt(io.StringIO(subprocess.check_output(args, text=True)))
    av = raw.mean(axis=0)
    y = statistics(av, 2, 4, 0.105)
    jk = statistics((len(raw) * av - raw) / (len(raw) - 1), 2, 4, 0.105)
    se = np.std(jk, axis=0) * np.sqrt(len(raw) - 1)
    exact = dual_ed(2, 4, 0.105)
    for k, e in exact.items():
        i = FIELDS.index(k)
        assert abs(y[i] - e) < 5 * se[i]
    assert y[FIELDS.index("winding_change")] > 0.1


def test_unfolded_native_complex_walk():
    from ising_ty.verify import ordinary_hexagon_witness

    r = ordinary_hexagon_witness()
    for op in ("summed", "plaquette"):
        val = np.prod([complex(re, im) for re, im in r[op]])
        assert abs(val - np.exp(2j * np.pi / 3) / 11664) < 1e-16


def test_finite_defect_projector_algebra():
    from itertools import combinations

    c = TY(2, -1)
    s = Space(c, 2, 2)
    assert len(s.support) == 4752
    ps = [projector(c, ops) for ops in s.ops]
    for p in ps:
        assert max_entry(p - p.conj().T) < 1e-14
        assert max_entry(p @ p - p) < 1e-14
    for p, q in combinations(ps, 2):
        assert max_entry(p @ q - q @ p) < 1e-14


def test_inhomogeneous_couplings_and_signed_tension():
    s = Space(TY(2, 1), 1, 2)
    f, w = s.fibers()
    J = np.array([0.65, 1.4])
    K = np.array([0.4, 1.2, 0.7, 1.5])
    obs = full_sampler(s, f, w, 1.6, -0.08, K, 84927, bins=64, bin_size=1024, J=J)
    ed = thermal(s.spectrum(-0.08, K, J=J), 1.6, s)
    for k in ("E", "z", "B", "Cv"):
        assert abs(obs[k] - ed[k]) < 5 * obs[k + "_se"]
