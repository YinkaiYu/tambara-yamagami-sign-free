# Reading Note: Shackleton (2026) — *Twisted Quantum Doubles Are Sign Problem-Free*

- **Citation**: L. Shackleton, *Phys. Rev. Lett.* **136**, 186503 (2026); [arXiv:2509.03708v2](https://arxiv.org/abs/2509.03708).
- **Status**: Primary peer-reviewed source, directly audited from local PDF (`literature/cache/Shackleton_2509.03708.pdf`).
- **Relevance**: The **foundational breakthrough** that directly inspired Xu–Wei (2026-10-16) and anchors our search for computable transformations beyond FDLU.

---

## 1. Core Breakthrough (Why It Bypasses Smith–Golan–Ringel 2020)

Prior "intrinsic sign problem" theorems (Hastings 2016; Smith–Golan–Ringel 2020; Seo et al. 2025) used **stoquasticity** (equivalently, wavefunction non-negativity in a local basis up to FDLUs) as the definition of sign-problem-free (SPF).

Shackleton leverages **Hen's refined SSE criterion** (Hen 2019–2021):
- For a bosonic Hamiltonian $H = \sum_b H_b$ where each local term $H_b$ acts as a **weighted permutation (monomial operator)** on the computational basis $\{|z\rangle\}$, the SSE expansion
  $$Z = \sum_{n=0}^{\infty} \sum_j \sum_{\{b_1,\dots,b_n\}} \frac{(-\beta)^n}{n!} \langle z_j | H_{b_1}\cdots H_{b_n} | z_j \rangle$$
  is **sign-problem-free** iff every closed loop weight is non-negative.
- **Theorem (Hen 2021)**: This holds iff $H$ is related to a **term-wise stoquastic** Hamiltonian $H_{\text{stoq}}$ via a **diagonal many-body phase unitary**
  $$U = \sum_j e^{i\theta_j} |z_j\rangle\langle z_j|, \qquad H = U H_{\text{stoq}} U^\dagger.$$
- **Crucial Consequence**: $U$ **does NOT need to be local**, and **you NEVER need to compute or implement $U$ during SSE**! Its mere existence guarantees exact phase cancellation around every closed SSE worldline loop in the original local basis!

---

## 2. Two-Step Construction

### Step A: All Group-Cohomology Bosonic SPTs Are SPF in Their Original Basis
- For finite group $G$ and cocycle $\nu_{d+1} \in H^{d+1}(G, U(1))$, the canonical SPT entangler
  $$U = \sum_{\{g_i\}} \left[\prod_{\Delta^d} \nu_{d+1}(0, g_{i_1}, \dots, g_{i_{d+1}})^{\epsilon(\Delta^d)}\right] |\{g_i\}\rangle\langle\{g_i\}|$$
  is BOTH a **diagonal phase unitary** AND a **local FDLU**!
- Conjugating the stoquastic paramagnet $H_{\text{trivial}} = -\sum_{j,h} \overrightarrow{X}_j^{(h)}$ gives the non-stoquastic local SPT Hamiltonian $H_{\text{SPT}} = U H_{\text{trivial}} U^\dagger$, which is **automatically SSE-SPF**!
- Example (Levin–Gu $\mathbb{Z}_2$ SPT): $U = (-1)^{N_{\text{dw}}}$ maps $H_{\text{trivial}} = -\sum_j \sigma_j^x$ to $H_{\text{Levin-Gu}} = -\sum_j \sigma_j^x \prod_{\triangle_{jkl}} i^{\frac{1}{2}(-1 - \sigma_k^z\sigma_l^z)}$.

### Step B: Gauging $G$ Produces Non-Local Diagonal $\tilde{U}$ $\implies$ All TQDs Are SPF
- Because $U$ is globally $G$-symmetric, it can be explicitly **gauged** ($U \to \tilde{U}$, Appendix A) by replacing bond terms $Z_j^{\bar{\Gamma}} Z_k^\Gamma \to Z_j^{\bar{\Gamma}} (\prod_{\mathcal{P}_{jk}} Z^\Gamma) Z_k^\Gamma$ along a consistent path system $\mathcal{P}_{jk}\mathcal{P}_{kl} = \mathcal{P}_{jl}$.
- **Key Properties of $\tilde{U}$**:
  1. $\tilde{U}$ remains **strictly diagonal** and **unitary** in the computational basis $\{|g_i, g_{jk}\rangle\}$.
  2. $\tilde{U}$ is **highly non-local** on the full Hilbert space (as required to relate distinct topological orders: untwisted $\mathcal{D}(G)$ vs. twisted $\mathcal{D}^\omega(G)$!).
  3. **Crucial Subspace Locality**: Restricted to the **locally flux-free subspace** (where gauge flux excitations are penalized/frozen via projectors $P_j$), paths $\mathcal{P}_{jk}$ can be deformed freely (and defect loops cured by a basis-permutation relabeling, Appendix B), so $\tilde{U} H_{\text{TC}} \tilde{U}^\dagger = H_{\text{DS}}$ recovers the **local** Double Semion Hamiltonian!
- **Alternative Direct Proof for General Finite Group $G$ (Sec. V & Appendix C)**:
  - Using the Hu–Wan–Wu (2013) TQD model on a triangulation with $A_v = \frac{1}{|G|}\sum_g A_v^g$ (dressed by local flux-free projectors) and diagonal $B_p$:
  - Because $A_v^g$ is **monomial** (permutes edge group elements via $g_{jk} \to g_j g_{jk} g_k^{-1}$ with a 3-cocycle phase $\omega$) and $A_v^g A_v^h = A_v^{gh}$, any closed SSE operator string reduces to $\langle a | \prod_j A_j^{g_j} | a \rangle$.
  - On a closed manifold, the ONLY non-trivial closed cycles are parallel-transported global gauge transformations ($g_k = g_{kj}^{-1} g_j g_{kj}$) in locally flux-free sectors—whose product of 3-cocycle tetrahedra cancels to **phase $+1$ identically**!

---

## 3. Perturbations & Crucial Limitations (Our Research Launchpad!)

1. **Robustness**: Any **diagonal perturbation** in the computational basis (e.g., ferromagnetic Ising $-J \sum_{\langle jk\rangle} \sigma_j^z \tau_{jk}^z \sigma_k^z$ in Double Semion) preserves the SSE sign structure completely! Shackleton simulates this on $16\times 16$ at $\beta=20$ and observes the Double Semion $\to$ Trivial semion-pair condensation transition at $J_c \approx 0.44$ (benchmarked against DMRG).
2. **Limitation 1 — Frozen Gauge Fluxes**: Shackleton explicitly emphasizes (Sec. VI) that their proof relies heavily on **no Hamiltonian term inducing transitions between different gauge-flux sectors**. Ergodicity across flux sectors requires separate sector runs or global updates.
3. **Limitation 2 — Monomial / Group-Like Structure Only**:
   - The diagonal-unitary / Hen mechanism requires each off-diagonal $H_b$ to be a **weighted permutation** (or at least for all closed walks to have phase $+1$).
   - As Shackleton notes in Sec. VI: *"string-net models give a platform to study the sign problem in TQFTs beyond group-like fusion categories."*
   - In non-Abelian Levin-Wen models (e.g., Fibonacci), $B_p^\tau$ **branches** a basis state into superpositions with negative $F$-matrix entries, producing **negative closed 3-step walks** (ChatGPT Appendix A; to be independently verified by code) that NO diagonal unitary can cancel!

---

## 4. Connection to Zhong-Chao Wei's "Computable QCA" Perspective

- Note the exact mathematical nature of Shackleton's $\tilde{U}$:
  - It is **NOT** a tensor-product QCA on the full Hilbert space (it is highly non-local!).
  - Restricted to the flux-free gauge-invariant operator algebra, $\tilde{U}$ acts as a locality-preserving diagonal unitary: it preserves the locality of $A_v$, $B_p$, and diagonal gauge-invariant observables, and because it is diagonal, its computational cost in SSE is zero (phases cancel identically without evaluating $\tilde{U}$).
- This clarifies why TQD works at zero runtime cost and sharpens the open question raised by Wei (2026-12-26): what other classes of efficiently computable, beyond-FDLU transformations can preserve locality and sign-freedom outside group-like TQDs?
