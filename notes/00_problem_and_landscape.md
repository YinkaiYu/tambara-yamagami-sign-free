# Technical Background: Levin-Wen Models, QCAs & the Sign Problem

> Objective baseline summarizing the physical setup, key definitions, and established results from the collaborator notes, primary literature, and our canonical derivations ([`01`](01_tambara_yamagami_positive_sse.md), [`02`](02_beyond_fdlu_framework_and_boundaries.md), [`03`](03_3d_clifford_qca_sse.md)).

---

## 1. Model Setup

For a unitary fusion category (UFC) $\mathcal{C}$ with string types $I = \{1, a, b, \dots\}$, fusion rules $a \times b = \sum_c N_{ab}^c c$, quantum dimensions $d_a$ ($D^2 = \sum_a d_a^2$), and unitary $F$-symbols $[F_d^{abc}]_{ef}$, the Levin-Wen string-net Hamiltonian on a honeycomb torus is
$$H_{\text{LW}} = -\sum_v A_v - \sum_p B_p, \qquad B_p = \frac{1}{D^2}\sum_{s \in I} d_s B_p^s.$$
- $A_v$ checks string-fusion rules at vertex $v$ (diagonal in the edge basis).
- $B_p$ fluctuates plaquette $p$ via six sequential $F$-moves.
- On the vertex-allowed subspace $\mathcal{H}_{A_v=1}$, all $A_v$ and $B_p$ are mutually commuting Hermitian projectors.

**Scope of the QMC problem**: The unperturbed fixed point $H_{\text{LW}}$ already has an analytically computable partition function via fusion counting (Vidal, PRB 2022; Ritz-Zwilling et al., PRB 2024). The physically nontrivial QMC/SSE target is **perturbed, non-integrable Hamiltonians**
$$H(\lambda) = H_{\text{LW}} + \lambda V_{\text{local}}$$
(e.g., string tension $-h\sum_e |1\rangle_e\langle 1|$ or gauge-matter interactions) that drive topological phase transitions.

---

## 2. Key Distinctions (Avoid Conflating These!)

