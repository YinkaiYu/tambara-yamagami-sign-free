# Reading Note: Smith, Golan & Ringel (2020) — *Intrinsic Sign Problems in TQFTs*

- **Citation**: A. Smith, O. Golan, and Z. Ringel, *Phys. Rev. Research* **2**, 033515 (2020); [arXiv:2005.05343v3](https://arxiv.org/abs/2005.05343). (Companion chiral/fermionic paper: PRR **2**, 043032, arXiv:2005.05566.)
- **Status**: Proven for Abelian non-chiral TQFTs; conjectured/evidenced for non-Abelian & chiral extensions via universal wavefunction overlap.
- **Relevance**: Establishes the **FDLU + local stoquasticity** baseline for "intrinsic sign problems" that Shackleton (2026) and our QCA/duality program seek to transcend.

---

## 1. Exact Assumptions (Crucial to Read Carefully!)

Smith–Golan–Ringel define an **intrinsic sign problem** under **two specific assumptions** (Sec. IV.A):
1. **Local Stoquasticity**: $H = \sum_i h_i$, where each $h_i$ has bounded spatial radius $R_H$ and is itself stoquastic (off-diagonal matrix elements $\le 0$ in the computational basis $\{|i\rangle\}$).
2. **Allowed Basis Transformations = FDLUs only**: A sign problem is deemed "removable" only if there exists a **finite-depth, finite-range local unitary circuit (FDLU)** mapping $H$ to a locally stoquastic Hamiltonian.

> **Scope takeaway**: Any transformation that goes *beyond* FDLU (such as Shackleton's non-local diagonal unitary) OR relaxes local stoquasticity to a weaker QMC sign-free condition (such as Hen's SSE closed-loop positivity) escapes the premises of this no-go theorem.

---

## 2. Main Theorems

1. **Ergodic Ground-State Basis**: By Perron–Frobenius, a locally stoquastic Hamiltonian on a torus has an orthogonal, element-wise non-negative ground-state basis $\{|\alpha\rangle_{\text{erg}}\}$ with disjoint computational-basis support.
2. **Microscopic Dehn Twist**: Implementing the modular $T$-matrix as $\hat{T} = \hat{U} \hat{T}_g$ (geometric lattice shear permutation $\hat{T}_g$ + local stoquastic adiabatic/imaginary-time lattice-fixing path $\hat{U}$) proves $\langle \alpha | \hat{T} | \beta \rangle \ge 0$.
3. **Permutation Matrix Theorem**: Since $\hat{T}$ (and similarly $\hat{S}$) is unitary and element-wise non-negative in the ergodic basis, **$S$ and $T$ must be simultaneously non-negative permutation matrices** in some basis of the ground-state manifold!
4. **Root-of-Unity Criterion**: Consequently, the eigenvalues of $T$ — the topological spins $\{\theta_a\}$ (or $e^{-2\pi i c_-/24}\theta_a$ for chiral theories) — **must partition into complete sets of roots of unity** $\{e^{2\pi i j/m}\}_{j=0}^{m-1}$.

---

## 3. Classification Consequences

- **Toric Code ($\mathbb{Z}_2^0$)**: $\theta = \{1, 1, 1, -1\} = \{1\} \cup \{1\} \cup \{1, -1\}$ $\to$ passes (and is stoquastic).
- **Double Semion ($\mathbb{Z}_2^1$)**: $\theta = \{1, i, -i, 1\}$ $\to$ fails! Proves no FDLU makes Double Semion locally stoquastic (yet Shackleton 2026 proves it is SSE sign-problem-free via a non-local diagonal unitary).
- **All twisted $\mathbb{Z}_N^p$ ($p \neq 0$) string-nets**: Proven in Appendix D to fail the root-of-unity criterion (yet ALL are SSE-SPF via Shackleton 2026!).
- **Non-Abelian theories**: Smith–Golan–Ringel check rank $\le 4$ UMTCs, Kitaev's 16-fold way, and $\mathrm{SU}(2)_k$ (up to $k=1000$) and conjecture that non-Abelian topological orders generically fail their criterion. Note, however, that untwisted non-Abelian Kitaev quantum doubles $\mathcal{D}(G)$ (e.g., $\mathcal{D}(S_3)$, rank 8, topological spins $\{1,1,1,1,1,-1,\omega,\omega^2\}$) *do* satisfy the root-of-unity criterion and are locally stoquastic in the standard group-element basis (and Shackleton 2026 further shows all twisted $\mathcal{D}^\omega(G)$ are SSE sign-problem-free).
