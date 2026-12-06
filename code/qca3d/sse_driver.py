"""Python wrapper for sse3d binary (both generic ED cross-check mode and 3D cubic lattice PT-SSE mode)."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple
import numpy as np

from .ed_verify import GenericHamiltonianSpec


_HERE = Path(__file__).resolve().parent
SSE_EXE = _HERE / ("sse3d.exe" if os.name == "nt" else "sse3d")
SSE_SRC = _HERE / "sse3d.cpp"


def ensure_sse_exe() -> Path:
    """Return path to compiled sse3d binary, building from sse3d.cpp if missing or stale."""
    if not SSE_SRC.exists():
        raise FileNotFoundError(f"Missing C++ source {SSE_SRC}")
    src_bytes = SSE_SRC.read_bytes()
    src_tag = hashlib.sha256(src_bytes).hexdigest()[:12]
    src_mtime = SSE_SRC.stat().st_mtime
    tmp_cand = Path(tempfile.gettempdir()) / f"{SSE_EXE.stem}_{src_tag}{SSE_EXE.suffix}"
    if SSE_EXE.exists() and SSE_EXE.stat().st_mtime >= src_mtime:
        return SSE_EXE
    if tmp_cand.exists():
        return tmp_cand

    cxx = os.environ.get("CXX") or shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    if not cxx:
        raise RuntimeError("No C++17 compiler (g++/clang++/c++) found to build sse3d binary.")

    for cand in (SSE_EXE, tmp_cand):
        try:
            cand.parent.mkdir(parents=True, exist_ok=True)
            tmp_out = cand.with_name(f".{cand.stem}.{os.getpid()}{cand.suffix}")
            subprocess.run(
                [cxx, "-O2", "-std=c++17", str(SSE_SRC), "-o", str(tmp_out)],
                check=True,
                capture_output=True,
                text=True,
            )
            os.replace(tmp_out, cand)
            return cand
        except (PermissionError, OSError, subprocess.CalledProcessError):
            continue
    raise RuntimeError(f"Unable to compile {SSE_SRC} into any writable destination.")


def _gf2_nullspace_cycles(off_masks: Sequence[int]) -> List[List[int]]:
    """Compute a basis of F_2 nullspace vectors among off-diagonal operator x-masks
    (i.e. subsets whose XOR equals 0), returning lists of operator indices.
    """
    m = len(off_masks)
    if m == 0:
        return []
    # Find bit width
    max_b = max(x.bit_length() for x in off_masks)
    # Build matrix with rows = bits (max_b) and m columns, or solve transpose
    # Easier: track for each row (mask, combo_set) while eliminating columns = bits!
    basis: Dict[int, Tuple[int, int]] = {}  # pivot_bit -> (reduced_mask, combo_bitmask)
    cycles: List[List[int]] = []
    for idx, mask in enumerate(off_masks):
        cur_m = mask
        cur_c = 1 << idx
        while cur_m:
            lsb = cur_m & -cur_m
            piv = lsb.bit_length() - 1
            if piv in basis:
                bm, bc = basis[piv]
                cur_m ^= bm
                cur_c ^= bc
            else:
                basis[piv] = (cur_m, cur_c)
                cur_m = 0
                break
        else:
            # cur_m became 0 -> dependency cycle!
            cyc = [j for j in range(m) if (cur_c >> j) & 1]
            if cyc:
                cycles.append(cyc)
    return cycles


def write_generic_spec(spec: GenericHamiltonianSpec, path: Path) -> None:
    off_masks = [vx for _, _, vx, _ in spec.terms if vx != 0]
    cycles = _gf2_nullspace_cycles(off_masks)
    with path.open("w", encoding="utf-8") as f:
        f.write(
            f"{spec.n_qubits} {len(spec.terms)} {len(cycles)} "
            f"{len(spec.z1_qubits)} {len(spec.z2_qubits)} "
            f"{len(spec.plaq_x_masks)} {len(spec.star_z_masks)}\n"
        )
        for coeff, vz, vx, kind in spec.terms:
            f.write(f"{coeff:.16g} {vz} {vx} {kind}\n")
        for cyc in cycles:
            f.write(f"{len(cyc)} " + " ".join(str(x) for x in cyc) + "\n")
        f.write(" ".join(str(q) for q in spec.z1_qubits) + "\n")
        f.write(" ".join(str(q) for q in spec.z2_qubits) + "\n")
        f.write(" ".join(str(m) for m in spec.plaq_x_masks) + "\n")
        f.write(" ".join(str(m) for m in spec.star_z_masks) + "\n")


def run_generic_sse(
    spec: GenericHamiltonianSpec,
    beta: float,
    therm: int = 8000,
    meas: int = 80000,
    nbins: int = 20,
    seed: int = 12345,
) -> Dict[str, float]:
    with tempfile.TemporaryDirectory() as td:
        spec_path = Path(td) / "spec.txt"
        write_generic_spec(spec, spec_path)
        exe_path = ensure_sse_exe()
        cmd = [
            str(exe_path),
            "generic",
            str(spec_path),
            str(beta),
            str(therm),
            str(meas),
            str(nbins),
            str(seed),
        ]
        res = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return json.loads(res.stdout.strip().splitlines()[-1])


def run_lattice3d_sse(
    L: int,
    beta: float,
    h2: float,
    lam2: float,
    J: float,
    g: float,
    lam1_grid: Sequence[float],
    therm: int,
    meas: int,
    nbins: int,
    seed: int,
    out_csv: Path,
    init_mode: int = 2,
) -> List[Dict[str, float]]:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    lam_str = ",".join(f"{x:.8g}" for x in lam1_grid)
    exe_path = ensure_sse_exe()
    cmd = [
        str(exe_path),
        "lattice3d",
        str(L),
        f"{beta:.8g}",
        f"{h2:.8g}",
        f"{lam2:.8g}",
        f"{J:.8g}",
        f"{g:.8g}",
        lam_str,
        str(therm),
        str(meas),
        str(nbins),
        str(seed),
        str(out_csv),
        str(init_mode),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    rows: List[Dict[str, float]] = []
    with out_csv.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({k: float(v) for k, v in row.items()})
    return rows


def build_lattice3d_generic_spec(
    L: int, h2: float, lam1: float, lam2: float, J: float, g: float
) -> GenericHamiltonianSpec:
    """Build GenericHamiltonianSpec for an L x L x L periodic cubic lattice (N=6*L^3 <= 32 only for L=1 or N<=32;
    note L=2 has 48 qubits > 32, so for generic comparison we can test L=1 or pure-gauge 24-qubit L=2!
    """
    from .pauli_qca import CubicQCALattice
    lat = CubicQCALattice(L, L, L)
    assert lat.n_qubits <= 32, "Generic mode uses 32-bit state masks (max 32 qubits)"
    terms = []
    plaq_masks = []
    star_masks = []
    for x in range(L):
        for y in range(L):
            for z in range(L):
                st = lat.star_z(1, x, y, z)
                terms.append((1.0, st.vz, 0, "star"))
                star_masks.append(st.vz)
                for pl in ("xy", "xz", "yz"):
                    bp = lat.plaquette_x(1, pl, x, y, z)
                    terms.append((1.0, 0, bp.vx, "plaq"))
                    plaq_masks.append(bp.vx)
                for mu in range(3):
                    e1 = lat.edge_idx(1, mu, x, y, z)
                    e2 = lat.edge_idx(2, mu, x, y, z)
                    if h2 != 0: terms.append((h2, 1 << e2, 0, "z2"))
                    if lam1 != 0: terms.append((lam1, 1 << e1, 0, "z1"))
                    if lam2 != 0: terms.append((lam2, 0, 1 << e1, "x1"))
                    if J != 0: terms.append((J, 0, (1 << e1) | (1 << e2), "x1x2"))
                    if g != 0: terms.append((g, (1 << e1) | (1 << e2), 0, "z1z2"))
    return GenericHamiltonianSpec(
        n_qubits=lat.n_qubits,
        terms=terms,
        z1_qubits=[lat.edge_idx(1, mu, x, y, z) for x in range(L) for y in range(L) for z in range(L) for mu in range(3)],
        z2_qubits=[lat.edge_idx(2, mu, x, y, z) for x in range(L) for y in range(L) for z in range(L) for mu in range(3)],
        plaq_x_masks=plaq_masks,
        star_z_masks=star_masks,
    )