| Concept | Precise Meaning |
| :--- | :--- |
| **Locally stoquastic** | Each local Hamiltonian term $h_b$ has all off-diagonal matrix elements $\le 0$ in the computational basis. |
| **SSE sign-problem-free (Hen 2021)** | Every closed SSE walk $\langle z | (-H_{b_1})\cdots(-H_{b_n}) | z \rangle \ge 0$. For weighted-permutation terms, equivalent to $H = U H_{\text{stoq}} U^\dagger$ for some (possibly non-local) **diagonal phase unitary** $U = \sum_z e^{i\theta_z}|z\rangle\langle z|$. |
| **FDLU** | Finite-depth, finite-range local unitary circuit on the full tensor-product Hilbert space $\mathcal{H}_{\text{full}}$. Defines Smith–Golan–Ringel's "intrinsic sign problem." |
| **Unconstrained 2D QCA** | Strictly locality-preserving unitary automorphism of all local operators on 2D $\mathcal{H}_{\text{full}}$. By Freedman–Hastings (CMP 2020), stably equivalent to $\text{FDLU} \times \text{shift}$. |
| **Subspace / Algebra-restricted QCA** | A unitary (possibly non-local on $\mathcal{H}_{\text{full}}$) that restricts to a locality-preserving map on a constrained physical operator subalgebra (e.g., Shackleton's gauged-SPT $\tilde{U}$ on the locally flux-free gauge-invariant algebra). |
| **Twisted Quantum Double (TQD)** | Dijkgraaf–Witten model $\mathcal{D}^\omega(G)$ for a finite group $G$ and 3-cocycle $\omega \in H^3(G, U(1))$, equivalent to the group-like Levin-Wen model $\mathcal{C} = \mathrm{Vec}_G^\omega$. |

---

## 3. Established Landscape (Verified, 2026-12-06)

1. **FDLU & full-space QCA boundaries**: By Smith, Golan & Ringel (2020) and Seo, You, Kim & Cho (2025), non-positive modular data obstructs making local 2D Hamiltonians locally stoquastic by any FDLU; furthermore, topological local indistinguishability ($P O P = c(O)P$) forbids any bounded-spread unitary on $\mathcal{H}_{\text{full}}$ from diagonalizing a topologically degenerate torus Levin-Wen model into a product basis, and Freedman–Hastings (2020) restricts unconstrained 2D full-space QCAs to $\text{FDLU} \times \text{shift}$.
2. **Global torus holonomy boundary inside Shackleton's TQD construction ([`02_beyond_fdlu_framework_and_boundaries.md`](02_beyond_fdlu_framework_and_boundaries.md))**: Across all 167 third-cohomology classes of $\mathbb{Z}_2, \mathbb{Z}_3, \mathbb{Z}_4, S_3, D_4, Q_8, \mathbb{Z}_2^3$, we proved $\Phi_\omega(a,b,c)=+1\;\forall(a,b,c) \iff \mathrm{GSD}(\mathcal{D}^\omega(G), T^2)=\mathrm{GSD}(\mathcal{D}(G),T^2)$. Every Type-III twist of $\mathbb{Z}_2^3$ produces $\Phi_\omega=-1$ on $168/512$ commuting triples across $42$ anomalous spatial holonomies, generating $-|G|^{-N_v}<0$ SSE walks at $E_0+1$ on $T^2$ unless holonomy regularity is projected.
3. **2D non-Abelian group-theoretical string-nets via Morita circuits + $\tilde{U}$ ([`02_beyond_fdlu_framework_and_boundaries.md`](02_beyond_fdlu_framework_and_boundaries.md))**: Composing Lootens et al.'s depth-3 Morita FDLU $V_{\mathrm{Vec}_G^\omega}^{\mathcal{C}}$ with Shackleton's $\tilde{U}$ cures both native $6j$-symbol sign loops and FDLU modular obstructions at $O(1)$ mapping cost for perturbed non-Abelian models such as $\mathrm{Rep}(S_3)$ and twisted $\mathcal{C}(S_3, \omega_{(0,1)}, \mathbb{Z}_2, 1)$ along flux-preserving electric-condensation lines.
4. **2D non-TQD Tambara–Yamagami string-nets via exact non-diagonal subspace duality ([`01_tambara_yamagami_positive_sse.md`](01_tambara_yamagami_positive_sse.md))**: All $\mathrm{TY}(A,\chi,\epsilon)$ string-net models—including $\mathcal{Z}(\mathrm{Ising})$ ($d_\sigma=\sqrt{2} \notin \mathbb{Z}$) and complex $\mathrm{TY}(\mathbb{Z}_3, \chi, +1)$—admit an exact, non-negative SSE representation at arbitrary temperature and finite vertex energy $K_v$ for arbitrary $\sigma$-grade tensions $V(x)$ and polynomial fiber-rank cost, without ever diagonalizing the full Levin-Wen Hamiltonian. Benchmarked against exact diagonalization (531,441 states) and used up to $L=16$ to measure the $\mathcal{Z}(\mathrm{Ising}) \to \text{TC}$ transition.
5. **3D full-space non-FDLU Clifford QCA ([`03_3d_clifford_qca_sse.md`](03_3d_clifford_qca_sse.md))**: In 3D, non-trivial Clifford QCAs escape Freedman–Hastings. The involutionary Clifford QCA $\tilde{\alpha}_{3F}$ ($\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$) maps both perturbed 3F Walker–Wang ($\mathrm{GSD}=1$) and coupled twisted $\mathbb{Z}_2$ topological orders ($\mathrm{GSD}=8\to 1$) isospectrally to sign-problem-free 3D stoquastic models with $O(1)$ observable mapping, verified against ED and simulated via parallel-tempering SSE up to $L=10$ ($6{,}000$ qubits) with $\langle\mathrm{sign}\rangle \equiv 1$. By contrast, fermionic-point-charge 3D TC (`FcBl`) excludes full-algebra QCA maps onto bosonic TC, permitting positive SSE along matching-bond hops without QCA on even-$L$ tori.
6. **Computational-cost wall in Doubled Fibonacci ([`02_beyond_fdlu_framework_and_boundaries.md`](02_beyond_fdlu_framework_and_boundaries.md))**: Independently verified negative 3-step walks ($-\varphi^{-6}/\mathcal{D}^6$ on ordinary hexagons and $-\varphi^{-4}/\mathcal{D}^6$ on $2\times 2$ tori) rule out diagonal phase unitaries and single-edge/constraint-preserving product rotations, while explicit non-Abelian Fibonacci fibers scale exponentially as $\Theta(\varphi^{2L})$ on periodic strips and quadratic $L_k^2$ fusion-tree widths preclude an Abelian character reduction like Eq. (8) of [`01`](01_tambara_yamagami_positive_sse.md).
