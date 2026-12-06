# Critical Audit of Legacy ChatGPT Draft (`Levin_Wen_QCA_SSE_note_zh.pdf`)

- **Audited File**: [`Levin_Wen_QCA_SSE_note_zh.pdf`](Levin_Wen_QCA_SSE_note_zh.pdf) (10 pages, dated 2026-10-16)
- **Auditor**: Gemini 4 (Antigravity)
- **Audit Date**: 2026-12-26
- **Overall Verdict**: **Mixed — contains 2 genuinely valuable mathematical/diagnostic observations buried inside a major bait-and-switch ("moving the goalposts") that misses the real scientific problem and ships without its referenced code.**

---

## 1. Executive Summary Scorecard

| Section | Topic | Mathematical Soundness | Relevance to Real Goal | Epistemic Status |
| :--- | :--- | :--- | :--- | :--- |
| **Sec. 1** | Motivation & scope separation | Clear | Moderate | Contextual |
| **Sec. 2** | No-go theorem: bounded-range QCA cannot diagonalize torus LW into microscopic tensor-product basis | **Sound** (short, clean proof via $POP = c(O)P$) | **High** (closes a real gap in the Oct 16 note!) | `[PROVEN]` (under its stated tensor-product hypotheses) |
| **Sec. 3–5** | Trace-resummed SSE of $H_0 = -\sum_p B_p$ ($A_v=1$) using closed-form fusion rank $R_{N_p}(k)$ | Algebraically sound, **physically trivial** | **Very Low (Bait-and-Switch)** — re-samples Vidal (2022)'s 1-line analytical partition function! | `[PROVEN]` (fixed-point algebra only) |
| **Sec. 6** | $2\times 2$ ED ($N_e=12$, 175 states) & heat-bath SSE benchmarks ($N_p=4, 64$) | Plausible, **unreproducible here** (all 4 referenced code/data files are missing!) | Low (benchmarks an already closed-form $Z$) | `[UNVERIFIED-EXTERNAL]` |
| **Sec. 7** | Discussion of non-commuting perturbations & Shackleton | Honest about its own failure, but superficial on QCA/duality routes | Moderate (correctly notes string tension breaks Sec. 3–5) | Contextual |
| **Appendix A** | Explicit 3-step negative SSE loop $a \to b \to c \to a$ in $2\times 2$ Fibonacci LW | **Potentially Very Important!** If arithmetic checks out, rules out *all* diagonal phase unitaries (Shackleton mechanism) in standard edge basis | **High** (sharp no-go against naive Shackleton generalization!) | `[UNVERIFIED-EXTERNAL]` $\to$ Priority verification in Track T2 |
| **Appendix B** | Projector-insertion estimators & jackknife | Standard | Low | `[UNVERIFIED-EXTERNAL]` |

---

## 2. What Is Actually Worth Keeping (Salvageable Nuggets)

