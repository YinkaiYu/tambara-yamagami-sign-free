# Problem Landscape: QCA, Dualities & Sign-Problem-Free Levin-Wen Models

> Unified physics reference summarizing the model, definitions, what is proven vs. open, and the landscape of computable transformations beyond FDLU.

---

## 1. The Physical Setup

For a unitary fusion category (UFC) $\mathcal{C}$ with string types $I = \{1, a, b, \dots\}$, fusion rules $a \times b = \sum_c N_{ab}^c c$, quantum dimensions $d_a$ ($D^2 = \sum_a d_a^2$), and unitary $F$-symbols $[F_d^{abc}]_{ef}$, the Levin-Wen string-net Hamiltonian on a honeycomb torus is
$$H_{\text{LW}} = -\sum_v A_v - \sum_p B_p, \qquad B_p = \frac{1}{D^2}\sum_{s \in I} d_s B_p^s.$$
Here $A_v$ enforces valid string fusion at each vertex (diagonal in the edge basis) and $B_p$ fluctuates plaquettes via $F$-moves; all $A_v, B_p$ are commuting Hermitian projectors on the vertex-allowed subspace $\mathcal{H}_{A_v=1}$.

**The real QMC target** is not the unperturbed fixed point (whose partition function is analytically computable via fusion counting; Vidal 2022), but **perturbed, non-integrable Hamiltonians** such as
$$H(\lambda) = H_{\text{LW}} + \lambda V_{\text{local}}$$
(e.g., string tension $-h\sum_e |1\rangle_e\langle 1|$ or gauge-matter couplings) driving topological phase transitions.

---

## 2. Resolving the Apparent Paradox About "QCA Diagonalization"

Three statements look contradictory until we distinguish *which* Hilbert space and *which* locality class is meant:

1. **Xu–Wei (Oct 16) & Wei (Dec 26)**: Indications suggest Levin-Wen can be diagonalized by a QCA, yet the unitary's computational cost is generically too high; TQD uses a simply computable QCA beyond FDLU.
2. **Local-indistinguishability no-go** *(proven; see `archive/AUDIT_ChatGPT_note.md` Sec. 2)*: On the **full microscopic tensor-product space $\mathcal{H}_{\text{full}}$** of a torus with topological degeneracy $\text{GSD} > 1$ ($POP = c(O)P$), **no bounded-range unitary** can make $H_{\text{LW}}$ diagonal in the microscopic product basis.
3. **Freedman–Hastings (CMP 2020)**: Every **unconstrained 2D tensor-product QCA** is stably equivalent to an $\text{FDLU} \times \text{shift}$—which preserves topological order and therefore **cannot** bypass Smith–Golan–Ringel (2020)'s FDLU obstruction!

**Why Shackleton (2026) still breaks through**:
- Shackleton's gauged-SPT unitary $\tilde{U}$ is **non-local on $\mathcal{H}_{\text{full}}$** (escaping Freedman–Hastings and Smith–Golan–Ringel!), yet **strictly diagonal** in the computational basis AND **locality-preserving on the flux-free gauge-invariant operator algebra**.
- Because $\tilde{U}$ is diagonal, SSE closed-loop weights in the original basis are completely invariant under $\tilde{U}$ (Hen 2021)—so you never even need to compute $\tilde{U}$ during QMC, and arbitrary diagonal perturbations stay sign-problem-free!

---

## 3. Taxonomy of Transformations Beyond FDLU

For a unitary/duality $U$ to cure the sign problem of a *perturbed* Hamiltonian $H = H_0 + \lambda V$ in practice, it must simultaneously provide: **(1) locality preservation** (at least on physical observables/algebra), **(2) sign-freedom in the target representation** (stoquastic, SSE closed-loop positive, or fermionic/Majorana semigroup positive), and **(3) efficient classical computability** of transformed matrix elements or update weights.

