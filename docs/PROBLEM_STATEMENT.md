# Problem Statement, Definitions & Canonical Notation

## 1. Ultimate Scientific Goal

We seek to understand **which classes of locality-preserving unitary transformations (QCAs) and generalized dualities beyond finite-depth local unitaries (FDLUs)** can eliminate the Quantum Monte Carlo (QMC) / Stochastic Series Expansion (SSE) sign problem for **topologically ordered lattice models**—with **Levin-Wen string-net models** (and their non-integrable perturbations driving topological phase transitions) as our central proving ground.

Specifically, we aim to resolve two coupled questions:
1. **Constructive Question (*"Finding new efficiently computable QCAs"*)**:
   Following Zhong-Chao Wei's Dec 26 synthesis, what concrete families of **Efficiently Computable QCAs / Subspace-QCAs / Categorical Dualities** go strictly beyond FDLUs, map local Hamiltonians to local sign-problem-free (SPF) Hamiltonians (or map local operators to local operators in an SPF representation), and allow **polynomial-time classical SSE/QMC simulation away from exactly solvable fixed points**?
2. **Obstruction Question (*"Where does computational cost blow up?"*)**:
   For general non-Abelian Levin-Wen models (such as doubled Fibonacci $\mathcal{Z}(\mathrm{Fib})$), what is the exact mathematical and computational-complexity source of the prohibitive cost of diagonalizing/disentangling unitaries? Is there a sharp boundary separating **computably cureable** topological orders (e.g., TQDs, group-theoretical fusion categories, free-fermion-parent Ising?) from **computationally intractable** ones (e.g., universal non-Abelian theories like Fibonacci)?

---

## 2. Model Definition: Levin-Wen String-Net Hamiltonian

Given a **unitary fusion category (UFC)** $\mathcal{C}$ with simple objects (string types) $I = \{1, a, b, \dots\}$, fusion rules $a \times b = \sum_c N_{ab}^c c$, quantum dimensions $d_a$ ($D^2 = \sum_a d_a^2$), and unitary $F$-symbols $[F_d^{abc}]_{ef}$ satisfying the pentagon equation:

