# ROADMAP.md — Strategic Research Plan

> **North Star**: Establish a rigorous theoretical framework and constructive library of **Efficiently Computable QCAs & Generalized Locality-Preserving Dualities (EC-QCA / EC-sQCA)** that transcend the FDLU intrinsic sign-problem barrier—enabling unbiased, sign-problem-free QMC/SSE simulations of **perturbed Levin-Wen string-net models, non-Abelian topological phases, and their quantum phase transitions**, while pinpointing any fundamental complexity-theoretic obstructions.

---

## Phase 0: Repository Architecture, Audit & Conceptual Alignment (`COMPLETE`)
- [x] Archive collaborator's Oct 16 note, Dec 26 progress update, and legacy ChatGPT draft with SHA-256 provenance.
- [x] Perform rigorous peer-review audit of `Levin_Wen_QCA_SSE_note_zh.pdf` (separate valid obstructions from fixed-point bait-and-switch).
- [x] Digest primary literature: Shackleton (PRL 2026, arXiv:2509.03708) and Smith–Golan–Ringel (PRR 2020, arXiv:2005.05343).
- [x] Establish multi-agent governance (`AGENTS.md`, `STATE.md`, `CLAIMS_LEDGER.md`, `COLLABORATION_PROTOCOL.md`, `RSI_PROTOCOL.md`) and initial QCA/sign-problem taxonomy.

---

## Phase 1: Mathematical Foundations & Numerical Verification Lab (`NEXT`)

### Track T1 — Formalizing "Efficiently Computable QCA" (EC-QCA / EC-sQCA)
- **Goal**: Turn Wei's Dec 26 insight (*"寻找一种新的可有效计算的QCA是关键思路"*) into precise mathematics, reconciling Freedman–Hastings (2D tensor-product QCA = FDLU $\times$ shift) with Shackleton's gauged-SPT unitary and constrained-space dualities.
- **Concrete Outputs**:
  1. Rigorous definitions of **EC-QCA** (full tensor-product space), **EC-sQCA** (constrained/symmetric-algebra locality-preserving unitary), and **EC-Duality** (non-invertible / finite-bond-dimension MPO or sequential-circuit intertwiner).
  2. Precise characterization of *when* a transformation preserves SSE sign-freedom (monomial / generalized-permutation / Clifford / Kramers-paired fermionic classes) vs. *when* matrix-element computation explodes.
  3. Clarify the exact role of the **flux-free restriction** in Shackleton (2026) and whether flux-fluctuating perturbations destroy EC-sQCA locality.

