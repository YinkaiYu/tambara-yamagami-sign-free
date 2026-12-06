"""Finite-volume checks of both standalone CT solvers, including the physical time seam."""
import itertools
import json
import os
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
from scipy.sparse.csgraph import connected_components
from scipy.sparse import eye

from honeycomb import Honeycomb
from ising_ty.microscopic import TY, allowed_states, oriented_parts, projector, reduce_entries
from ising_ty.thermal import Space, thermal, winding
from ising_ty.verify import ResidueTY
from ty_hpc.build import build, HERE


@pytest.fixture(scope="module")
def binaries(tmp_path_factory):
    return build(tmp_path_factory.mktemp("ty_hpc"))


def run(exe, **kwargs):
    args = [str(a) for k, v in kwargs.items() for a in ("--" + k.replace("_", "-"), v)]
    output = subprocess.check_output([exe, *args], text=True)
    return json.loads(output) if "out" not in kwargs else json.loads(Path(kwargs["out"]).read_text())


def compare(sample, exact, limit=2.5):
    pulls = {}
    for k, truth in exact.items():
        mean, se = sample[k], sample[k + "_se"]
        assert mean is not None and se is not None and se >= 0, k
        if se == 0:
            assert mean == pytest.approx(truth, abs=2e-13), k
        else:
            pulls[k] = float((mean - truth) / se)
    worst = max(pulls, key=lambda k: abs(pulls[k]))
    print(f"{worst} {pulls[worst]:+.3f} SE")
    assert max(map(abs, pulls.values())) <= limit, pulls


def projected_replicates(exe, exact, seed, **settings):
    # Equal-length independent chains. Propagate their within-chain
    # delete-bin errors in quadrature for the equally weighted mean.
    seeds = np.random.SeedSequence(seed).generate_state(8, dtype=np.uint64)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda s: run(exe, seed=int(s), **settings), seeds))
    pooled = {}
    for k in exact:
        pooled[k] = np.mean([r[k] for r in rows])
        pooled[k + "_se"] = np.linalg.norm([r[k + "_se"] for r in rows])/len(rows)
    compare(pooled, exact)
    return rows


def bonds(L):
    for y in range(L):
        for x in range(L):
            for dx, dy in [(1, 0), (0, 1), (1, -1)]:
                u, v = x + dx, y + dy
                yield y * L + x, (v % L) * L + u % L, int(u >= L) + 2 * int(v < 0 or v >= L)


