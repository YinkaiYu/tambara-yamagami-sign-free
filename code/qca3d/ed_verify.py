"""Exact diagonalization (ED) verification of tilde_alpha_3F isospectrality and
small-system Model 2 (H_0^(2)) benchmark observables for SSE cross-checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple
import numpy as np

from .pauli_qca import CubicQCALattice, PauliOp, gf2_rank


@dataclass(frozen=True)
class ModelParams:
    h2: float = 1.0
    lam1: float = 0.6
    lam2: float = 0.15
    J: float = 0.25
    g: float = 0.2


@dataclass(frozen=True)
class GenericHamiltonianSpec:
    """Term-by-term Pauli representation of an n_qubits Hamiltonian for exact ED & SSE."""
    n_qubits: int
    # Each term: (coeff, z_mask, x_mask, kind, group_id)
    # Hamiltonian is H = sum (-coeff) * prod_j Z_j^{z_j} X_j^{x_j}  (no Y terms in H_0^(2))
    # Here we store positive weight `coeff` such that -H = sum coeff * P_term
    terms: List[Tuple[float, int, int, str]]
    # Observables to measure: indices of Z1, Z2 edges, plaquette X-masks, star Z-masks
    z1_qubits: List[int]
    z2_qubits: List[int]
    plaq_x_masks: List[int]
    star_z_masks: List[int]


def build_l3_subalgebra_spec(params: ModelParams) -> Tuple[GenericHamiltonianSpec, np.ndarray]:
    """Construct an exact 12-qubit invariant subalgebra block of H_0^(2) on L=3 (162 qubits)
    AND simultaneously construct the exact physical Hamiltonian matrix H_phys^(2)|_A directly
    from the 162-qubit physical operators {A_v^(Z,1), tilde_B_p^(1), B_{a,e}, F_{a,e}}.

    Active 12 qubits A:
      - 7 flavor-1 edges forming two perpendicular 4-body plaquettes p_xy(0,0,0) and p_xz(0,0,0):
        (1,x,0,0,0), (1,y,1,0,0), (1,x,0,1,0), (1,y,0,0,0),
        (1,z,1,0,0), (1,x,0,0,1), (1,z,0,0,0)
      - 5 flavor-2 partner edges:
        (2,x,0,0,0), (2,y,1,0,0), (2,x,0,1,0), (2,y,0,0,0), (2,z,0,0,0)

    All remaining 150 qubits j not in A are pinned to Z_j = +1 (in H_0) <-> B_j = +1 (in H_phys).
    """
    lat = CubicQCALattice(3, 3, 3)

    active_f1_coords = [
        (1, 0, 0, 0, 0),
        (1, 1, 1, 0, 0),
        (1, 0, 0, 1, 0),
        (1, 1, 0, 0, 0),
        (1, 2, 1, 0, 0),
        (1, 0, 0, 0, 1),
        (1, 2, 0, 0, 0),
    ]
    active_f2_coords = [
        (2, 0, 0, 0, 0),
        (2, 1, 1, 0, 0),
        (2, 0, 0, 1, 0),
        (2, 1, 0, 0, 0),
        (2, 2, 0, 0, 0),
    ]
    active_global = [lat.edge_idx(*c) for c in (active_f1_coords + active_f2_coords)]
    assert len(active_global) == 12 and len(set(active_global)) == 12
    g2local = {g: i for i, g in enumerate(active_global)}
    active_set = set(active_global)

    # Check completeness of {B_j, F_j} on 162 qubits
    all_bf = lat.img_Z + lat.img_X
    assert gf2_rank(all_bf, lat.n_qubits) == 2 * lat.n_qubits

    # Fast helper to decompose any 162-qubit PauliOp P in the {B_j, F_j} basis
    # purely via commutation inner products and explicit product check!
    def decompose_phys_op(op: PauliOp) -> Tuple[int, int, int]:
        """Decompose P = (-1)^s * prod F_j^{x_j} prod B_j^{z_j} on 162 qubits.
        Returns (z_local_mask, x_local_mask, sign_bit) restricted to active_global,
        raising AssertionError if P acts outside the pinned B_{j not in A} = +1 block.
        """
        x_bits = 0
        z_bits = 0
        recon = PauliOp(0, 0, 0)
        for j in range(lat.n_qubits):
            xj = 0 if op.commutes_with(lat.img_Z[j]) else 1
            zj = 0 if op.commutes_with(lat.img_X[j]) else 1
            if xj:
                assert j in active_set, f"Operator flips frozen separator B_{j}"
                x_bits |= 1 << g2local[j]
                recon = recon.mul(lat.img_X[j])
            if zj and (j in active_set):
                z_bits |= 1 << g2local[j]
            if zj:
                recon = recon.mul(lat.img_Z[j])
        assert recon.vz == op.vz and recon.vx == op.vx, "Decomposition mismatch"
        sign_bit = recon.sign_bit ^ op.sign_bit
        return z_bits, x_bits, sign_bit

    # Build terms in BOTH H_0^(2)|_A (dual) and H_phys^(2)|_A (physical)
    terms_h0: List[Tuple[float, int, int, str]] = []
    plaq_x_masks: List[int] = []
    star_z_masks: List[int] = []

    # 1. Stars: include every star touching at least 1 active flavor-1 edge
    for x in range(3):
        for y in range(3):
            for z in range(3):
                star_op_h0 = lat.star_z(1, x, y, z)
                z_loc = 0
                for g in range(lat.n_qubits):
                    if ((star_op_h0.vz >> g) & 1) and (g in active_set):
                        z_loc |= 1 << g2local[g]
                if z_loc == 0:
                    continue
                # Physical star = prod_{e ni v} Z_{1,e} (exact fixed point!)
                z_phys, x_phys, s_phys = decompose_phys_op(star_op_h0)
                assert (z_phys, x_phys, s_phys) == (z_loc, 0, 0)
                terms_h0.append((1.0, z_loc, 0, "star"))
                star_z_masks.append(z_loc)

    # 2. Active plaquettes p_xy(0,0,0) and p_xz(0,0,0)
    for plane in ("xy", "xz"):
        p_h0 = lat.plaquette_x(1, plane, 0, 0, 0)
        p_phys = lat.physical_plaquette(1, plane, 0, 0, 0)
        x_loc = 0
        for g in range(lat.n_qubits):
            if (p_h0.vx >> g) & 1:
                assert g in active_set
                x_loc |= 1 << g2local[g]
        z_phys, x_phys, s_phys = decompose_phys_op(p_phys)
        assert (z_phys, x_phys, s_phys) == (0, x_loc, 0)
        terms_h0.append((1.0, 0, x_loc, "plaq"))
        plaq_x_masks.append(x_loc)

    # 3. Single-site and paired edge terms on active qubits
    for i in range(7):
        g_idx = active_global[i]
        z_loc = 1 << i
        # -lam1 Z_{1,e} <-> -lam1 B_{1,e}
        if params.lam1 != 0.0:
            zp, xp, sp = decompose_phys_op(lat.img_Z[g_idx])
            assert (zp, xp, sp) == (z_loc, 0, 0)
            terms_h0.append((params.lam1, z_loc, 0, "z1"))
        # -lam2 X_{1,e} <-> -lam2 F_{1,e}
        if params.lam2 != 0.0:
            zp, xp, sp = decompose_phys_op(lat.img_X[g_idx])
            assert (zp, xp, sp) == (0, z_loc, 0)
            terms_h0.append((params.lam2, 0, z_loc, "x1"))

    for k in range(5):
        j_loc = 7 + k
        g2_idx = active_global[j_loc]
        z2_loc = 1 << j_loc
        # -h2 Z_{2,e} <-> -h2 B_{2,e}
        if params.h2 != 0.0:
            zp, xp, sp = decompose_phys_op(lat.img_Z[g2_idx])
            assert (zp, xp, sp) == (z2_loc, 0, 0)
            terms_h0.append((params.h2, z2_loc, 0, "z2"))

    # Paired couplings on edges where both flavor 1 and flavor 2 are active
    # (first 4 edges of p_xy plus (0,0,0)_z at i=6, j_loc=11)
    paired_local = [(0, 7), (1, 8), (2, 9), (3, 10), (6, 11)]
    for i1, i2 in paired_local:
        g1, g2 = active_global[i1], active_global[i2]
        m_both = (1 << i1) | (1 << i2)
        if params.J != 0.0:
            zp, xp, sp = decompose_phys_op(lat.img_X[g1].mul(lat.img_X[g2]))
            assert (zp, xp, sp) == (0, m_both, 0)
            terms_h0.append((params.J, 0, m_both, "x1x2"))
        if params.g != 0.0:
            zp, xp, sp = decompose_phys_op(lat.img_Z[g1].mul(lat.img_Z[g2]))
            assert (zp, xp, sp) == (m_both, 0, 0)
            terms_h0.append((params.g, m_both, 0, "z1z2"))

    # Build exact 4096x4096 dense Hamiltonian matrix directly from physical Pauli operators
    # via the decomposition above (proving H_phys == H_0 on the 12-qubit block)
    dim = 1 << 12
    H_mat = build_dense_matrix(dim, terms_h0)
    spec = GenericHamiltonianSpec(
        n_qubits=12,
        terms=terms_h0,
        z1_qubits=list(range(7)),
        z2_qubits=list(range(7, 12)),
        plaq_x_masks=plaq_x_masks,
        star_z_masks=star_z_masks,
    )
    return spec, H_mat


def build_dense_matrix(dim: int, terms: Sequence[Tuple[float, int, int, str]]) -> np.ndarray:
    """Build exact dim x dim real symmetric Hamiltonian matrix H = sum (-coeff) Z^vz X^vx."""
    H = np.zeros((dim, dim), dtype=np.float64)
    states = np.arange(dim, dtype=np.int64)
    for coeff, vz, vx, _ in terms:
        if coeff == 0.0:
            continue
        # <z'| Z^vz X^vx |z> = (-1)^{popcount(vz & z')} delta_{z', z ^ vx}
        target = states ^ vx
        if vz == 0:
            signs = np.ones(dim, dtype=np.float64)
        else:
            # Vectorized bit-parity of (vz & target)
            x = vz & target
            par = np.zeros(dim, dtype=np.int64)
            while x.any():
                par ^= (x & 1)
                x >>= 1
            signs = np.where(par == 0, 1.0, -1.0)
        H[target, states] += (-coeff) * signs
    return H


def ed_thermal_observables(spec: GenericHamiltonianSpec, betas: Sequence[float]) -> Dict[float, Dict[str, float]]:
    """Compute exact thermal E, C_V, <Z1>, <Z2>, <Bp>, <Av> at given inverse temperatures."""
    dim = 1 << spec.n_qubits
    H = build_dense_matrix(dim, spec.terms)
    evals, evecs = np.linalg.eigh(H)

    # Diagonal Z observables in computational basis
    states = np.arange(dim, dtype=np.int64)

    def diag_vec_mean_z(q_list: Sequence[int]) -> np.ndarray:
        acc = np.zeros(dim, dtype=np.float64)
        for q in q_list:
            bit = (states >> q) & 1
            acc += np.where(bit == 0, 1.0, -1.0)
        return acc / len(q_list)

    def diag_vec_stars(masks: Sequence[int]) -> np.ndarray:
        acc = np.zeros(dim, dtype=np.float64)
        for m in masks:
            x = states & m
            par = np.zeros(dim, dtype=np.int64)
            while x.any():
                par ^= (x & 1)
                x >>= 1
            acc += np.where(par == 0, 1.0, -1.0)
        return acc / len(masks)

    z1_diag = diag_vec_mean_z(spec.z1_qubits)
    z2_diag = diag_vec_mean_z(spec.z2_qubits)
    av_diag = diag_vec_stars(spec.star_z_masks)

    # Eigenbasis diagonal expectation values <n| O |n>
    psi2 = evecs * evecs
    z1_eig = z1_diag @ psi2
    z2_eig = z2_diag @ psi2
    av_eig = av_diag @ psi2

    # Plaquette operator mean Bp_bar = (1/N_p) sum_p X^{mask_p}
    bp_eig = np.zeros(dim, dtype=np.float64)
    for pm in spec.plaq_x_masks:
        # <n| P_pm |n> = sum_z evecs[z^pm, n] * evecs[z, n]
        bp_eig += np.sum(evecs[states ^ pm, :] * evecs, axis=0)
    bp_eig /= len(spec.plaq_x_masks)

    e0 = evals[0]
    out: Dict[float, Dict[str, float]] = {}
    for beta in betas:
        w = np.exp(-beta * (evals - e0))
        Z = np.sum(w)
        p = w / Z
        E = float(np.sum(p * evals))
        E2 = float(np.sum(p * (evals ** 2)))
        CV = float((beta ** 2) * (E2 - E * E))
        out[float(beta)] = {
            "E": E,
            "CV": CV,
            "Z1": float(np.sum(p * z1_eig)),
            "Z2": float(np.sum(p * z2_eig)),
            "Bp": float(np.sum(p * bp_eig)),
            "Av": float(np.sum(p * av_eig)),
        }
    return out


def build_periodic_2x1x1_full_spec(params: ModelParams) -> Tuple[GenericHamiltonianSpec, np.ndarray, np.ndarray]:
    """Full 12-qubit periodic (2,1,1) torus verifying full-space isospectrality
    between H_phys^(2) = tilde_alpha_3F(H_0^(2)) and H_0^(2) with zero truncation.
    """
    lat = CubicQCALattice(2, 1, 1)
    # Verify alpha^2 = +Id on all 12 qubits
    for j in range(lat.n_qubits):
        assert lat.apply_alpha(lat.img_Z[j]) == PauliOp(1 << j, 0, 0)
        assert lat.apply_alpha(lat.img_X[j]) == PauliOp(0, 1 << j, 0)

    terms_h0: List[Tuple[float, int, int, str]] = []
    terms_phys: List[Tuple[float, int, int, str]] = []
    plaq_x_masks: List[int] = []
    star_z_masks: List[int] = []

    def add_pair(coeff: float, op_h0: PauliOp, kind: str) -> None:
        if coeff == 0.0:
            return
        op_phys = lat.apply_alpha(op_h0)
        # Convert op_phys (Shirley sign_bit) to Hermitian Pauli matrix term?
        # Wait: build_dense_matrix uses <z'| (-coeff) Z^vz X^vx |z>, wait!
        # In Shirley convention, op = (-1)^s X^vx Z^vz, whereas build_dense_matrix did Z^vz X^vx!
        # On Z^vz X^vx vs X^vx Z^vz: X^vx Z^vz = (-1)^{popcount(vz & vx)} Z^vz X^vx!
        # Let's account for that explicitly when building H_phys matrix!
        terms_h0.append((coeff, op_h0.vz, op_h0.vx, kind))
        eff_sign = -1.0 if (op_phys.sign_bit ^ (op_phys.n_y() & 1)) else +1.0
        terms_phys.append((coeff * eff_sign, op_phys.vz, op_phys.vx, kind))

    for x in range(2):
        # Stars (on 2x1x1, y and z edges wrap onto themselves -> weight-2 x-star)
        st = lat.star_z(1, x, 0, 0)
        if st.vz != 0:
            add_pair(1.0, st, "star")
            star_z_masks.append(st.vz)
        # Plaquettes (xy and xz are weight-2 on 2x1x1, yz is I)
        for pl in ("xy", "xz"):
            bp = lat.plaquette_x(1, pl, x, 0, 0)
            if bp.vx != 0:
                add_pair(1.0, bp, "plaq")
                plaq_x_masks.append(bp.vx)
        for mu in range(3):
            e1 = lat.edge_idx(1, mu, x, 0, 0)
            e2 = lat.edge_idx(2, mu, x, 0, 0)
            add_pair(params.h2, PauliOp(1 << e2, 0, 0), "z2")
            add_pair(params.lam1, PauliOp(1 << e1, 0, 0), "z1")
            add_pair(params.lam2, PauliOp(0, 1 << e1, 0), "x1")
            add_pair(params.J, PauliOp(0, (1 << e1) | (1 << e2), 0), "x1x2")
            add_pair(params.g, PauliOp((1 << e1) | (1 << e2), 0, 0), "z1z2")

    dim = 1 << 12
    H0 = build_dense_matrix(dim, terms_h0)
    Hphys = build_dense_matrix(dim, terms_phys)
    spec = GenericHamiltonianSpec(
        n_qubits=12,
        terms=terms_h0,
        z1_qubits=[lat.edge_idx(1, mu, x, 0, 0) for x in range(2) for mu in range(3)],
        z2_qubits=[lat.edge_idx(2, mu, x, 0, 0) for x in range(2) for mu in range(3)],
        plaq_x_masks=plaq_x_masks,
        star_z_masks=star_z_masks,
    )
    return spec, H0, Hphys


def build_periodic_2x2x1_pure_gauge_ed(
    lam1: float, h2: float, g: float, betas: Sequence[float]
) -> Dict[float, Dict[str, float]]:
    """Exact ED of a 16-qubit periodic 2x2x1 coupled gauge-Higgs system in the J = lam2 = 0 sector
    (12 flavor-1 gauge edges + 4 flavor-2 spins on x-edges; 2^16 = 65,536 states)
    decomposed cleanly by static Z_2 configs (2^4 = 16) and A_v^(Z,1) star sectors (2^3 = 8),
    so every block is 512 x 512!
    """
    # On 2x2x1: 4 cells (x,y) in {0,1}^2, 3 edges per cell -> 12 flavor-1 edges.
    # 4 flavor-2 spins on the 4 x-edges -> 16 qubits total!
    # Wait: on 2x2x1, L_z=1 so z-edges cancel in A_v^(Z,1) leaving 4-body planar stars!
    # And plaquettes: 4 planar xy (weight-4) + 4 xz (weight-2) + 4 yz (weight-2) = 12 plaquettes.
    def e1(mu: int, x: int, y: int) -> int:
        return ((x % 2) * 2 + (y % 2)) * 3 + mu

    stars = []
    for x in range(2):
        for y in range(2):
            m = (1 << e1(0, x, y)) | (1 << e1(1, x, y)) | (1 << e1(0, x - 1, y)) | (1 << e1(1, x, y - 1))
            stars.append(m)

    plaqs = []
    for x in range(2):
        for y in range(2):
            plaqs.append((1 << e1(0, x, y)) | (1 << e1(1, x + 1, y)) | (1 << e1(0, x, y + 1)) | (1 << e1(1, x, y)))
            plaqs.append((1 << e1(2, x, y)) | (1 << e1(2, x + 1, y)))
            plaqs.append((1 << e1(2, x, y)) | (1 << e1(2, x, y + 1)))

    # Precompute star-sector grouping of the 2^12 = 4096 flavor-1 basis states
    states1 = np.arange(4096, dtype=np.int64)
    star_vals = np.zeros((4096, 4), dtype=np.int8)
    for si, sm in enumerate(stars):
        x = states1 & sm
        par = np.zeros(4096, dtype=np.int64)
        while x.any():
            par ^= (x & 1)
            x >>= 1
        star_vals[:, si] = np.where(par == 0, 1, -1)

    # Group by (s0, s1, s2) since s0*s1*s2*s3 = +1 automatically on periodic 2x2x1!
    sector_ids = ((star_vals[:, 0] < 0).astype(int) * 4
                  + (star_vals[:, 1] < 0).astype(int) * 2
                  + (star_vals[:, 2] < 0).astype(int))
    # Build off-diagonal -sum_p B_p^(X,1) inside each 512x512 sector once!
    sector_data = []
    x_edge_indices = [e1(0, x, y) for x in range(2) for y in range(2)]
    all_edge_z = np.zeros((4096, 12), dtype=np.int8)
    for q in range(12):
        all_edge_z[:, q] = np.where(((states1 >> q) & 1) == 0, 1, -1)

    for sec in range(8):
        idx_s = np.where(sector_ids == sec)[0]
        assert len(idx_s) == 512
        pos_map = {int(st): i for i, st in enumerate(idx_s)}
        H_off = np.zeros((512, 512), dtype=np.float64)
        for pm in plaqs:
            for i, st in enumerate(idx_s):
                j = pos_map[int(st ^ pm)]
                H_off[j, i] -= 1.0
        star_energy = float(-np.sum(star_vals[idx_s[0]]))
        av_mean = float(np.mean(star_vals[idx_s[0]]))
        sector_data.append((idx_s, H_off, star_energy, av_mean))

    # Sum thermal traces over all 16 static z2 configs and 8 star sectors
    all_evals = []
    all_z1 = []
    all_z2 = []
    all_bp = []
    all_av = []

    for z2_bits in range(16):
        z2_vec = np.array([1.0 if ((z2_bits >> k) & 1) == 0 else -1.0 for k in range(4)])
        e_z2 = -h2 * float(np.sum(z2_vec))
        z2_mean = float(np.mean(z2_vec))

        # Diagonal energy on all 4096 flavor-1 states for this z2 config
        diag_f1 = -lam1 * np.sum(all_edge_z, axis=1)
        for k, ex in enumerate(x_edge_indices):
            diag_f1 -= g * z2_vec[k] * all_edge_z[:, ex]

        for idx_s, H_off, star_energy, av_mean in sector_data:
            H_blk = H_off.copy()
            H_blk[np.arange(512), np.arange(512)] += diag_f1[idx_s] + star_energy + e_z2
            ev, vec = np.linalg.eigh(H_blk)
            psi2 = vec * vec
            z1_blk = np.mean(all_edge_z[idx_s], axis=1) @ psi2
            # Bp mean from off-diagonal part: <n| sum_p B_p |n> = -<n| H_off |n>
            bp_blk = -np.sum(vec * (H_off @ vec), axis=0) / len(plaqs)
            all_evals.append(ev)
            all_z1.append(z1_blk)
            all_z2.append(np.full(512, z2_mean))
            all_bp.append(bp_blk)
            all_av.append(np.full(512, av_mean))

    ev_cat = np.concatenate(all_evals)
    z1_cat = np.concatenate(all_z1)
    z2_cat = np.concatenate(all_z2)
    bp_cat = np.concatenate(all_bp)
    av_cat = np.concatenate(all_av)
    e0 = np.min(ev_cat)

    out: Dict[float, Dict[str, float]] = {}
    for beta in betas:
        w = np.exp(-beta * (ev_cat - e0))
        p = w / np.sum(w)
        E = float(np.sum(p * ev_cat))
        E2 = float(np.sum(p * (ev_cat ** 2)))
        out[float(beta)] = {
            "E": E,
            "CV": float((beta ** 2) * (E2 - E * E)),
            "Z1": float(np.sum(p * z1_cat)),
            "Z2": float(np.sum(p * z2_cat)),
            "Bp": float(np.sum(p * bp_cat)),
            "Av": float(np.sum(p * av_cat)),
        }
    return out


def build_periodic_2x2x1_16q_spec(lam1: float, h2: float, g: float) -> GenericHamiltonianSpec:
    """Matching GenericHamiltonianSpec for the 16-qubit periodic 2x2x1 gauge-Higgs system
    (12 flavor-1 edges + 4 flavor-2 qubits on x-edges) so SSE runs the exact same model.
    """
    def e1(mu: int, x: int, y: int) -> int:
        return ((x % 2) * 2 + (y % 2)) * 3 + mu

    terms: List[Tuple[float, int, int, str]] = []
    star_masks: List[int] = []
    plaq_masks: List[int] = []
    for x in range(2):
        for y in range(2):
            sm = (1 << e1(0, x, y)) | (1 << e1(1, x, y)) | (1 << e1(0, x - 1, y)) | (1 << e1(1, x, y - 1))
            terms.append((1.0, sm, 0, "star"))
            star_masks.append(sm)
            for pm in [
                (1 << e1(0, x, y)) | (1 << e1(1, x + 1, y)) | (1 << e1(0, x, y + 1)) | (1 << e1(1, x, y)),
                (1 << e1(2, x, y)) | (1 << e1(2, x + 1, y)),
                (1 << e1(2, x, y)) | (1 << e1(2, x, y + 1)),
            ]:
                terms.append((1.0, 0, pm, "plaq"))
                plaq_masks.append(pm)

    for q in range(12):
        if lam1 != 0.0:
            terms.append((lam1, 1 << q, 0, "z1"))
    z2_qubits = [12, 13, 14, 15]
    x_edges = [e1(0, x, y) for x in range(2) for y in range(2)]
    for k, ex in enumerate(x_edges):
        q2 = 12 + k
        if h2 != 0.0:
            terms.append((h2, 1 << q2, 0, "z2"))
        if g != 0.0:
            terms.append((g, (1 << ex) | (1 << q2), 0, "z1z2"))

    return GenericHamiltonianSpec(
        n_qubits=16,
        terms=terms,
        z1_qubits=list(range(12)),
        z2_qubits=z2_qubits,
        plaq_x_masks=plaq_masks,
        star_z_masks=star_masks,
    )