### Track T2 — Reproducible Microscopic Laboratory (`src/lwqca/`)
- **Goal**: Build a tested, modular ED + SSE-sign diagnostic suite so every theoretical idea can be immediately stress-tested on small tori ($L_x \times L_y$).
- **Concrete Outputs**:
  1. Exact honeycomb/triangular microscopic Hamiltonians for 4 canonical benchmarks:
     - **Benchmark 1**: Toric Code & Double Semion ($\mathbb{Z}_2$ untwisted vs. twisted — Shackleton baseline).
     - **Benchmark 2**: $\mathrm{Rep}(S_3)$ Levin-Wen vs. Kitaev $\mathcal{D}(S_3)$ (non-Abelian, group-theoretical!).
     - **Benchmark 3**: Ising ($\mathrm{TY}(\mathbb{Z}_2)$) Levin-Wen (non-Abelian, non-group-theoretical, free-fermion parent!).
     - **Benchmark 4**: Fibonacci Levin-Wen (non-Abelian, irrational $d_\tau=\varphi$, computationally universal!).
  2. Independent verification of ChatGPT Appendix A's negative 3-step loop in $2\times 2$ Fibonacci ($N_e=12$, $\dim \mathcal{H}_{A_v=1}=175$) + exact computation of Hen's geometric-phase sign obstruction (minimum negative cycle length, $\langle \text{sign} \rangle_{\text{abs}}$).
  3. Automated `pytest` suite verifying Hermiticity, projector identities ($B_p^2 = B_p$), mutual commutation ($[B_p, B_{p'}]=0$), pentagon consistency, and exact Vidal (2022) degeneracy spectra.

---

## Phase 2: Constructing New Classes of Computable Beyond-FDLU Transformations (`CORE BREAKTHROUGH`)

We pursue **four parallel, falsifiable candidate families**—any single success is a major advance; sharp refutations map the true phase boundary of QMC simulability!

### Track T3 — Group-Theoretical Non-Abelian Levin-Wen via Computable Morita Dualities
- **Hypothesis**: Every **group-theoretical** Levin-Wen model (input UFC $\mathcal{C}$ Morita equivalent to $\mathrm{Vec}_G^\omega$, e.g., non-Abelian $\mathrm{Rep}(S_3)$, $\mathrm{Rep}(D_4)$, and group-theoretical Tambara–Yamagami categories) has negative $6j$-symbols in the string-net basis, **yet** admits an explicit, efficiently computable Morita / non-Abelian Fourier duality to a Shackleton-SPF Twisted Quantum Double $\mathcal{D}^\omega(G)$—yielding **SPF QMC for perturbed non-Abelian Levin-Wen models**!
- **Key Questions**:
  - What local perturbations in the $\mathrm{Rep}(S_3)$ string-net basis map to *diagonal* (hence SPF!) perturbations in $\mathcal{D}(S_3)$?
  - Is the Morita intertwiner implementable as a finite-depth/sequential local tensor map with $O(1)$ or $O(N)$ classical evaluation cost per SSE update?
- **Benchmark**: SSE simulation of a perturbed $\mathrm{Rep}(S_3)$ topological phase transition benchmarked against small-torus ED / DMRG.

### Track T4 — Ising Levin-Wen via Exact 2D Bosonization QCA $\to$ Wei's Majorana Semigroup QMC
- **Hypothesis**: Ising Levin-Wen ($\mathcal{Z}(\mathrm{Ising}) = \mathrm{Ising} \boxtimes \overline{\mathrm{Ising}}$) is *not* group-theoretical (cannot map to any TQD $\mathcal{D}^\omega(G)$), **yet** its topological order arises from gauging the $\mathbb{Z}_2^f$ fermion parity of a time-reversal-invariant pair of chiral superconductors ($p+ip$ + $p-ip$). Using **exact 2D bosonization** (Chen–Kapustin–Radicevic 2018 — a strictly local operator-algebra isomorphism on the constrained gauge space!), can we map a perturbed Ising Levin-Wen model to a **sign-problem-free Majorana/fermionic DQMC** protected by Zhong-Chao Wei's semigroup / Kramers-pair theorem?
- **Why This Is Huge**: Connects **Zhong-Chao Wei's own landmark work** (semigroup/Majorana sign-problem theory) directly to **non-group-theoretical non-Abelian Levin-Wen models**!

### Track T5 — 3D Non-FDLU Clifford / Monomial QCAs for 3D Topological & Walker-Wang Models
- **Hypothesis**: Unlike $d=2$ (where Freedman–Hastings forces tensor-product QCAs to be FDLU $\times$ shift), $d=3$ hosts **genuinely non-FDLU Clifford QCAs** (Haah, Shirley) that are **trivially computable classically** (conjugating Pauli strings in $O(1)$ time) and disentangle 3D Walker-Wang models hosting anomalous/chiral 2D surface topological orders. Applying an EC-QCA in $d=3$ yields genuinely beyond-FDLU SPF local Hamiltonians with non-trivial perturbations—realizing Wei's Oct 16 *"Given a QCA, we can map a sign-problem-free local Hamiltonian in SSE simulations to another one"* in its cleanest, most rigorous form!
- **Key Question**: Which perturbed 3D Walker-Wang / twisted 3D gauge models have an apparent sign problem in the physical basis that is completely removed by a 3D Clifford QCA?

### Track T6 — Quantifying the Complexity Wall for Doubled Fibonacci ($\mathcal{Z}(\mathrm{Fib})$)
- **Goal**: Rigorously determine *why* and *how steeply* computational cost blows up for Fibonacci Levin-Wen diagonalization / disentangling (validating and sharpening Wei's Dec 26 finding).
- **Questions**:
  1. Using explicit sequential quantum circuits (SQC) / tube-algebra / Pachner-move disentanglers for Fibonacci, what is the exact scaling of matrix-element evaluation cost and operator spreading for perturbed $H = -\sum_p B_p - h \sum_e |1\rangle_e\langle 1|$?
  2. Can *any* non-diagonal local basis / cluster / loop-gas / meron-cluster resummation cure the negative 3-step loop of Fibonacci under weak non-commuting perturbations, or is there a **no-go / complexity barrier** tied to irrational $d_\tau = \varphi$ or BQP/\#P-hardness?

---

## Phase 3: Large-Scale QMC Benchmarks & Manuscript Preparation (`FUTURE`)
- [ ] Perform large-scale sign-problem-free SSE (or hybrid DQMC) simulation on the most successful Track (T3, T4, or T5), accessing a genuine topological phase transition away from the fixed point.
- [ ] Cross-check against exact diagonalization (small systems) and literature / tensor-network benchmarks.
- [ ] Draft joint paper / technical note with Yin-Kai Yu, Zhong-Chao Wei, and Shen-Hao Xu in `manuscripts/`.

---

## Decision Gates
- **Gate 1 (End of Phase 1)**: Do we have a clean mathematical definition of EC-QCA/EC-sQCA AND independently verified ED code reproducing Double Semion + Fibonacci $2\times 2$ benchmarks?
- **Gate 2 (Mid Phase 2)**: Which of Tracks T3 (Morita $\mathrm{Rep}(S_3)$), T4 (Ising bosonization $\to$ Majorana), T5 (3D Clifford QCA) yields the sharpest analytical theorem + cleanest non-integrable QMC demonstration? Concentrate numerical firepower there!