On an oriented trivalent lattice (canonically the honeycomb lattice) embedded on a closed surface $\Sigma$ (typically the 2-torus $T^2$ with $N_v$ vertices, $N_e$ edges, $N_p$ plaquettes):
- **Full microscopic tensor-product Hilbert space**: $\mathcal{H}_{\text{full}} = \bigotimes_{e=1}^{N_e} \mathbb{C}^{|I|}$, with computational basis $\{ |\{j_e\}\rangle \}$.
- **Fixed-point Hamiltonian**:
  $$H_{\text{LW}} = -\sum_{v} A_v - \sum_{p} B_p,$$
  where:
  - $A_v$ projects onto fusion-allowed (string-net) configurations at vertex $v$ (diagonal in the edge basis).
  - $B_p = \frac{1}{D^2} \sum_{s \in I} d_s B_p^s$ acts on the 6 boundary edges of plaquette $p$ (conditioned on the 6 outer legs) by inserting a loop of type $s$ via six sequential $F$-moves; $B_p$ is a Hermitian projector on the vertex-constrained subspace $\mathcal{H}_{\text{sn}} = \{|\psi\rangle \in \mathcal{H}_{\text{full}} : A_v |\psi\rangle = |\psi\rangle\;\forall v\}$ (and $[A_v, B_p] = [B_p, B_{p'}] = 0$).
- **Non-integrable perturbed Hamiltonian (the true QMC target!)**:
  $$H(\lambda) = H_{\text{LW}} + \lambda V_{\text{local}},$$
  e.g., string tension $V = -\sum_e |1\rangle_e\langle 1|$, diagonal edge interactions, or gauge-matter couplings driving confinement/condensation topological phase transitions.

---

## 3. Canonical Terminology (Never Conflate!)

| Symbol / Term | Precise Meaning in This Repository |
| :--- | :--- |
| **Stoquastic** | All off-diagonal matrix elements of $H$ (or each local term $H_b$) in computational basis $\{|z\rangle\}$ satisfy $\langle z'|H_b|z\rangle \le 0$ ($z' \neq z$). |
| **SSE-SPF (Hen / Shackleton)** | For decomposition $H = \sum_b H_b$, every closed walk weight $(-1)^n \langle z | H_{b_1}\cdots H_{b_n} | z \rangle \ge 0$. Equivalent (for weighted-permutation terms) to $H = U H_{\text{stoq}} U^\dagger$ for some (possibly non-local!) **diagonal phase unitary** $U = \sum_z e^{i\theta_z}|z\rangle\langle z|$. |
| **FDLU** | Finite-Depth Local Unitary circuit on $\mathcal{H}_{\text{full}}$ (depth $O(1)$, gate radius $O(1)$). Preserves topological order and defines Smith–Golan–Ringel's "intrinsic sign problem." |
| **Tensor-Product QCA** | Strictly locality-preserving unitary automorphism $U$ of the full local operator algebra on $\mathcal{H}_{\text{full}}$ (radius $R = O(1)$). By Freedman–Hastings (2020), in $d=2$ stably $\text{QCA} = \text{FDLU} \times \text{shift}$; in $d=3$, genuinely non-FDLU QCAs exist! |
| **Subspace / Algebra QCA (sQCA)** | Unitary $U$ (possibly non-local on $\mathcal{H}_{\text{full}}$) that restricts to a locality-preserving automorphism of a *physical / constrained* local operator subalgebra $\mathcal{A}_{\text{phys}}$ (e.g., Shackleton's gauged SPT unitary $\tilde{U}$ on the flux-free gauge-invariant algebra; Chen–Kapustin 2D bosonization). |
| **SQC / MPO Duality** | Sequential Quantum Circuit (depth $O(L)$) or finite-bond-dimension MPO/PEPO intertwiner mapping between distinct gapped phases / Morita-equivalent string-nets (e.g., $\mathrm{Rep}(G) \leftrightarrow \mathcal{D}(G)$). |
| **EC-QCA / EC-sQCA** | **Efficiently Computable** QCA / sQCA: preserves locality (on $\mathcal{H}_{\text{full}}$ or $\mathcal{A}_{\text{phys}}$) AND admits $O(1)$ or $\mathrm{poly}(N)$ classical evaluation of transformed local matrix elements / SSE update weights and local observables. |
| **TQD** | Twisted Quantum Double $\mathcal{D}^\omega(G)$ (Dijkgraaf–Witten theory for finite group $G$ and 3-cocycle $\omega \in H^3(G, U(1))$, equivalent to Levin-Wen with $\mathcal{C} = \mathrm{Vec}_G^\omega$). |

---

## 4. Benchmark Hierarchy of Test Models

We systematically ladder from solved baselines to the hardest open cases:

1. **Toric Code** ($\mathcal{C} = \mathrm{Vec}_{\mathbb{Z}_2}$, untwisted): Trivially stoquastic in standard basis.
2. **Double Semion** ($\mathcal{C} = \mathrm{Vec}_{\mathbb{Z}_2}^\omega$, Abelian TQD): FDLU-intrinsic sign problem, cured by Shackleton's diagonal EC-sQCA $\tilde{U}$ in flux-free sectors (plus diagonal perturbations).
3. **$\mathrm{Rep}(S_3)$ Levin-Wen** (Non-Abelian, group-theoretical): Negative $6j$-symbols in string-net basis, yet Morita equivalent to stoquastic $\mathcal{D}(S_3)$ — **prime candidate for computable non-Abelian Morita duality (Track T3)**.
4. **Ising Levin-Wen** ($\mathcal{C} = \mathrm{Ising} = \mathrm{TY}(\mathbb{Z}_2)$, non-group-theoretical): Not Morita equivalent to any TQD; quantum dimension $d_\sigma = \sqrt{2}$; parent to time-reversal-invariant $p\pm ip$ Majoranas — **prime candidate for 2D bosonization $\to$ Wei semigroup Majorana QMC (Track T4)**.
5. **3D Walker-Wang Models** (e.g., 3-fermion / semion surface): Host genuinely **non-FDLU 3D Clifford QCAs** — **prime candidate for unconstrained-space beyond-FDLU EC-QCA (Track T5)**.
6. **Doubled Fibonacci** ($\mathcal{C} = \mathrm{Fib}$, non-Abelian, irrational $d_\tau = \varphi$, TQC-universal): Exhibits negative 3-step SSE loop ruling out diagonal unitaries in edge basis — **prime testbed for quantifying the complexity barrier (Track T6)**.