| Class | Domain & Locality | Escapes 2D FDLU Obstruction? | Classical Cost | Canonical Example |
| :--- | :--- | :---: | :--- | :--- |
| **FDLU** | Full $\mathcal{H}_{\text{full}}$, finite depth | No (defines SGR no-go) | $O(1)$ | Bosonic SPT entangler (Levin–Gu) |
| **Unconstrained 2D QCA** | Full 2D $\mathcal{H}_{\text{full}}$, radius $O(1)$ | No ($\simeq \text{FDLU}\times\text{shift}$) | $O(1)$ | Lattice shift $\times$ FDLU |
| **Unconstrained 3D QCA** | Full 3D $\mathcal{H}_{\text{full}}$, radius $O(1)$ | **Yes** | **$O(1)$ for Clifford** | Haah / Shirley 3D Clifford QCA (Walker-Wang) |
| **Subspace / Algebra QCA (sQCA)** | Non-local on $\mathcal{H}_{\text{full}}$, local on physical subalgebra $\mathcal{A}_{\text{phys}}$ | **Yes** | **Zero** (diagonal $\tilde{U}$) or **$O(1)$** (bosonization) | Shackleton gauged-SPT $\tilde{U}$; Chen–Kapustin 2D bosonization |
| **Categorical / MPO / SQC Duality** | Constrained/symmetric sector; finite-$\chi$ MPO or linear-depth SQC | **Yes** | Low for group-theoretical Morita; generically **high** | $\mathrm{Rep}(S_3) \leftrightarrow \mathcal{D}(S_3)$; general LW sequential disentangler |
| **Generic Eigenbasis Diagonalizer** | Maps $H_{\text{LW}}$ to syndrome + fusion-tree basis | Breaks product locality under perturbations | **Prohibitive** (Wei's Dec 26 bottleneck) | Exact diagonalizer of perturbed Fibonacci LW |

---

## 4. Ladder of Benchmark Models (Known vs. Open)

| Model / Phase | Input UFC $\mathcal{C}$ | Stoquastic in Standard Basis? | Cured by Diagonal $\tilde{U}$ (Shackleton)? | Status & Next Idea |
| :--- | :--- | :---: | :---: | :--- |
| Toric Code | $\mathrm{Vec}_{\mathbb{Z}_2}$ | Yes | Trivially yes | Solved baseline |
| Double Semion & all TQDs | $\mathrm{Vec}_G^\omega$ | No (FDLU-intrinsic) | **Yes** (frozen flux sectors) | **Proven** (Shackleton 2026); open: flux-fluctuating terms |
| Untwisted $\mathcal{D}(S_3)$ | Group $S_3$ (Kitaev QD) | **Yes** | Yes | Non-Abelian stoquastic anchor! |
| $\mathrm{Rep}(S_3)$ & group-theoretical LW | $\mathcal{C} \sim_{\text{Morita}} \mathrm{Vec}_G^\omega$ | No (negative $6j$) | Likely No in edge basis | **Open (promising)**: computable Morita / non-Abelian Fourier duality to $\mathcal{D}^\omega(G)$ |
| Ising Levin-Wen | $\mathrm{Ising} = \mathrm{TY}(\mathbb{Z}_2)$ | No | Likely No | **Open (promising)**: 2D bosonization sQCA $\to$ time-reversal-invariant $p\pm ip$ Majorana DQMC (Wei semigroup) |
| 3D Walker-Wang (e.g. 3-fermion) | Modular input $\mathcal{M}$ | No | Generally No | **Open (promising)**: unconstrained 3D non-FDLU Clifford QCA |
| Doubled Fibonacci | $\mathrm{Fib}$ ($d_\tau = \varphi$) | No | **No** *(if ChatGPT App. A 3-cycle verifies)* | **Open (hardest)**: verify 3-cycle in ED; quantify SQC / complexity barrier |

---

## 5. Summary of Epistemic Status (What We Can Trust Today)

- **Solid / Proven**:
  - Smith–Golan–Ringel (2020) FDLU/stoquasticity obstruction from modular $(S, T)$ matrices.
  - Shackleton (2026) SSE sign-freedom of all finite-group TQDs $\mathcal{D}^\omega(G)$ (+ diagonal perturbations) in flux-free sectors.
  - No-go for bounded-range QCA diagonalizing torus Levin-Wen into the microscopic product basis (`AUDIT_ChatGPT_note.md`, Sec. 2), reinforced by Freedman–Hastings (2020).
  - Fixed-point trace resummation (Vidal 2022 / ChatGPT Sec. 3–5) is exact at the commuting fixed point but fails for non-commuting perturbations.
- **Unverified External (Must Code-Check Before Citing)**:
  - ChatGPT Appendix A's 3-step negative loop $(B_0)_{ba}(B_0)_{cb}(B_0)_{ac} = -\varphi^{-4}/(D^2)^3 < 0$ in $2\times 2$ Fibonacci LW, and its $2\times 2$ ED / SSE tables.
- **Active Working Hypotheses**:
  - Morita duality for $\mathrm{Rep}(S_3)$ / group-theoretical LW; 2D bosonization $\to$ Majorana semigroup QMC for Ising LW; 3D non-FDLU Clifford QCA for Walker-Wang; complexity barrier for perturbed Fibonacci.
