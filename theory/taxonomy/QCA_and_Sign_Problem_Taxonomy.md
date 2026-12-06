# Taxonomy of QCAs, Generalized Dualities & Sign-Problem Removal

> **Status**: Living theoretical synthesis (`v0.1`, 2026-12-26)
> **Linked Claims**: `C-001` through `C-011` in [`docs/CLAIMS_LEDGER.md`](../../docs/CLAIMS_LEDGER.md)
> **Purpose**: Reconcile the apparent tension between Xu–Wei's QCA idea, ChatGPT's Sec. 2 no-go proof, Freedman–Hastings' 2D QCA classification, Shackleton's TQD breakthrough, and Zhong-Chao Wei's Dec 26 complexity diagnosis—revealing the exact map of **Efficiently Computable Beyond-FDLU Transformations**.

---

## 1. Resolving the Core Paradox: "Can a QCA Diagonalize Levin-Wen?"

At first glance, three statements look contradictory:
1. **Xu–Wei (2026-10-16) & Wei (2026-12-26)**: *"Signs suggest Levin-Wen can be diagonalized by a QCA, though the unitary's computational cost is generically too high."*
2. **ChatGPT Sec. 2 (`C-003`, `[PROVEN]`)**: *"No bounded-range unitary on the full tensor-product space $\mathcal{H}_{\text{full}}$ can diagonalize a topologically degenerate torus Levin-Wen model into the microscopic product basis."*
3. **Freedman–Hastings (`C-005`, `[PROVEN]`)**: *"Every 2D QCA on an unconstrained finite-dimensional tensor-product lattice Hilbert space is stably equivalent to an $\text{FDLU} \times \text{shift}$."*

**Resolution**: All three statements are simultaneously consistent once we separate **four distinct mathematical objects** that are often loosely called "QCA":

