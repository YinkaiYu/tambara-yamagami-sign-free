# Technical Background: Levin-Wen Models, QCAs & the Sign Problem

> Objective baseline summarizing the physical setup, key definitions, and established results from the collaborator notes and primary literature.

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

## 3. Reconciling the Established Facts

Putting the primary sources side-by-side clarifies where things currently stand:

1. **FDLU obstruction (Smith, Golan & Ringel 2020)**: If a 2D bosonic topological phase's modular $(S, T)$ matrices cannot be made simultaneously non-negative (e.g., Double Semion with $\theta = \{1, i, -i, 1\}$, or Doubled Fibonacci), no FDLU can make a local Hamiltonian in that phase locally stoquastic.
2. **No-go on full tensor-product diagonalization (ChatGPT Sec. 2, verified)**: On a torus with topological degeneracy $\text{GSD} > 1$ and local indistinguishability $POP = c(O)P$, no bounded-range unitary on $\mathcal{H}_{\text{full}}$ can diagonalize $H_{\text{LW}}$ into the microscopic product basis. Combined with Freedman–Hastings (2020), any 2D transformation that genuinely goes beyond FDLU cannot be an unconstrained 2D tensor-product QCA.
3. **How Shackleton (2026) bypasses FDLUs for all TQDs**: Gauging a discrete bosonic SPT FDLU yields a **diagonal, globally non-local** unitary $\tilde{U}$ that maps untwisted stoquastic $\mathcal{D}(G)$ to twisted $\mathcal{D}^\omega(G)$ **within locally flux-free sectors**. Because $\tilde{U}$ is diagonal:
   - SSE closed-loop phases cancel automatically in the original local basis (zero runtime cost to apply $\tilde{U}$), and
   - arbitrary diagonal perturbations remain sign-problem-free (allowing QMC of topological phase transitions, e.g., Double Semion $\to$ trivial).
   - *Key caveats noted by Shackleton*: relies on frozen gauge fluxes (no flux-changing terms) and group-like / monomial structure.
4. **Collaborator status (Wei, 2026-12-26)**: General Levin-Wen diagonalizing unitaries appear to have **prohibitive computational cost**, blocking direct sign-problem removal. The central open problem is therefore finding **efficiently computable** locality-preserving transformations beyond FDLU.
5. **Unverified external claim to check**: ChatGPT Appendix A claims an explicit 3-step negative loop $(B_0)_{ba}(B_0)_{cb}(B_0)_{ac} = -\varphi^{-4}/(D^2)^3 < 0$ in $2\times 2$ Fibonacci LW. If independently confirmed by code, Hen (2021) implies **no diagonal phase unitary** (even non-local) can cure Fibonacci LW in the standard edge basis.
