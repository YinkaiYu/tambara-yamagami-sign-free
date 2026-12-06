# Audit of Legacy ChatGPT Draft (`Levin_Wen_QCA_SSE_note_zh.pdf`)

- **Audited File**: [`Levin_Wen_QCA_SSE_note_zh.pdf`](Levin_Wen_QCA_SSE_note_zh.pdf) (10 pages, dated 2026-10-16; SHA-256 `FA4AC8402420A5153FA52E541F3E1D22BBA55B5EC77B9A6D385FA7667AB14537`)
- **Original Collaborator PDF SHA-256**: `Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf` — `A0224D9843538CBE15521D40D87C8FD0681A1A2096B9DD7C90D0938EB066FFC9`
- **Verdict**: Contains **2 genuinely useful points** (Sec. 2 no-go + Appendix A negative 3-cycle hypothesis), wrapped inside a **major bait-and-switch** (Sec. 3–6) that misses the actual research target and omits all referenced code.

---

## 1. What Is Worth Keeping

1. **Sec. 2 — Local-indistinguishability no-go (sound)**:
   - On a torus with topological ground-state degeneracy $\text{GSD} > 1$ satisfying $P O P = c(O) P$ on contractible disks, no bounded-range unitary $U$ on the full microscopic tensor-product space can diagonalize $H_{\text{LW}}$ into the microscopic product basis.
   - *Proof sketch*: If $P' = U P U^\dagger$ is diagonal in the product basis with $\text{rank}(P') > 1$, two orthogonal ground product states $|z\rangle, |w\rangle$ differ on some edge $i$; letting $D_i = |z_i\rangle\langle z_i|$, $U^\dagger D_i U$ is still supported on a small contractible disk, so $P' D_i P' = c_i P'$ forces $c_i = 1$ and $c_i = 0$ simultaneously.
   - *What it does NOT rule out*: Non-tensor-product/constrained bases, subspace-restricted QCAs (like Shackleton's $\tilde{U}$ on flux-free sectors), mapping to a *non-diagonal* stoquastic Hamiltonian, sequential circuits, or 3D QCAs.

2. **Appendix A — Explicit 3-step negative SSE loop in $2\times 2$ Fibonacci LW (UNVERIFIED — high priority to check by code)**:
   - Claims that on a $2\times 2$ honeycomb torus ($N_v=8, N_e=12, N_p=4$, 175 valid $A_v=1$ states), three states $|a\rangle, |b\rangle, |c\rangle$ give
     $$(B_0)_{ba}(B_0)_{cb}(B_0)_{ac} = -\frac{\varphi^{-4}}{(D^2)^3} \approx -0.003080573050 < 0.$$
   - *Why this matters more than ChatGPT realized*: Any diagonal phase unitary $|z\rangle \to e^{i\theta_z}|z\rangle$ cancels identically around a closed loop. By Hen (2021), if this arithmetic verifies numerically, **Shackleton's diagonal-unitary mechanism cannot cure Fibonacci LW in the standard edge basis—not even at the fixed point!**

---

## 2. Why It Qualifies as "AI Slop"

1. **Sec. 3–6 Bait-and-Switch**: Instead of tackling perturbed Levin-Wen models or beyond-FDLU transformations, it pivots to rewriting the already analytically solvable commuting-projector fixed point $H_0 = -\sum_p B_p$ (Vidal, PRB 2022) as $Z = \sum_S (e^\beta - 1)^{|S|} R(S)$ and running heat-bath MC using the closed-form formula $R_{N_p}(k) = (1+\varphi^2)^{N_p-k} + (1+\varphi^{-2})^{N_p-k}$ ($k<N_p$). That just Monte-Carlo-samples a known 1-line polynomial and breaks immediately under any non-commuting perturbation (like string tension $-h\sum_e |1\rangle_e\langle 1|$) or finite vertex energy.
2. **Missing Code & Unverified Tables**: Page 10 cites `fibonacci_check.py`, `benchmark.py`, `benchmark_summary.json`, and `microscopic_matrices.npz`, none of which exist here. All numerical tables in Sec. 6 and Appendix A remain unverified until reproduced independently.
3. **Shallow Engagement with QCA / Shackleton**: Does not dissect how Shackleton (2026) actually works (gauged SPT diagonal unitary + flux-free subspace locality) and does not address the Freedman–Hastings (2020) constraint on 2D tensor-product QCAs.
