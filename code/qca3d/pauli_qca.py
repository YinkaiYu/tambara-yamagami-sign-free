"""Exact 12x12 Laurent symplectic matrix, real-space Pauli tables, and stabilizer checks
for the involutionary 3-fermion 3D Clifford QCA tilde_alpha_3F (Shirley et al., PRX Quantum 2022).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Tuple
import numpy as np

Monomial = Tuple[int, int, int]
LaurentPoly = frozenset[Monomial]


def poly(*terms: Monomial) -> LaurentPoly:
    """Construct an element of F_2[x^{+-1}, y^{+-1}, z^{+-1}] from monomials."""
    acc = set()
    for t in terms:
        if t in acc:
            acc.remove(t)
        else:
            acc.add(t)
    return frozenset(acc)


def poly_add(a: LaurentPoly, b: LaurentPoly) -> LaurentPoly:
    return a ^ b


def poly_conj(a: LaurentPoly) -> LaurentPoly:
    """Spatial inversion f(x, y, z) -> f(x^-1, y^-1, z^-1)."""
    return frozenset((-dx, -dy, -dz) for dx, dy, dz in a)


def poly_mul(a: LaurentPoly, b: LaurentPoly) -> LaurentPoly:
    acc = set()
    for x1, y1, z1 in a:
        for x2, y2, z2 in b:
            t = (x1 + x2, y1 + y2, z1 + z2)
            if t in acc:
                acc.remove(t)
            else:
                acc.add(t)
    return frozenset(acc)


def laurent_matmul(
    A: Sequence[Sequence[LaurentPoly]],
    B: Sequence[Sequence[LaurentPoly]],
) -> List[List[LaurentPoly]]:
    n, m, p = len(A), len(B), len(B[0])
    out = [[frozenset() for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for j in range(p):
            acc: LaurentPoly = frozenset()
            for k in range(m):
                if A[i][k] and B[k][j]:
                    acc = poly_add(acc, poly_mul(A[i][k], B[k][j]))
            out[i][j] = acc
    return out


def laurent_dagger(A: Sequence[Sequence[LaurentPoly]]) -> List[List[LaurentPoly]]:
    n, m = len(A), len(A[0])
    return [[poly_conj(A[j][i]) for j in range(n)] for i in range(m)]


# Exact 12x12 symplectic matrix tilde_alpha_3F = [B1 | B2 | F1 | F2]
# Rows ordered: (Z_1x, Z_1y, Z_1z, Z_2x, Z_2y, Z_2z, X_1x, X_1y, X_1z, X_2x, X_2y, X_2z)
_B1_BLOCK: List[List[LaurentPoly]] = [
    [poly((0, 0, 0)), poly(), poly()],
    [poly(), poly((0, 0, 0)), poly()],
    [poly(), poly(), poly((0, 0, 0))],
    [poly((1, 1, 1), (1, 0, 0)), poly((1, 1, 0), (0, 1, 0)), poly((1, 1, 1), (0, 1, 1))],
    [poly((1, -1, 0), (1, 0, 0)), poly((1, 1, 1), (1, 1, 0), (1, 0, 0), (0, 0, 0)), poly((1, 1, 1), (1, 0, 1))],
    [poly((1, 0, -1), (1, 0, 0)), poly((1, 1, -1), (1, 1, 0)), poly((1, 1, 0), (0, 0, 0))],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly(), poly((0, 1, 1), (0, 1, 0)), poly((0, 1, 1), (0, 0, 1))],
    [poly((1, 0, 1), (1, 0, 0)), poly(), poly((1, 0, 1), (0, 0, 1))],
    [poly((1, 1, 0), (1, 0, 0)), poly((1, 1, 0), (0, 1, 0)), poly()],
]

_B2_BLOCK: List[List[LaurentPoly]] = [
    [poly((0, -1, -1), (0, 0, 0)), poly((-1, 0, -1), (0, 0, -1)), poly((-1, 0, 0), (0, 0, 0))],
    [poly((0, -2, -1), (0, -1, -1)), poly((-1, -1, -1), (0, -1, -1), (0, 0, -1), (0, 0, 0)), poly((0, -1, 0), (0, 0, 0))],
    [poly((0, -1, -2), (0, -1, -1)), poly((0, 0, -2), (0, 0, -1)), poly((-1, -1, -1), (0, 0, -1))],
    [poly((0, 0, 0)), poly(), poly()],
    [poly(), poly((0, 0, 0)), poly()],
    [poly(), poly(), poly((0, 0, 0))],
    [poly(), poly((-1, 0, -1), (-1, 0, 0)), poly((-1, -1, 0), (-1, 0, 0))],
    [poly((0, -1, -1), (0, -1, 0)), poly(), poly((-1, -1, 0), (0, -1, 0))],
    [poly((0, -1, -1), (0, 0, -1)), poly((-1, 0, -1), (0, 0, -1)), poly()],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
]

_F1_BLOCK: List[List[LaurentPoly]] = [
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly((1, 1, 1), (1, 0, 0), (0, 1, 1), (0, 0, 0)), poly((1, 2, 1), (0, 2, 1), (0, 1, 1), (0, 0, 0)), poly((1, 1, 1), (0, 1, 2), (0, 1, 1), (0, 0, 1))],
    [poly((1, 1, 1), (1, -1, 0), (1, 0, 0), (0, -1, 0)), poly((1, 2, 1), (1, 1, 1), (0, -1, 0), (0, 0, 0)), poly((1, 1, 2), (1, 1, 1), (1, 0, 1), (0, -1, 1))],
    [poly((1, 1, 0), (1, 0, -1), (1, 0, 0), (0, 0, 0)), poly((1, 2, 0), (0, 1, 0), (0, 0, -1), (0, 0, 0)), poly((1, 1, 1), (1, 1, 0), (0, 0, 1), (0, 0, 0))],
    [poly((0, 0, 0)), poly(), poly()],
    [poly(), poly((0, 0, 0)), poly()],
    [poly(), poly(), poly((0, 0, 0))],
    [poly((0, 1, 1), (0, 0, 0)), poly((0, 2, 1), (0, 1, 1)), poly((0, 1, 2), (0, 1, 1))],
    [poly((1, 0, 1), (0, 0, 1)), poly((1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0)), poly((0, 0, 2), (0, 0, 1))],
    [poly((1, 0, 0), (0, 0, 0)), poly((0, 1, 0), (0, 0, 0)), poly((1, 1, 1), (0, 0, 1))],
]

_F2_BLOCK: List[List[LaurentPoly]] = [
    [poly((-1, -1, -1), (-1, 0, 0), (0, -1, -1), (0, 0, 0)), poly((-1, -1, -1), (-1, 1, 0), (-1, 0, 0), (0, 1, 0)), poly((-1, -1, 0), (-1, 0, 1), (-1, 0, 0), (0, 0, 0))],
    [poly((-1, -2, -1), (0, -2, -1), (0, -1, -1), (0, 0, 0)), poly((-1, -2, -1), (-1, -1, -1), (0, 1, 0), (0, 0, 0)), poly((-1, -2, 0), (0, -1, 0), (0, 0, 1), (0, 0, 0))],
    [poly((-1, -1, -1), (0, -1, -2), (0, -1, -1), (0, 0, -1)), poly((-1, -1, -2), (-1, -1, -1), (-1, 0, -1), (0, 1, -1)), poly((-1, -1, -1), (-1, -1, 0), (0, 0, -1), (0, 0, 0))],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly(), poly(), poly()],
    [poly((-1, -1, -1), (-1, 0, 0)), poly((-1, 1, 0), (-1, 0, 0)), poly((-1, 0, 1), (-1, 0, 0))],
    [poly((-1, -1, 0), (0, -1, 0)), poly((-1, -1, -1), (-1, -1, 0), (-1, 0, 0), (0, 0, 0)), poly((-1, -1, 1), (-1, -1, 0))],
    [poly((-1, -1, -1), (0, -1, -1)), poly((-1, -1, -1), (-1, 0, -1)), poly((-1, -1, 0), (0, 0, 0))],
    [poly((0, 0, 0)), poly(), poly()],
    [poly(), poly((0, 0, 0)), poly()],
    [poly(), poly(), poly((0, 0, 0))],
]

ALPHA_3F_LAURENT: List[List[LaurentPoly]] = [
    _B1_BLOCK[r] + _B2_BLOCK[r] + _F1_BLOCK[r] + _F2_BLOCK[r] for r in range(12)
]

QUBIT_LABELS = ("1x", "1y", "1z", "2x", "2y", "2z")
GEN_NAMES = ("B1x", "B1y", "B1z", "B2x", "B2y", "B2z", "F1x", "F1y", "F1z", "F2x", "F2y", "F2z")

# Explicit real-space Hermitian Pauli coordinate tables from wave1_gemini2_3d_qca.md Sec. 2.4:
# Each entry: (overall_sign, [(pauli_char, qubit_index, dx, dy, dz), ...])
# where qubit_index in {0:1x, 1:1y, 2:1z, 3:2x, 4:2y, 5:2z}.
REAL_SPACE_TABLES: Dict[str, Tuple[int, List[Tuple[str, int, int, int, int]]]] = {
    "B1x": (-1, [
        ("Z", 0, 0, 0, 0), ("Z", 4, 1, -1, 0), ("Z", 5, 1, 0, -1), ("Z", 3, 1, 0, 0),
        ("Y", 4, 1, 0, 0), ("Y", 5, 1, 0, 0), ("X", 4, 1, 0, 1), ("X", 5, 1, 1, 0),
        ("Z", 3, 1, 1, 1),
    ]),
    "B1y": (-1, [
        ("Z", 1, 0, 0, 0), ("Z", 4, 0, 0, 0), ("Y", 3, 0, 1, 0), ("X", 5, 0, 1, 0),
        ("X", 3, 0, 1, 1), ("Z", 4, 1, 0, 0), ("Z", 5, 1, 1, -1), ("Z", 3, 1, 1, 0),
        ("Z", 4, 1, 1, 0), ("Y", 5, 1, 1, 0), ("Z", 4, 1, 1, 1),
    ]),
    "B1z": (-1, [
        ("Z", 2, 0, 0, 0), ("Z", 5, 0, 0, 0), ("X", 3, 0, 0, 1), ("X", 4, 0, 0, 1),
        ("Y", 3, 0, 1, 1), ("Y", 4, 1, 0, 1), ("Z", 5, 1, 1, 0), ("Z", 3, 1, 1, 1),
        ("Z", 4, 1, 1, 1),
    ]),
    "B2x": (-1, [
        ("Z", 1, 0, -2, -1), ("Z", 2, 0, -1, -2), ("Z", 0, 0, -1, -1), ("Y", 1, 0, -1, -1),
        ("Y", 2, 0, -1, -1), ("X", 1, 0, -1, 0), ("X", 2, 0, 0, -1), ("Z", 0, 0, 0, 0),
        ("Z", 3, 0, 0, 0),
    ]),
    "B2y": (-1, [
        ("Z", 1, -1, -1, -1), ("Y", 0, -1, 0, -1), ("X", 2, -1, 0, -1), ("X", 0, -1, 0, 0),
        ("Z", 1, 0, -1, -1), ("Z", 2, 0, 0, -2), ("Z", 0, 0, 0, -1), ("Z", 1, 0, 0, -1),
        ("Y", 2, 0, 0, -1), ("Z", 1, 0, 0, 0), ("Z", 4, 0, 0, 0),
    ]),
    "B2z": (-1, [
        ("Z", 2, -1, -1, -1), ("X", 0, -1, -1, 0), ("X", 1, -1, -1, 0), ("Y", 0, -1, 0, 0),
        ("Y", 1, 0, -1, 0), ("Z", 2, 0, 0, -1), ("Z", 0, 0, 0, 0), ("Z", 1, 0, 0, 0),
        ("Z", 5, 0, 0, 0),
    ]),
    "F1x": (+1, [
        ("Z", 4, 0, -1, 0), ("X", 0, 0, 0, 0), ("Y", 3, 0, 0, 0), ("Y", 5, 0, 0, 0),
        ("X", 4, 0, 0, 1), ("Y", 3, 0, 1, 1), ("Z", 4, 1, -1, 0), ("Z", 5, 1, 0, -1),
        ("Z", 3, 1, 0, 0), ("Z", 4, 1, 0, 0), ("Y", 5, 1, 0, 0), ("X", 4, 1, 0, 1),
        ("Z", 5, 1, 1, 0), ("Z", 3, 1, 1, 1), ("Z", 4, 1, 1, 1),
    ]),
    "F1y": (-1, [
        ("Z", 4, 0, -1, 0), ("Z", 5, 0, 0, -1), ("X", 1, 0, 0, 0), ("Z", 3, 0, 0, 0),
        ("Y", 4, 0, 0, 0), ("Y", 5, 0, 0, 0), ("X", 4, 0, 0, 1), ("Y", 5, 0, 1, 0),
        ("Y", 3, 0, 1, 1), ("X", 4, 0, 1, 1), ("Y", 3, 0, 2, 1), ("Y", 4, 1, 1, 1),
        ("Z", 5, 1, 2, 0), ("Z", 3, 1, 2, 1), ("Z", 4, 1, 2, 1),
    ]),
    "F1z": (+1, [
        ("Z", 4, 0, -1, 1), ("X", 2, 0, 0, 0), ("Z", 5, 0, 0, 0), ("Z", 3, 0, 0, 1),
        ("X", 4, 0, 0, 1), ("Y", 5, 0, 0, 1), ("X", 4, 0, 0, 2), ("Y", 3, 0, 1, 1),
        ("Y", 3, 0, 1, 2), ("Z", 4, 1, 0, 1), ("Z", 5, 1, 1, 0), ("Z", 3, 1, 1, 1),
        ("Z", 4, 1, 1, 1), ("Y", 5, 1, 1, 1), ("Z", 4, 1, 1, 2),
    ]),
    "F2x": (+1, [
        ("Z", 1, -1, -2, -1), ("Y", 0, -1, -1, -1), ("Y", 2, -1, -1, -1), ("X", 1, -1, -1, 0),
        ("Y", 0, -1, 0, 0), ("Z", 1, 0, -2, -1), ("Z", 2, 0, -1, -2), ("Z", 0, 0, -1, -1),
        ("Z", 1, 0, -1, -1), ("Y", 2, 0, -1, -1), ("X", 1, 0, -1, 0), ("Z", 2, 0, 0, -1),
        ("Z", 0, 0, 0, 0), ("Z", 1, 0, 0, 0), ("X", 3, 0, 0, 0),
    ]),
    "F2y": (-1, [
        ("Z", 1, -1, -2, -1), ("Z", 2, -1, -1, -2), ("Z", 0, -1, -1, -1), ("Y", 1, -1, -1, -1),
        ("Y", 2, -1, -1, -1), ("X", 1, -1, -1, 0), ("Y", 2, -1, 0, -1), ("Y", 0, -1, 0, 0),
        ("X", 1, -1, 0, 0), ("Y", 0, -1, 1, 0), ("Y", 1, 0, 0, 0), ("X", 4, 0, 0, 0),
        ("Z", 2, 0, 1, -1), ("Z", 0, 0, 1, 0), ("Z", 1, 0, 1, 0),
    ]),
    "F2z": (+1, [
        ("Z", 1, -1, -2, 0), ("Z", 2, -1, -1, -1), ("Z", 0, -1, -1, 0), ("X", 1, -1, -1, 0),
        ("Y", 2, -1, -1, 0), ("X", 1, -1, -1, 1), ("Y", 0, -1, 0, 0), ("Y", 0, -1, 0, 1),
        ("Z", 1, 0, -1, 0), ("Z", 2, 0, 0, -1), ("Z", 0, 0, 0, 0), ("Z", 1, 0, 0, 0),
        ("Y", 2, 0, 0, 0), ("X", 5, 0, 0, 0), ("Z", 1, 0, 0, 1),
    ]),
}


def verify_laurent_symplectic_and_involution() -> Tuple[bool, bool, List[int]]:
    """Symbolically verify M^dag Omega M = Omega, M^2 = I_12, and even n_Y per column."""
    I12 = [[poly((0, 0, 0)) if i == j else poly() for j in range(12)] for i in range(12)]
    Omega = [[poly((0, 0, 0)) if j == (i + 6) % 12 else poly() for j in range(12)] for i in range(12)]
    sq = laurent_matmul(ALPHA_3F_LAURENT, ALPHA_3F_LAURENT)
    symp = laurent_matmul(laurent_matmul(laurent_dagger(ALPHA_3F_LAURENT), Omega), ALPHA_3F_LAURENT)
    n_ys = []
    for c in range(12):
        ny = sum(len(ALPHA_3F_LAURENT[r][c] & ALPHA_3F_LAURENT[r + 6][c]) for r in range(6))
        n_ys.append(ny)
    return symp == Omega, sq == I12, n_ys


def table_from_laurent_col(col: int) -> Tuple[int, List[Tuple[str, int, int, int, int]]]:
    """Convert column `col` of ALPHA_3F_LAURENT under P(vZ, vX) = prod_j X_j^{vX_j} Z_j^{vZ_j}
    into Hermitian Pauli product sign and sorted factor list.
    Because X_j Z_j = -i Y_j, n_Y even gives (-i)^n_Y = (-1)^{n_Y/2}.
    """
    terms: List[Tuple[str, int, int, int, int]] = []
    ny = 0
    for q in range(6):
        pz = ALPHA_3F_LAURENT[q][col]
        px = ALPHA_3F_LAURENT[q + 6][col]
        for dx, dy, dz in sorted(pz | px):
            z = (dx, dy, dz) in pz
            x = (dx, dy, dz) in px
            if z and x:
                ny += 1
                op = "Y"
            elif z:
                op = "Z"
            else:
                op = "X"
            terms.append((op, q, dx, dy, dz))
    if ny % 2 != 0:
        raise ValueError(f"Odd n_Y={ny} in column {col}")
    sign = -1 if ((ny // 2) & 1) else +1
    return sign, terms


@dataclass(frozen=True)
class PauliOp:
    """N-qubit Pauli operator in Shirley convention:
    (-1)^sign_bit * (i)^0 * prod_j X_j^{vx_j} Z_j^{vz_j},
    or equivalently (-1)^{sign_bit} * (-i)^{popcount(vx & vz)} * prod_j (Hermitian P_j).
    Note: valid only for Hermitian/anti-Hermitian words tracked via real phase (-1)^sign_bit
    provided all generators satisfy P_j^2 = I (even n_Y) or pairwise commute/anticommute.
    """
    vz: int
    vx: int
    sign_bit: int  # 0 -> +1, 1 -> -1

    def mul(self, other: "PauliOp") -> "PauliOp":
        # (X^{a1} Z^{b1})(X^{a2} Z^{b2}) = (-1)^{b1 . a2} X^{a1^a2} Z^{b1^b2}
        flip = (self.vz & other.vx).bit_count() & 1
        return PauliOp(self.vz ^ other.vz, self.vx ^ other.vx, self.sign_bit ^ other.sign_bit ^ flip)

    def commutes_with(self, other: "PauliOp") -> bool:
        return (((self.vz & other.vx) ^ (self.vx & other.vz)).bit_count() & 1) == 0

    def weight(self) -> int:
        return (self.vz | self.vx).bit_count()

    def n_y(self) -> int:
        return (self.vz & self.vx).bit_count()

    def sign(self) -> int:
        return -1 if self.sign_bit else +1

    def herm_sign(self) -> int:
        """Overall sign in the Hermitian {I, X, Y, Z} basis (valid when n_y is even)."""
        ny = self.n_y()
        if ny & 1:
            raise ValueError("Operator is anti-Hermitian (odd n_Y)")
        return -1 if (self.sign_bit ^ ((ny // 2) & 1)) else +1

    def act_on_z(self, zbits: int) -> Tuple[int, int]:
        """Compute P |zbits> = coeff * |zbits'> in computational Z-basis.
        Returns (coeff, zbits') where coeff in {+1, -1} (requires even n_Y or integer matrix elem?
        Wait: X^vx Z^vz |z> = (-1)^{vz . z} |z ^ vx> which is ALWAYS +-1 in Shirley convention!).
        """
        flip = (self.vz & zbits).bit_count() & 1
        coeff = -1 if (self.sign_bit ^ flip) else +1
        return coeff, zbits ^ self.vx


class CubicQCALattice:
    """Periodic Lx x Ly x Lz cubic lattice with 6 qubits per unit cell (2 flavors x 3 edges)."""

    def __init__(self, Lx: int, Ly: int | None = None, Lz: int | None = None):
        self.Lx = Lx
        self.Ly = Lx if Ly is None else Ly
        self.Lz = Lx if Lz is None else Lz
        self.n_cells = self.Lx * self.Ly * self.Lz
        self.n_qubits = 6 * self.n_cells
        self.img_Z: List[PauliOp] = []
        self.img_X: List[PauliOp] = []
        self._build_images()

    def qidx(self, q: int, x: int, y: int, z: int) -> int:
        cx = x % self.Lx
        cy = y % self.Ly
        cz = z % self.Lz
        return ((cx * self.Ly + cy) * self.Lz + cz) * 6 + q

    def edge_idx(self, flavor: int, mu: int, x: int, y: int, z: int) -> int:
        """flavor in {1, 2}, mu in {0:x, 1:y, 2:z}."""
        return self.qidx(3 * (flavor - 1) + mu, x, y, z)

    def _build_images(self) -> None:
        self.img_Z = [PauliOp(0, 0, 0)] * self.n_qubits
        self.img_X = [PauliOp(0, 0, 0)] * self.n_qubits
        for x in range(self.Lx):
            for y in range(self.Ly):
                for z in range(self.Lz):
                    for q in range(6):
                        j = self.qidx(q, x, y, z)
                        vz, vx = 0, 0
                        for r in range(6):
                            for dx, dy, dz in ALPHA_3F_LAURENT[r][q]:
                                vz ^= 1 << self.qidx(r, x + dx, y + dy, z + dz)
                            for dx, dy, dz in ALPHA_3F_LAURENT[r + 6][q]:
                                vx ^= 1 << self.qidx(r, x + dx, y + dy, z + dz)
                        self.img_Z[j] = PauliOp(vz, vx, 0)

                        vz, vx = 0, 0
                        for r in range(6):
                            for dx, dy, dz in ALPHA_3F_LAURENT[r][q + 6]:
                                vz ^= 1 << self.qidx(r, x + dx, y + dy, z + dz)
                            for dx, dy, dz in ALPHA_3F_LAURENT[r + 6][q + 6]:
                                vx ^= 1 << self.qidx(r, x + dx, y + dy, z + dz)
                        self.img_X[j] = PauliOp(vz, vx, 0)

    def single_z(self, q: int, x: int, y: int, z: int) -> PauliOp:
        return PauliOp(1 << self.qidx(q, x, y, z), 0, 0)

    def single_x(self, q: int, x: int, y: int, z: int) -> PauliOp:
        return PauliOp(0, 1 << self.qidx(q, x, y, z), 0)

    def from_hermitian_factors(self, sign: int, factors: Sequence[Tuple[str, int, int, int, int]]) -> PauliOp:
        """Convert Hermitian product `sign * prod P_q(dx,dy,dz)` into PauliOp (Shirley convention)."""
        # Note: Y = i X Z -> (-i)^1 (X Z) for each Y factor? Wait: X Z = -i Y -> Y = i X Z!
        # Let's multiply single-site Hermitian Paulis carefully!
        # Any product of commuting/distinct-site Paulis: if distinct sites, prod_Y (i X_j Z_j) = i^{n_Y} P(vZ, vX).
        # To handle potential wrapping collisions on small L cleanly, multiply site-by-site via PauliOp
        # Wait: on a single qubit, Y = i X Z. Over Z_4 phase, track i-power explicitly!
        vz = 0
        vx = 0
        phase_mod4 = 0 if sign == 1 else 2
        for pchar, q, dx, dy, dz in factors:
            j = self.qidx(q, dx, dy, dz)
            bit = 1 << j
            if pchar == "Z":
                # (X^ax Z^bz) * Z = X^ax Z^{bz^1}
                vz ^= bit
            elif pchar == "X":
                # (X^ax Z^bz) * X = (-1)^{bz} X^{ax^1} Z^bz
                if (vz >> j) & 1:
                    phase_mod4 = (phase_mod4 + 2) & 3
                vx ^= bit
            elif pchar == "Y":
                # Y = i X Z -> (X^ax Z^bz) * (i X Z) = i * (-1)^{bz} X^{ax^1} Z^{bz^1}
                phase_mod4 = (phase_mod4 + 1) & 3
                if (vz >> j) & 1:
                    phase_mod4 = (phase_mod4 + 2) & 3
                vx ^= bit
                vz ^= bit
            else:
                raise ValueError(f"Unknown Pauli {pchar}")
        if phase_mod4 not in (0, 2):
            raise ValueError(f"Non-real Pauli product phase i^{phase_mod4}")
        return PauliOp(vz, vx, 1 if phase_mod4 == 2 else 0)

    def apply_alpha(self, op: PauliOp) -> PauliOp:
        """Apply tilde_alpha_3F at full +-1 operator level."""
        res = PauliOp(0, 0, op.sign_bit)
        vx, vz = op.vx, op.vz
        while vx:
            lsb = vx & -vx
            j = lsb.bit_length() - 1
            res = res.mul(self.img_X[j])
            vx ^= lsb
        while vz:
            lsb = vz & -vz
            j = lsb.bit_length() - 1
            res = res.mul(self.img_Z[j])
            vz ^= lsb
        return res

    def star_z(self, flavor: int, x: int, y: int, z: int) -> PauliOp:
        """6-body Z-star A_v^{(Z, flavor)} around vertex (x,y,z)."""
        res = PauliOp(0, 0, 0)
        for mu, dx, dy, dz in (
            (0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0),
            (0, -1, 0, 0), (1, 0, -1, 0), (2, 0, 0, -1),
        ):
            j = self.edge_idx(flavor, mu, x + dx, y + dy, z + dz)
            res = res.mul(PauliOp(1 << j, 0, 0))
        return res

    def plaquette_x(self, flavor: int, plane: str, x: int, y: int, z: int) -> PauliOp:
        """4-body X-plaquette B_p^{(X, flavor)} in plane in {'xy', 'xz', 'yz'}."""
        if plane == "xy":
            edges = [(0, 0, 0, 0), (1, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0)]
        elif plane == "xz":
            edges = [(0, 0, 0, 0), (2, 1, 0, 0), (0, 0, 0, 1), (2, 0, 0, 0)]
        elif plane == "yz":
            edges = [(1, 0, 0, 0), (2, 0, 1, 0), (1, 0, 0, 1), (2, 0, 0, 0)]
        else:
            raise ValueError(f"Unknown plane {plane}")
        res = PauliOp(0, 0, 0)
        for mu, dx, dy, dz in edges:
            j = self.edge_idx(flavor, mu, x + dx, y + dy, z + dz)
            res = res.mul(PauliOp(0, 1 << j, 0))
        return res

    def physical_plaquette(self, flavor: int, plane: str, x: int, y: int, z: int) -> PauliOp:
        """Physical plaquette tilde_B_p^{(flavor)} = tilde_alpha_3F(B_p^{(X, flavor)})."""
        return self.apply_alpha(self.plaquette_x(flavor, plane, x, y, z))

    def wilson_loop_x(self, axis: int, flavor: int = 1) -> PauliOp:
        """Non-contractible electric loop prod X_{flavor, axis} along axis in {0,1,2}."""
        res = PauliOp(0, 0, 0)
        if axis == 0:
            for x in range(self.Lx):
                res = res.mul(PauliOp(0, 1 << self.edge_idx(flavor, 0, x, 0, 0), 0))
        elif axis == 1:
            for y in range(self.Ly):
                res = res.mul(PauliOp(0, 1 << self.edge_idx(flavor, 1, 0, y, 0), 0))
        elif axis == 2:
            for z in range(self.Lz):
                res = res.mul(PauliOp(0, 1 << self.edge_idx(flavor, 2, 0, 0, z), 0))
        else:
            raise ValueError(axis)
        return res

    def membrane_z(self, axis: int, flavor: int = 1) -> PauliOp:
        """Non-contractible dual magnetic membrane prod Z_{flavor, axis} normal to `axis`."""
        res = PauliOp(0, 0, 0)
        if axis == 0:
            for y in range(self.Ly):
                for z in range(self.Lz):
                    res = res.mul(PauliOp(1 << self.edge_idx(flavor, 0, 0, y, z), 0, 0))
        elif axis == 1:
            for x in range(self.Lx):
                for z in range(self.Lz):
                    res = res.mul(PauliOp(1 << self.edge_idx(flavor, 1, x, 0, z), 0, 0))
        elif axis == 2:
            for x in range(self.Lx):
                for y in range(self.Ly):
                    res = res.mul(PauliOp(1 << self.edge_idx(flavor, 2, x, y, 0), 0, 0))
        else:
            raise ValueError(axis)
        return res

    def model1_stabilizers(self) -> List[PauliOp]:
        return list(self.img_Z)

    def model2_stabilizers(self) -> List[PauliOp]:
        """{A_v^(Z,1), tilde_B_p^(1), B_{2,e}} for all v, p, e."""
        ops: List[PauliOp] = []
        for x in range(self.Lx):
            for y in range(self.Ly):
                for z in range(self.Lz):
                    ops.append(self.star_z(1, x, y, z))
                    for plane in ("xy", "xz", "yz"):
                        ops.append(self.physical_plaquette(1, plane, x, y, z))
                    for mu in range(3):
                        ops.append(self.img_Z[self.edge_idx(2, mu, x, y, z)])
        return ops

    def logical_operators_model2(self) -> Tuple[List[PauliOp], List[PauliOp]]:
        """Return ([Zbar_x, Zbar_y, Zbar_z], [Xbar_x, Xbar_y, Xbar_z]) in physical frame."""
        zbars = [self.apply_alpha(self.wilson_loop_x(k, flavor=1)) for k in range(3)]
        xbars = [self.apply_alpha(self.membrane_z(k, flavor=1)) for k in range(3)]
        return zbars, xbars


def gf2_rank(ops: Sequence[PauliOp], n_qubits: int) -> int:
    """Compute F_2 rank of the symplectic check matrix of a list of PauliOps."""
    rows = np.zeros((len(ops), 2 * n_qubits), dtype=np.uint8)
    for i, op in enumerate(ops):
        vz, vx = op.vz, op.vx
        while vz:
            lsb = vz & -vz
            j = lsb.bit_length() - 1
            rows[i, j] = 1
            vz ^= lsb
        while vx:
            lsb = vx & -vx
            j = lsb.bit_length() - 1
            rows[i, n_qubits + j] = 1
            vx ^= lsb
    r = 0
    ncols = 2 * n_qubits
    for c in range(ncols):
        piv = -1
        for i in range(r, len(rows)):
            if rows[i, c]:
                piv = i
                break
        if piv == -1:
            continue
        if piv != r:
            rows[[r, piv]] = rows[[piv, r]]
        mask = rows[:, c].astype(bool)
        mask[r] = False
        rows[mask] ^= rows[r]
        r += 1
    return r