@pytest.mark.parametrize("L", [3, 6])
def test_triangles(L, binaries):
    edges = list(bonds(L))
    used = []
    for a in range(L * L):
        _, b, ab = edges[3 * a]
        _, c, ac = edges[3 * a + 1]
        i, j, bc = edges[3 * c + 2]
        assert (i, j) == (c, b)
        assert ab ^ ac ^ bc == 0
        assert len({(p % L - p // L) % 3 for p in (a, b, c)}) == 3
        used.extend([3 * a, 3 * a + 1, 3 * c + 2])
        for w in range(4):
            signs = [(-1) ** ((s & w).bit_count()) for s in (ab, bc, ac)]
            for s in itertools.product([-1, 1], repeat=3):
                v = [sg * s[k] * s[(k + 1) % 3] for k, sg in enumerate(signs)]
                count = v.count(-1)
                assert count in (0, 2)
                u = 0.37
                np.testing.assert_allclose(np.exp(-u * sum(v)), np.exp(-3 * u) *
                                           (1 + count * np.expm1(4 * u) / 2))
    assert sorted(used) == list(range(3 * L * L))
    run(binaries["ty_projected_sse"], L=L, h=-0.45, sweeps=8, bins=2, therm=2)


def test_signed_graph_cycles():
    # Exhaust all edge masks of a triangle and all colorings of its vertices.
    # Also exercise one open AFM bridge, its self-loop, and a parallel pair.
    check = r"""
    #include "cluster_graph.hpp"
    int main() {
        ty::Graph g;
        for (int a=0; a<16; ++a) for (int b=0; b<16; ++b) for (int c=0; c<16; ++c) {
            g.reset(3); g.join(0,1,a); g.join(1,2,b); g.join(2,0,c);
            for (int twist=0; twist<8; ++twist) {
                int count=0, mask=twist|8;
                auto agrees=[&](int spins,int i,int j,int k) {
                    int n=0;
                    for (int bit=1;bit<=8;bit*=2) n+=bool(k & mask & bit);
                    return (((spins>>i)^(spins>>j)^n)&1)==0;
                };
                for (int s=0;s<8;++s)
                    count+=agrees(s,0,1,a) && agrees(s,1,2,b) && agrees(s,2,0,c);
                if (count!=2*int(g.allowed(twist))) return 1;
            }
        }
        for (int t=0; t<8; ++t) {
            g.reset(2); g.join(0,1,8);
            if (!g.allowed(t)) return 2;
            g.join(0,1,8);
            if (!g.allowed(t)) return 3;
            g.join(0,0,8);
            if (g.allowed(t)) return 4;
        }
    }
    """
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / ("cycles.exe" if os.name == "nt" else "cycles")
        subprocess.run([os.environ.get("CXX", "g++"), "-O3", "-std=c++17", "-I", str(HERE),
                        "-x", "c++", "-", "-o", exe], input=check, text=True, check=True)
        subprocess.run([exe], check=True)


@lru_cache(maxsize=16)
def dual_spectra(L, h):
    # Same physical H as dual_ed.py. Diagonalize each exact global-flip parity
    # block on one representative of each complementary pair of bit strings.
    N = L * L
    ids = np.arange(2**N)
    spins = 1 - 2 * ((ids[:, None] >> np.arange(N)) & 1)
    half = len(ids) // 2
    reps = ids[:half]
    mag = spins[:half].mean(axis=1)
    sub = (np.arange(N) % L - np.arange(N) // L) % 3
    sums = np.stack([spins[:half, sub == i].sum(axis=1) for i in range(3)])
    mk = ((2 * sums[0] - sums[1] - sums[2]) + 1j * np.sqrt(3) * (sums[1] - sums[2])) / (2*N)
    k2 = abs(mk)**2
    angles = np.divide((mk**6).real, k2**3, out=np.zeros(half), where=k2 > 0)
    diag = np.stack([mag**2, mag**4, k2, k2**2, (mk**6).real, angles, abs(mk)])
    spectra = []
    for w in range(4):
        z = sum((-1)**((seam & w).bit_count()) * spins[:half, i] * spins[:half, j]
                for i, j, seam in bonds(L))
        for parity in (1, -1):
            H = np.diag(-N/2 - h*z)
            for p in range(N):
                target = reps ^ (1 << p)
                crossed = target >= half
                target[crossed] ^= len(ids)-1
                H[reps, target] -= np.where(crossed, parity, 1) / 2
            E, vec = np.linalg.eigh(H)
            probabilities = vec**2
            spectra.append((w, parity, E, z @ probabilities, diag @ probabilities))
    return spectra


def dual_exact(L, beta, h, d, fixed=None, fixed_time=None):
    N = L**2
    partition = np.zeros((4, 2))
    e = e2 = signed = 0.
    moments = np.zeros(7)
    for w, parity, E, z, diag in dual_spectra(L, h):
        if fixed is not None and w != fixed:
            continue
        for t in (0, 1):
            if fixed_time is not None and t != fixed_time:
                continue
            weights = np.exp(-beta*E) * parity**t * (d*d if (w, t) == (0, 0) else d) / 2
            partition[w, t] += weights.sum()
            e += E @ weights
            e2 += (E**2) @ weights
            signed += z @ weights
            if w == 0:
                moments += diag @ weights
    Z = partition.sum()
    e, e2, signed = np.array([e, e2, signed]) / Z
    result = dict(E_per_face=e/N, Cv_per_face=beta**2*(e2-e**2)/N,
                  x_density=(1-signed/(3*N))/2, Bp=(-e-h*signed)/N,
                  P_w_nonzero=partition[1:].sum()/Z, P_t1=partition[:, 1].sum()/Z)
    result.update(zip(("P_w00", "P_w10", "P_w01", "P_w11"), partition.sum(axis=1)/Z))
    if partition[0].sum():
        m2, m4, k2, k4, re6, cos, ab = moments/partition[0].sum()
        result.update(P_t1_given_w0=partition[0, 1]/partition[0].sum(), M2_w0=m2, M4_w0=m4,
                      U4_FM_w0=1-m4/(3*m2**2))
        if L % 3 == 0:
            result.update(mK2_w0=k2, mK4_w0=k4, U4_clock_w0=1-k4/(2*k2**2),
                          Re_mK6_w0=re6, cos6theta_w0=cos, abs_mK_w0=ab)
    return result, partition


@pytest.mark.parametrize("d", [2, 3])
@pytest.mark.parametrize("h", [-0.25, -0.45, 0.12])
def test_projected_ed(binaries, d, h):
    beta = 2.25
    exact, _ = dual_exact(3, beta, h, d)
    projected_replicates(binaries["ty_projected_sse"], exact, 20261206, L=3,
                         beta=beta, h=h, d=d, therm=2048, sweeps=65536, bins=32)


@pytest.mark.parametrize("d", [2, 3])
def test_projected_tempering_ed(binaries, d):
    beta = 3.6
    exact, _ = dual_exact(3, beta, -0.32, d)
    for key in ("P_w00", "P_t1_given_w0"):
        exact["sampled_" + key] = exact[key]
    rows = projected_replicates(binaries["ty_projected_sse"], exact, 20261206, L=3, d=d,
                                beta=beta, h=-0.32, pt_replicas=6, pt_beta_min=1.2,
                                therm=1024, sweeps=16384, bins=32)
    for row in rows:
        rates = [row[f"pt_swap_rate_{r}_{r+1}"] for r in range(5)]
        assert all(0 < rate < 1 for rate in rates)
        assert row["pt_swap_rate"] == pytest.approx(np.mean(rates))


@pytest.mark.parametrize("space,time", [(0, 0), (0, 1), (None, 1)])
def test_projected_fixed_time_ed(binaries, space, time):
    exact, _ = dual_exact(3, 3.6, -0.32, 2, fixed=space, fixed_time=time)
    opts = {} if space is None else dict(fixed_space=space)
    rows = projected_replicates(binaries["ty_projected_sse"], exact, 20261206, L=3, d=2,
                                beta=3.6, h=-0.32, fixed_time=time, therm=2048,
                                sweeps=65536, bins=32, **opts)
    for row in rows:
        assert row["P_t1"] == pytest.approx(time)
        if space == 0:
            assert row["P_w00"] == 1


@pytest.mark.parametrize("space", [0, 2])
def test_fixed_space_and_initial_slice(binaries, space):
    exe = binaries["ty_projected_sse"]
    with tempfile.TemporaryDirectory() as tmp:
        csv = Path(tmp) / "clock.csv"
        opts = dict(dump_clock=csv) if space == 0 else {}
        result = run(exe, L=3, h=-0.25, beta=2.25, d=3, fixed_space=space, slice="initial",
                     out=Path(tmp)/"summary.json", therm=2048, bins=48, sweeps=49152, seed=803, **opts)
        exact, _ = dual_exact(3, 2.25, -0.25, 3, fixed=space)
        compare(result, exact)
        if space == 0:
            dump = np.genfromtxt(csv, delimiter=",", names=True)
            assert set(dump["t"]) == {0, 1} and np.all(dump["w"] == 0)
            m = dump["Re_mK"] + 1j*dump["Im_mK"]
            assert np.mean(abs(m)**2) == pytest.approx(result["mK2_w0"])
            assert np.mean((m**6).real) == pytest.approx(result["Re_mK6_w0"])
        else:
            assert result["mK2_w0"] is None and result["M2_w0_se"] is None


def little_endian(mask, width):
    return format(int(mask), f"0{width}b")[::-1]


def probe(exe, d, rows, L=2):
    data = "".join(f"{x} {eta} {q}\n" for x, eta, q in rows)
    output = subprocess.check_output([exe, "--d", str(d), "--L", str(L), "--rank-input", "-"],
                                     input=data, text=True)
    return list(map(int, output.split()))


@pytest.fixture(scope="module")
def ising():
    s = Space(TY(2, 1), 2, 2)
    assert s.dimension == 531441
    return s


def test_ising_ranks(binaries, ising):
    fibers, holonomy = ising.fibers()
    # Include all physical (q,x) pairs, all distinct good-face projectors and
    # their zero ranks. Canonical eta=0 on bad faces, 0 on active, 1 on inactive.
    sectors = {(q, x) for q, mask, x in fibers}
    good = {int(q): int(g) for q, g in zip(ising.q, ising.good)}
    boundaries = [sum(1 << e for e in rim) for rim, _ in ising.lat.faces]
    rows, exact = [], []
    for q, x in sorted(sectors):
        g = good[q]
        choices = [p for p in range(4) if g >> p & 1]
        for inactive in itertools.product(range(2), repeat=len(choices)):
            exc = sum(i << p for p, i in zip(choices, inactive))
            rows.append((little_endian(x, 12), little_endian(exc, 4), little_endian(q, 8)))
            active = g ^ exc
            rank = fibers[q, active, x]
            exact.append(rank)
            # A kink pair spanning the time origin changes the initial grade.
            # Check its unchanged trace against the microscopic fibers.
            for p in choices:
                if active >> p & 1:
                    assert fibers.get((q, active, x ^ boundaries[p]), 0) == rank
    assert sum(exact) == ising.dimension
    assert set(holonomy.values()) == {2}
    assert probe(binaries["ty_fullspace_sse"], 2, rows) == exact


def test_z3_character_resolved_ranks(binaries):
    # Microscopic finite-field matrices certify each individual character.
    # thermal.Space.fibers() combines the two nontrivial Z3 characters.
    cat = ResidueTY(3, 1)
    lat = Honeycomb(2, 2)
    admissible = allowed_states(cat, lat)
    groups = {}
    for s in admissible:
        x = sum((v == 3) << i for i, v in enumerate(s))
        groups.setdefault(x, []).append(s)
    rows, exact = [], []
    for x, states in groups.items():
        projectors = []
        for face in lat.faces:
            parts = oriented_parts(cat, states, face, hw=True)[:3]
            projectors.append([reduce_entries(cat, sum(cat.roots[-a*k % 3]*parts[a] for a in range(3))
                                                  * pow(3, -1, cat.prime)) for k in range(3)])
        for eta in itertools.product(range(3), repeat=4):
            M = eye(len(states), dtype=np.int64, format="csr")
            for ops, k in zip(projectors, eta):
                M = reduce_entries(cat, M @ ops[k])
            rank = int(M.diagonal().sum() % cat.prime)
            assert rank <= len(states) < cat.prime
            if eta == (0, 0, 0, 0):
                assert rank == (3 if winding(lat, x) else 9)
            rows.append((little_endian(x, 12), "".join(map(str, eta)), "1"*8))
            exact.append(rank)
    assert sum(exact) == len(admissible)
    # Two unresolved opposite nonzero charges. Both possible assignments contribute.
    for i, j in itertools.combinations(range(8), 2):
        q = 255 ^ (1 << i) ^ (1 << j)
        good = 0
        for rim, legs in lat.faces:
            corners = {frozenset((rim[k-1], rim[k], legs[k])) for k in range(6)}
            good += all(q >> v & 1 for v, vertex in enumerate(lat.vertices)
                        if frozenset(vertex) in corners)
        rows.append(("0"*12, "1212", little_endian(q, 8)))
        exact.append(2 * 3**(5-good))
    assert probe(binaries["ty_fullspace_sse"], 3, rows) == exact


@pytest.mark.parametrize("d", [2, 3])
def test_extensive_defect_rank(binaries, d):
    # Nonzero divergence at every vertex, subject to overall neutrality.
    L = 9
    N = L**2
    rows = [("0"*(3*N), "0"*N, "0"*(2*N))]
    exact = d**N * ((d-1)**(2*N) + d-1)
    assert exact > 2**64
    assert probe(binaries["ty_fullspace_sse"], d, rows, L=L) == [exact]


def ab_expectation(s, beta, h, K, Z):
    # The rank-zero complement outside support contributes exactly zero.
    # Use the microscopic Abelian loop matrix within each block of the Hamiltonian.
    P = sum(projector(s.cat, v) for v in s.ops).tocsr()
    A = sum(sum(v[:2])/2 for v in s.ops).tocsr()
    P.eliminate_zeros()
    nc, lab = connected_components(P, directed=False)
    z = np.array([s.edges - 2*int(x).bit_count() for x in s.x[s.support]])
    q = np.array([int(a).bit_count() for a in s.q[s.support]])
    total = 0.
    for i in range(nc):
        ix = np.flatnonzero(lab == i)
        H = -P[ix, :][:, ix].toarray() - np.diag(h*z[ix] + K*q[ix])
        E, U = np.linalg.eigh(H)
        Aii = A[ix, :][:, ix].toarray()
        total += np.exp(-beta*E) @ np.sum(U.conj()*(Aii @ U), axis=0).real
    return total/(s.np*Z)


@pytest.mark.parametrize("K,beta", [(0.75, 0.9), (1.4, 1.4)])
@pytest.mark.parametrize("h", [0.11, -0.21])
def test_fullspace_ed(binaries, ising, K, beta, h):
    ed = thermal(ising.spectrum(h, K), beta, ising)
    valid = thermal(ising.spectrum(h, K, admissible=True), beta, ising)["Z"]/ed["Z"]
    q = -(ed["E"] + ed["B"]*ising.np + h*ed["z"]*ising.edges)/(K*2*ising.np)
    _, projected = dual_exact(2, beta, h, 2)
    odd = projected[:, 1].sum()*np.exp(beta*K*2*ising.np)/ed["Z"]
    exact = dict(E_per_face=ed["E"]/ising.np, Cv_per_face=ed["Cv"]/ising.np,
                 Bp_mean=ed["B"], Bp_ab_mean=ab_expectation(ising, beta, h, K, ed["Z"]),
                 sign_x_mean=ed["z"], x_density=(1-ed["z"])/2, Qv_mean=q,
                 sign=1., p_all_valid=valid, p_all_odd=odd)
    sample = run(binaries["ty_fullspace_sse"], L=2, beta=beta, h=h, Kv=K, replicas=4,
                 therm=4096, sweeps=131072, bins=64, seed=261206)
    compare(sample, exact)

@pytest.fixture(scope="module")
def z3_blocks():
    """Stream the 4^12 states and retain microscopic matrices only on local support."""
    lat, cat = Honeycomb(2, 2), TY(3, 1)
    corner_masks = []
    for rim, legs in lat.faces:
        corners = {frozenset((rim[k-1], rim[k], legs[k])) for k in range(6)}
        corner_masks.append(sum(1 << v for v, edges in enumerate(lat.vertices)
                                if frozenset(edges) in corners))
    # Any two good faces cover every vertex on this torus. Translation
    # supplies the other three copies of the one-good-face subspace.
    assert all(i | j == 255 for i, j in itertools.combinations(corner_masks, 2))
    pop = np.array([i.bit_count() for i in range(256)])
    frozen = np.zeros((9, 13), dtype=np.int64)
    subsets = [[], []]
    for lo in range(0, 4**12, 2**16):
        ids = np.arange(lo, lo+2**16, dtype=np.uint32)
        digits = ((ids[:, None] >> (2*np.arange(12, dtype=np.uint32))) & 3).astype(np.uint8)
        q = np.zeros(len(ids), dtype=np.uint8)
        for v, (i, j, k) in enumerate(lat.vertices):
            a, b, c = digits[:, i], digits[:, j], digits[:, k]
            n = (a == 3).astype(np.uint8) + (b == 3) + (c == 3)
            q |= ((n == 2) | ((n == 0) & ((a+c) % 3 == b))).astype(np.uint8) << v
        none = np.logical_and.reduce([(q & g) != g for g in corner_masks])
        num_sigma = (digits[none] == 3).sum(axis=1)
        frozen += np.bincount(13*pop[q[none]] + num_sigma, minlength=117).reshape(9, 13)
        subsets[0].append(digits[((q & corner_masks[0]) == corner_masks[0]) & (q != 255)])
        subsets[1].append(digits[q == 255])
    blocks = []
    for sub, mult, faces in zip(subsets, (4, 1), (lat.faces[:1], lat.faces)):
        digits = np.concatenate(sub)
        states = list(map(tuple, digits.tolist()))
        ops = [oriented_parts(cat, states, face, hw=True) for face in faces]
        B = sum(projector(cat, v) for v in ops).tocsr()
        A = sum(sum(v[:3])/3 for v in ops).tocsr()
        B.data[abs(B.data) < 1e-13] = 0
        B.eliminate_zeros()
        nc, labels = connected_components(B, directed=False)
        q = sum(np.fromiter((s[j] in cat.fuse(s[i], s[k]) for s in states), int)
                for i, j, k in lat.vertices)
        z = 12-2*(digits == 3).sum(axis=1)
        for component in range(nc):
            ix = np.flatnonzero(labels == component)
            assert np.all(q[ix] == q[ix[0]])
            blocks.append((mult, q[ix[0]], z[ix], B[ix, :][:, ix].toarray(), A[ix, :][:, ix].toarray()))
    assert frozen.sum() + sum(mult*len(z) for mult, _, z, _, _ in blocks) == 4**12
    return frozen, blocks


@pytest.mark.parametrize("h", [-0.21, 0.11])
def test_z3_fullspace_ed(binaries, z3_blocks, h):
    beta, K = 1.4, 1.4
    frozen, blocks = z3_blocks
    total = np.zeros(8)
    for q, n in zip(*np.nonzero(frozen)):
        z = 12-2*n
        E = -K*q-h*z
        total += frozen[q, n]*np.exp(-beta*E)*np.array([1, E, E**2, z, 0, 0, q, q == 8])
    for mult, q, z, B, A in blocks:
        E, U = np.linalg.eigh(-B-np.diag(h*z+K*q))
        bz = np.sum(U.conj()*(B @ U), axis=0).real
        ab = np.sum(U.conj()*(A @ U), axis=0).real
        weight = mult*np.exp(-beta*E)
        total += [weight.sum(), weight @ E, weight @ E**2, (z @ abs(U)**2) @ weight,
                  weight @ bz, weight @ ab, q*weight.sum(), (q == 8)*weight.sum()]
    Z = total[0]
    _, E, E2, z, B, A, q, valid = total/Z
    _, projected = dual_exact(2, beta, h, 3)
    exact = dict(E_per_face=E/4, Cv_per_face=beta**2*(E2-E**2)/4, Bp_mean=B/4,
                 Bp_ab_mean=A/4, Qv_mean=q/8, p_all_valid=valid, sign_x_mean=z/12,
                 x_density=(1-z/12)/2, sign=1, p_all_odd=projected[:, 1].sum()*np.exp(8*beta*K)/Z)
    sample = run(binaries["ty_fullspace_sse"], L=2, d=3, h=h, beta=beta, Kv=K, replicas=4,
                 therm=4096, sweeps=131072, bins=64, seed=261206)
    compare(sample, exact)


@pytest.mark.parametrize("replicas,init", [(1, "random"), (5, "valid")])
def test_fullspace_power_ladder(binaries, replicas, init):
    row = run(binaries["ty_fullspace_sse"], L=2, d=3, beta=0.9, replicas=replicas,
              pt_power=1.5, init=init, therm=16, sweeps=256, bins=8, seed=13)
    betas = 0.9*np.linspace(0, 1, replicas)**1.5 if replicas > 1 else [0.9]
    np.testing.assert_allclose(row["pt_betas"], betas)
    assert row["init"] == init and row["pt_power"] == 1.5
    links = {k for k in row if k.startswith("pt_swap_rate_") and not k.endswith("_se")}
    assert links == {f"pt_swap_rate_{r}_{r+1}" for r in range(replicas-1)}
    assert all(0 < row[k] <= 1 for k in links)
    assert row["kinks_per_face"] == pytest.approx(0.9*(row["Bp_mean"]-row["Bp_ab_mean"]/2))
    assert 0 <= row["p_edge_neighborhood_no_kinks"] <= row["p_face_no_kinks"] <= 1


@pytest.mark.parametrize("K,h,beta", [(3.0, 0.12, 2.0), (0.6, -0.30, 3.333),
                                      (1.6, 0.12, 3.333)])
def test_fullspace_L4_defect_mixing(binaries, K, h, beta):
    def chain(seed, init):
        start = time.perf_counter()
        row = run(binaries["ty_fullspace_sse"], L=4, d=2, Kv=K, h=h, beta=beta,
                  replicas=24, pt_power=1, therm=16384, sweeps=65536, bins=64,
                  seed=seed, init=init)
        print(f"seed {seed}, {time.perf_counter()-start:.3f} s, "
              f"kinks/face {row['kinks_per_face']:.5f}, kink-free fractions "
              f"face {row['p_face_no_kinks']:.5f}, edge neighborhood "
              f"{row['p_edge_neighborhood_no_kinks']:.5f}")
        return row

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(chain, (11, 29), ("random", "valid"))
    for row in (a, b):
        assert 0 < row["p_all_valid"] < 1
    names = ("E_per_face", "Cv_per_face", "Qv_mean", "p_all_valid", "Bp_mean", "sign_x_mean")
    errors = [np.hypot(a[k+"_se"], b[k+"_se"]) for k in names]
    assert all(se > 0 for se in errors)
    pulls = {k: (a[k]-b[k])/se for k, se in zip(names, errors)}
    print("seed 11 vs 29", {k: round(z, 3) for k, z in pulls.items()})
    assert max(map(abs, pulls.values())) <= 2.5, pulls