### Nugget 1: Sec. 2 Local-Indistinguishability Obstruction (`[PROVEN]`)
- **Claim**: For a torus Levin-Wen model with topological ground-state degeneracy $\text{GSD} > 1$ satisfying local indistinguishability $P O P = c(O) P$ on contractible disks of radius $R_{\text{TO}} \sim O(L)$, **no unitary $U$ of bounded interaction range $R < R_{\text{TO}}/2$** can make $H' = U H U^\dagger$ diagonal in the **original microscopic tensor-product basis**.
- **Proof check**: If $P' = U P U^\dagger$ is diagonal in the product basis and has $\text{rank}(P') > 1$, it contains at least two distinct product basis states $|z\rangle \neq |w\rangle$ differing on some edge $i$. Let $D_i = |z_i\rangle\langle z_i|$. Then $U^\dagger D_i U$ is supported on a contractible region of radius $\le R$, so $P (U^\dagger D_i U) P = c_i P \implies P' D_i P' = c_i P'$. Taking expectations in $|z\rangle$ and $|w\rangle$ forces $c_i = 1$ and $c_i = 0$ simultaneously—contradiction.
- **Why it matters**: It directly pinpoints the logical leap in the Oct 16 collaborator draft (*"It also diagonalize all $A_v$ and $B_p$ ... easy to verify that this unitary transformation indeed maps local operators to local operators"*). Diagonalizing $A_v, B_p$ does **not** imply mapping *all* local operators to local operators on the full tensor-product space!
- **Crucial Boundary (Sec. 2.3)**: This proof does **not** rule out:
  - Mapping to a **non-tensor-product / constrained** eigenbasis (syndrome + fusion + global topology labels);
  - **Subspace-restricted** locality-preserving unitaries (like Shackleton's gauged SPT unitary $\tilde{U}$ on the flux-free algebra);
  - Mapping $H_{\text{LW}}$ to a **non-diagonal yet stoquastic** local Hamiltonian (rather than a completely diagonal classical Hamiltonian!);
  - **Linear-depth sequential quantum circuits (SQCs)** or **3D non-FDLU QCAs**.

### Nugget 2: Appendix A — Explicit Negative 3-Step Closed SSE Loop in Fibonacci LW (`[UNVERIFIED-EXTERNAL]`)
- **Claim**: On a $2\times 2$ honeycomb torus ($N_v=8$, $N_e=12$, $N_p=4$, $\dim\mathcal{H}_{A_v=1} = 175$), for plaquette $p=0$ and three valid edge configurations $|a\rangle, |b\rangle, |c\rangle$ (Eq. A3),
  $$(B_0)_{ba} (B_0)_{cb} (B_0)_{ac} = -\frac{\varphi^{-4}}{(D^2)^3} \approx -0.003080573050 < 0.$$
- **Why this is actually a sharp scientific result (under-sold by ChatGPT!)**:
  - By **Hen's geometric-phase theorem** (PRR 3, 023080, 2021 — the exact foundation of Shackleton 2026!), a Hamiltonian in computational basis $\{|z\rangle\}$ can be made term-wise stoquastic by a (possibly **arbitrary non-local**) diagonal unitary $U = \sum_z e^{i\theta_z}|z\rangle\langle z|$ **if and only if** every closed walk of off-diagonal matrix elements has non-negative product.
  - Because any diagonal phase cancels identically around the 3-cycle $a \to b \to c \to a$, **if Eq. (A4)–(A5) verify numerically**, this immediately proves that **Shackleton's diagonal-unitary mechanism CANNOT cure Fibonacci Levin-Wen in the standard string-net edge basis — not even at the unperturbed commuting-projector fixed point!**
  - **Action Item**: Independently code and verify Eq. (A1)–(A5) in Track T2 (`tests/test_fibonacci_microscopic.py`).

---

## 3. Why This Draft Qualifies as "AI Slop" (Critical Deficiencies)

1. **Classic Bait-and-Switch in Sec. 3–6**:
   - The real scientific objective (both in Xu–Wei Oct 16 and Shackleton 2026) is to achieve **sign-problem-free QMC for *non-integrable, perturbed* topological models** (where no closed-form solution exists, e.g., topological phase transitions driven by string tension or Ising couplings).
   - After showing the naive tensor-product QCA fails in Sec. 2, ChatGPT pivots to rewriting the **already analytically solved** commuting-projector partition function $Z = \text{Tr}\, e^{\beta \sum_p B_p}$ (Vidal, PRB 105, L041110, 2022) via $e^{\beta B_p} = I + (e^\beta - 1) B_p$ and sampling subsets $S$ using the **exact closed-form formula** $R_{N_p}(k) = (1+\varphi^2)^{N_p-k} + (1+\varphi^{-2})^{N_p-k}$ (for $k<N_p$).
   - That is mathematically equivalent to doing Monte Carlo integration of a known 1-line polynomial $Z = (e^\beta+\varphi^2)^{N_p} + (e^\beta+\varphi^{-2})^{N_p} + 2(e^\beta-1)^{N_p}$! It works **only** when all terms commute AND have a known analytic trace formula, collapsing immediately for:
     - Any non-commuting perturbation (e.g., $-h\sum_e |1\rangle_e\langle 1|$),
     - Finite vertex defect energy ($-\sum_v A_v$ thermally excited),
     - General non-commuting local observables.
2. **Missing Reproducibility Package**:
   - Page 10 claims that `fibonacci_check.py`, `benchmark.py`, `benchmark_summary.json`, and `microscopic_matrices.npz` accompany the note, yet none exist in the workspace. Every table and number in Sec. 6 & Appendix A must therefore be treated as `[UNVERIFIED-EXTERNAL]` until re-computed from scratch.
3. **Missed the Actual Frontiers**:
   - Barely engages with **how Shackleton (2026) actually works** (gauged SPT diagonal unitary + flux-free locality preservation + diagonal perturbations).
   - Never connects to **Freedman–Hastings (2020)** on 2D vs. 3D QCAs.
   - Never investigates the natural bridge between TQD and Fibonacci: **group-theoretical non-Abelian Levin-Wen models** (like $\mathrm{Rep}(S_3)$ via Morita duality), **Ising Levin-Wen** (via 2D bosonization $\to$ Majorana QMC), or **3D non-FDLU Clifford QCAs**.

---

## 4. Disposition

- **Retain** Sec. 2 no-go argument (cleanly reformulated in `theory/taxonomy/QCA_and_Sign_Problem_Taxonomy.md` and `docs/CLAIMS_LEDGER.md`).
- **Verify** Appendix A's negative 3-step loop and $2\times 2$ ED spectrum from scratch in `src/lwqca/` + `tests/` (Track T2).
- **Discard** the fixed-point trace-resummed heat-bath sampling of Sec. 3–6 as a research dead end (except possibly as a minor pedagogical footnote on why commuting-projector fixed points differ from perturbed QMC).