| Class | Hilbert Space & Domain | Strictly Locality-Preserving? | Can Escape FDLU / SGR No-Go? | Classical Cost of $U h U^\dagger$ | Prototypical Example |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **L1: FDLU** | Full tensor product $\mathcal{H}_{\text{full}}$ | Yes (finite circuit depth) | **No** (defines SGR intrinsic sign problem!) | $O(1)$ per local term | SPT entangler $U_{\text{Levin-Gu}} = (-1)^{N_{\text{dw}}}$ |
| **L2: Unconstrained 2D QCA** | Full 2D $\mathcal{H}_{\text{full}}$ | Yes ($R = O(1)$) | **No** (Freedman–Hastings: stably $\text{FDLU} \times \text{shift}$) | $O(1)$ per local term | Lattice shifts $\times$ FDLU |
| **L3: Unconstrained 3D QCA** | Full 3D $\mathcal{H}_{\text{full}}$ | Yes ($R = O(1)$) | **YES!** (Geniunely non-FDLU QCAs exist in $d=3$) | **$O(1)$ for Clifford QCAs!** | Haah 3-fermion QCA, Shirley Walker-Wang Clifford QCA (**Track T5**) |
| **L4: Subspace / Algebra QCA (sQCA)** | Non-local on $\mathcal{H}_{\text{full}}$, restricts to local automorphism of constrained $\mathcal{A}_{\text{phys}}$ | **Yes on $\mathcal{A}_{\text{phys}}$** (No on $\mathcal{H}_{\text{full}}$) | **YES!** (Changes topological order / statistics across sectors) | **Zero** for diagonal $\tilde{U}$; **$O(1)$** for 2D bosonization | Shackleton gauged-SPT $\tilde{U}$ ($\mathcal{D}(G)\leftrightarrow\mathcal{D}^\omega(G)$); Chen–Kapustin 2D bosonization (**Track T4**) |
| **L5: Categorical / MPO / SQC Duality** | Constrained string-net / symmetric sector; linear-depth SQC or finite-$\chi$ MPO intertwiner | Preserves locality of *symmetric / ribbon* local operators | **YES!** (Morita equivalence / Kramers–Wannier / gauging) | $\mathrm{poly}(1)$ for group-theoretical Morita; **potentially intractable** for general non-Abelian diagonalizers | $\mathrm{Rep}(S_3) \leftrightarrow \mathcal{D}(S_3)$ (**Track T3**); sequential circuit disentangler for Levin-Wen (**Track T6**) |
| **L6: Generic Eigenbasis Diagonalizer** | Maps $H_{\text{LW}}$ to diagonal syndrome + fusion tree basis | $A_v, B_p$ become local diagonal; generic microscopic operators spread / couple non-locally across fusion trees | Technically diagonalizes $H_{\text{LW}}$, **fails for perturbed QMC** | **Exponential / prohibitive** for generic non-Abelian perturbations | Exact diagonalizer of perturbed Fibonacci LW (**Wei's Dec 26 bottleneck!**) |

---

## 2. Two Separate Requirements for Sign-Problem-Free QMC via $U$

To use a unitary/duality $U$ to cure the sign problem of a *perturbed* local Hamiltonian $H = H_0 + \lambda V$ in SSE/QMC, $U$ must satisfy **THREE criteria simultaneously** (not just diagonalizing $H_0$!):

1. **Locality Preservation (at least on $\mathcal{A}_{\text{phys}}$)**:
   - $H' = U H U^\dagger$ (or the dual representation) remains a sum of local terms, AND physical local observables $O \mapsto U O U^\dagger$ remain local (or efficiently measurable in QMC).
2. **Sign-Freedom Criterion in the Target Representation**:
   - **Bosonic Route A (Stoquastic)**: $H'$ is locally stoquastic.
   - **Bosonic Route B (Hen / Shackleton SSE-SPF)**: $H'$ is related to a stoquastic Hamiltonian by a diagonal phase unitary (equivalently, all closed SSE loops have non-negative weight).
   - **Fermionic Route C (Wei Semigroup / Majorana DQMC)**: After an exact bosonization sQCA, $H'$ satisfies an anti-unitary / Kramers-pair / semigroup positivity condition in determinantal QMC.
3. **Efficient Classical Computability (EC)**:
   - Either $U$ **does not need to be evaluated at all** (because $U$ is diagonal in the computational basis $\implies$ SSE loop weights are $U$-invariant, as in Shackleton!), OR
   - Conjugating local Hamiltonian terms and observables $h_b \mapsto U h_b U^\dagger$ takes **$O(1)$ or $\mathrm{poly}(N)$ classical time** (as in Clifford QCAs, monomial permutations, local Morita MPO intertwiners, or 2D bosonization maps).

---

## 3. Why Fibonacci Breaks Shackleton's Route & Where the Frontier Lies

| Topological Phase / Model | UFC $\mathcal{C}$ | Stoquastic in Standard Basis? | Cured by Diagonal Phase $\tilde{U}$ (Shackleton)? | Candidate EC-QCA / EC-sQCA Beyond Shackleton |
| :--- | :--- | :---: | :---: | :--- |
| Toric Code | $\mathrm{Vec}_{\mathbb{Z}_2}$ | **Yes** | Trivially yes | None needed |
| Double Semion & all TQDs | $\mathrm{Vec}_G^\omega$ | No (FDLU-intrinsic) | **Yes** (flux-free sectors) | Shackleton diagonal EC-sQCA (**Solved baseline**) |
| Untwisted $\mathcal{D}(S_3)$ | Group $S_3$ (Kitaev QD) | **Yes!** | Yes | Stoquastic baseline for non-Abelian $S_3$ |
| $\mathrm{Rep}(S_3)$ Levin-Wen | $\mathrm{Rep}(S_3)$ | No (negative $6j$) | Unknown / likely No in edge basis | **Track T3**: Computable Morita / Fourier duality $\mathrm{Rep}(S_3) \leftrightarrow \mathcal{D}(S_3)$ |
| Group-theoretical LW | $\mathcal{C} \sim_{\text{Morita}} \mathrm{Vec}_G^\omega$ | No | Likely No in edge basis | **Track T3**: Morita duality + Shackleton diagonal EC-sQCA |
| Ising Levin-Wen | $\mathrm{Ising} = \mathrm{TY}(\mathbb{Z}_2)$ | No | Likely No | **Track T4**: Chen–Kapustin 2D bosonization EC-sQCA $\to$ Wei Majorana semigroup DQMC |
| 3D Walker-Wang (e.g., 3-fermion) | Modular input $\mathcal{M}$ | No (surface anomaly) | Generally No | **Track T5**: Unconstrained 3D non-FDLU Clifford EC-QCA (Haah / Shirley) |
| Doubled Fibonacci | $\mathrm{Fib}$ ($d_\tau = \varphi$) | No | **No** (if `C-006` 3-step loop verifies!) | **Track T6**: Probe complexity barrier (SQC cost / #P / BQP wall vs. non-diagonal cluster resummation) |

---

## 4. Strategic Synthesis

This taxonomy immediately sharpens Zhong-Chao Wei's Dec 26 thesis (*"寻找一种新的可有效计算的QCA是关键思路"*):
- **Do NOT** look for an unconstrained 2D tensor-product QCA to diagonalize Levin-Wen (`C-003` + `C-005` rule it out).
- **Do** systematically explore the **three genuinely fertile, beyond-FDLU, classically computable regimes**:
  1. **2D Categorical / Morita EC-Dualities** (`Track T3` — immediately unlocking non-Abelian group-theoretical Levin-Wen models!).
  2. **2D Exact Bosonization EC-sQCA + Majorana Semigroup QMC** (`Track T4` — potentially unlocking non-group-theoretical Ising Levin-Wen by uniting QCA with Wei's own semigroup theory!).
  3. **3D Unconstrained Non-FDLU Clifford EC-QCAs** (`Track T5` — the cleanest literal realization of Wei's Oct 16 theorem *"Given a QCA, map an SPF local Hamiltonian to another"* strictly beyond FDLU!).
- Simultaneously, **quantify the computational cost wall in Doubled Fibonacci** (`Track T6`) so we either find a loophole or establish a rigorous complexity-theoretic no-go explaining Wei's empirical finding.
