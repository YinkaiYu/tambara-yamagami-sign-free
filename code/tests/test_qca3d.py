"""Pytest suite for 3D non-FDLU Clifford QCA (tilde_alpha_3F), physical Model 1/2
stabilizer/logical algebra, 4-step -1 physical SSE loops, exact ED isospectrality,
and sign-problem-free 3D SSE cross-checks.
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import pytest

from qca3d.pauli_qca import (
    GEN_NAMES,
    REAL_SPACE_TABLES,
    CubicQCALattice,
    PauliOp,
    gf2_rank,
    table_from_laurent_col,
    verify_laurent_symplectic_and_involution,
)
from qca3d.ed_verify import (
    ModelParams,
    build_l3_subalgebra_spec,
    build_periodic_2x1x1_full_spec,
    build_periodic_2x2x1_16q_spec,
    build_periodic_2x2x1_pure_gauge_ed,
    ed_thermal_observables,
)
from qca3d.sse_driver import run_generic_sse, run_lattice3d_sse


def test_laurent_symplectic_involution_and_real_space_tables():
    symp, inv, n_ys = verify_laurent_symplectic_and_involution()
    assert symp is True
    assert inv is True
    assert n_ys == [2, 2, 2, 2, 2, 2, 4, 6, 4, 4, 6, 4]

    for col, name in enumerate(GEN_NAMES):
        s_laurent, fac_laurent = table_from_laurent_col(col)
        s_table, fac_table = REAL_SPACE_TABLES[name]
        assert s_laurent == s_table, f"Sign mismatch on {name}"
        assert set(fac_laurent) == set(fac_table), f"Factor mismatch on {name}"


def test_l3_operator_involution_commutation_and_vertex_fixed_point():
    lat = CubicQCALattice(3, 3, 3)
    assert lat.n_qubits == 162

    # Verify tilde_alpha_3F^2 = +Id at full +-1 operator level for all 12 generators at (0,0,0)
    # and on random translated qubits, plus real-space table consistency
    for col, name in enumerate(GEN_NAMES):
        s_tbl, fac_tbl = REAL_SPACE_TABLES[name]
        op_tbl = lat.from_hermitian_factors(s_tbl, fac_tbl)
        q = col % 6
        op_mat = lat.img_Z[q] if col < 6 else lat.img_X[q]
        assert op_tbl == op_mat

    for x in range(3):
        for y in range(3):
            for z in range(3):
                for q in range(6):
                    j = lat.qidx(q, x, y, z)
                    assert lat.apply_alpha(lat.img_Z[j]) == PauliOp(1 << j, 0, 0)
                    assert lat.apply_alpha(lat.img_X[j]) == PauliOp(0, 1 << j, 0)

    # Canonical commutation/anticommutation relations across all 162 qubits vs cell (0,0,0)
    for j0 in range(6):
        for j in range(lat.n_qubits):
            assert lat.img_Z[j0].commutes_with(lat.img_Z[j]) is True
            assert lat.img_X[j0].commutes_with(lat.img_X[j]) is True
            assert lat.img_Z[j0].commutes_with(lat.img_X[j]) is (j != j0)

    # Vertex fixed point: prod_{e ni v} B_{a,e} == A_v^{(Z,a)} == tilde_alpha_3F(A_v^{(Z,a)})
    for a in (1, 2):
        star = lat.star_z(a, 0, 0, 0)
        b_prod = PauliOp(0, 0, 0)
        for mu, dx, dy, dz in (
            (0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0),
            (0, -1, 0, 0), (1, 0, -1, 0), (2, 0, 0, -1),
        ):
            b_prod = b_prod.mul(lat.img_Z[lat.edge_idx(a, mu, dx, dy, dz)])
        assert b_prod == star
        assert lat.apply_alpha(star) == star


def test_l3_stabilizer_ranks_plaquettes_logicals_and_4step_minus1_loops():
    lat = CubicQCALattice(3, 3, 3)

    # Model 1 (3-fermion Walker-Wang): full rank 162/162 -> GSD = 1
    m1_stabs = lat.model1_stabilizers()
    assert gf2_rank(m1_stabs, lat.n_qubits) == 162

    # Model 2 (Twisted non-CSS 3D Z2 TO): rank 159/162 -> GSD = 8
    m2_stabs = lat.model2_stabilizers()
    assert gf2_rank(m2_stabs, lat.n_qubits) == 159

    # Physical plaquette weights and signs
    bp_xy = lat.physical_plaquette(1, "xy", 0, 0, 0)
    bp_xz = lat.physical_plaquette(1, "xz", 0, 0, 0)
    bp_yz = lat.physical_plaquette(1, "yz", 0, 0, 0)
    assert (bp_xy.weight(), bp_xy.n_y(), bp_xy.herm_sign()) == (20, 4, +1)
    assert (bp_xz.weight(), bp_xz.n_y(), bp_xz.herm_sign()) == (22, 4, +1)
    assert (bp_yz.weight(), bp_yz.n_y(), bp_yz.herm_sign()) == (20, 4, +1)

    # Logical algebra: commute with all Model 2 stabilizers, Zbar_k Xbar_l = (-1)^{delta_kl} Xbar_l Zbar_k
    zbars, xbars = lat.logical_operators_model2()
    for st in m2_stabs:
        for zk, xk in zip(zbars, xbars):
            assert st.commutes_with(zk)
            assert st.commutes_with(xk)
    for k in range(3):
        for l in range(3):
            assert zbars[k].commutes_with(zbars[l])
            assert xbars[k].commutes_with(xbars[l])
            assert zbars[k].commutes_with(xbars[l]) is (k != l)

    # Explicit 4-step -1 SSE loops in physical Z-basis:
    # Model 1: (-B1x)(-F1x F2x)(-B1x)(-F1x F2x) = -I and (-B1x)(-F1x F1x')(-B1x)(-F1x F1x') = -I
    b1x = lat.img_Z[lat.edge_idx(1, 0, 0, 0, 0)]
    f1x_f2x = lat.img_X[lat.edge_idx(1, 0, 0, 0, 0)].mul(lat.img_X[lat.edge_idx(2, 0, 0, 0, 0)])
    f1x_f1xp = lat.img_X[lat.edge_idx(1, 0, 0, 0, 0)].mul(lat.img_X[lat.edge_idx(1, 0, 1, 0, 0)])
    assert b1x.commutes_with(f1x_f2x) is False
    assert b1x.commutes_with(f1x_f1xp) is False
    assert b1x.mul(f1x_f2x).mul(b1x).mul(f1x_f2x) == PauliOp(0, 0, 1)
    assert b1x.mul(f1x_f1xp).mul(b1x).mul(f1x_f1xp) == PauliOp(0, 0, 1)

    # Model 2: (-B1x)(-tilde_B_p_xy^(1))(-B1x)(-tilde_B_p_xy^(1)) = -I
    assert b1x.commutes_with(bp_xy) is False
    assert b1x.mul(bp_xy).mul(b1x).mul(bp_xy) == PauliOp(0, 0, 1)

    # Explicit state trajectory check from |z=0> for Model 2 4-step loop
    z0 = 0
    neg_b1x = PauliOp(b1x.vz, b1x.vx, b1x.sign_bit ^ 1)
    neg_bpxy = PauliOp(bp_xy.vz, bp_xy.vx, bp_xy.sign_bit ^ 1)
    s1, z1 = neg_b1x.act_on_z(z0)
    s2, z2 = neg_bpxy.act_on_z(z1)
    s3, z3 = neg_b1x.act_on_z(z2)
    s4, z4 = neg_bpxy.act_on_z(z3)
    assert z4 == z0
    assert s1 * s2 * s3 * s4 == -1


def test_l2_wrapping_behavior():
    lat2 = CubicQCALattice(2, 2, 2)
    assert lat2.n_qubits == 48
    for j in range(lat2.n_qubits):
        assert lat2.apply_alpha(lat2.img_Z[j]) == PauliOp(1 << j, 0, 0)
        assert lat2.apply_alpha(lat2.img_X[j]) == PauliOp(0, 1 << j, 0)
    assert gf2_rank(lat2.model2_stabilizers(), lat2.n_qubits) == 45  # GSD = 8
    # Note: p_xz wraps from weight 22 (on L>=3) down to weight 20 on L=2 due to z-span 4
    assert lat2.physical_plaquette(1, "xz", 0, 0, 0).weight() == 20


def test_l4_z3_plaquette_commutation_and_wave1_wrap_check():
    """Verify exact Z^3 coordinates of tilde_B_p^{(1)} commute with all B_{2,e} and A_v
    on L=4 (384 qubits), and demonstrate that the L=3-wrapped coordinates printed in
    wave1_gemini2_3d_qca.md lines 231-232 fail to commute with B_{2,x} on L=4.
    """
    lat4 = CubicQCALattice(4, 4, 4)
    assert lat4.n_qubits == 384

    # Verify involution on cell (0,0,0) and plaquette weights on L=4
    for q in range(6):
        assert lat4.apply_alpha(lat4.img_Z[q]) == PauliOp(1 << q, 0, 0)
        assert lat4.apply_alpha(lat4.img_X[q]) == PauliOp(0, 1 << q, 0)

    bp_xy = lat4.physical_plaquette(1, "xy", 0, 0, 0)
    bp_xz = lat4.physical_plaquette(1, "xz", 0, 0, 0)
    bp_yz = lat4.physical_plaquette(1, "yz", 0, 0, 0)
    assert (bp_xy.weight(), bp_xy.n_y(), bp_xy.herm_sign()) == (20, 4, +1)
    assert (bp_xz.weight(), bp_xz.n_y(), bp_xz.herm_sign()) == (22, 4, +1)
    assert (bp_yz.weight(), bp_yz.n_y(), bp_yz.herm_sign()) == (20, 4, +1)

    # Exact Z^3 explicit table for tilde_B_{p_xy}^{(1)}(0) (no mod-3 wrap!)
    exact_z3_bpxy = [
        ("X", 0, 0, 0, 0), ("X", 0, 0, 1, 0), ("X", 1, 0, 0, 0), ("X", 1, 1, 0, 0),
        ("X", 3, 0, 0, 0), ("Y", 3, 0, 1, 0), ("Z", 3, 1, 1, 0), ("X", 3, 1, 1, 1),
        ("Y", 3, 1, 2, 1), ("Z", 3, 2, 2, 1),
        ("X", 4, 0, 0, 0), ("Y", 4, 1, 0, 0), ("Z", 4, 1, 1, 0), ("X", 4, 1, 1, 1),
        ("Y", 4, 2, 1, 1), ("Z", 4, 2, 2, 1),
        ("Z", 5, 0, 0, -1), ("Z", 5, 1, 1, -1), ("Z", 5, 1, 1, 0), ("Z", 5, 2, 2, 0),
    ]
    assert lat4.from_hermitian_factors(+1, exact_z3_bpxy) == bp_xy

    # Exact B_{p_xy}^{(1)}(0) commutes with ALL 192 B_{2,mu}(x,y,z) and ALL 64 A_v^{(Z,1)} on L=4
    for x in range(4):
        for y in range(4):
            for z in range(4):
                assert bp_xy.commutes_with(lat4.star_z(1, x, y, z))
                for mu in range(3):
                    assert bp_xy.commutes_with(lat4.img_Z[lat4.edge_idx(2, mu, x, y, z)])
                    assert bp_xz.commutes_with(lat4.img_Z[lat4.edge_idx(2, mu, x, y, z)])
                    assert bp_yz.commutes_with(lat4.img_Z[lat4.edge_idx(2, mu, x, y, z)])

    # Verify Wave 1 L=3-wrapped formula from lines 231-232 fails commutation with B_{2,x} on L=4
    w1_wrapped_factors = [
        ("X", 0, 0, 0, 0), ("X", 1, 0, 0, 0), ("X", 3, 0, 0, 0), ("X", 4, 0, 0, 0),
        ("Z", 5, 0, 0, -1), ("X", 0, 0, 1, 0), ("Y", 3, 0, 1, 0), ("X", 1, 1, 0, 0),
        ("Y", 4, 1, 0, 0), ("Z", 3, 1, 1, 0), ("Z", 4, 1, 1, 0), ("Z", 5, 1, 1, 0),
        ("X", 3, 1, 1, 1), ("X", 4, 1, 1, 1), ("Z", 5, 1, 1, -1), ("Y", 3, 1, -1, 1),
        ("Y", 4, -1, 1, 1), ("Z", 5, -1, -1, 0), ("Z", 3, -1, -1, 1), ("Z", 4, -1, -1, 1),
    ]
    op_w1 = lat4.from_hermitian_factors(+1, w1_wrapped_factors)
    anti_b2x = [
        (x, y, z)
        for x in range(4) for y in range(4) for z in range(4)
        if not op_w1.commutes_with(lat4.img_Z[lat4.edge_idx(2, 0, x, y, z)])
    ]
    assert len(anti_b2x) == 2


def test_exact_isospectrality_and_sse_vs_ed():
    params = ModelParams(h2=1.0, lam1=0.6, lam2=0.15, J=0.25, g=0.2)

    # 1. Full-space 12-qubit periodic (2,1,1) isospectrality
    spec211, H0_211, Hp_211 = build_periodic_2x1x1_full_spec(params)
    ev0 = np.linalg.eigvalsh(H0_211)
    evp = np.linalg.eigvalsh(Hp_211)
    assert np.max(np.abs(ev0 - evp)) < 1e-11

    # 2. Genuine L=3 (162-qubit) 12-qubit invariant subalgebra isospectrality & SSE cross-check
    spec12, _ = build_l3_subalgebra_spec(params)
    beta = 1.5
    ed = ed_thermal_observables(spec12, [beta])[beta]
    sse = run_generic_sse(spec12, beta=beta, therm=20000, meas=400000, nbins=25, seed=202612)
    assert sse["sign"] == 1.0
    for k in ("E", "CV", "Z1", "Z2", "Bp", "Av"):
        assert abs(sse[k] - ed[k]) <= 2.0 * max(sse[k + "_err"], 1e-12), f"Mismatch on {k}"

    # 3. 16-qubit periodic 2x2x1 gauge-Higgs ED vs SSE cross-check
    ed16 = build_periodic_2x2x1_pure_gauge_ed(0.6, 1.0, 0.2, [1.2])[1.2]
    spec16 = build_periodic_2x2x1_16q_spec(0.6, 1.0, 0.2)
    sse16 = run_generic_sse(spec16, beta=1.2, therm=25000, meas=500000, nbins=25, seed=202613)
    assert sse16["sign"] == 1.0
    for k in ("E", "CV", "Z1", "Z2", "Bp", "Av"):
        assert abs(sse16[k] - ed16[k]) <= 2.0 * max(sse16[k + "_err"], 1e-12), f"Mismatch16 on {k}"


def test_lattice3d_smoke_and_sign_one(tmp_path: Path):
    rows = run_lattice3d_sse(
        L=2, beta=2.0, h2=1.0, lam2=0.1, J=0.2, g=0.2,
        lam1_grid=[0.3, 0.8], therm=2000, meas=8000, nbins=10,
        seed=777, out_csv=tmp_path / "smoke.csv",
    )
    assert len(rows) == 2
    for r in rows:
        assert r["sign"] == 1.0
        assert 0.0 <= r["pt_acc"] <= 1.0
