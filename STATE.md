# STATE.md — Current Research Context

> **Last updated**: 2026-12-26 *(note: local workstation OS clock may differ; we record true calendar dates)*
> **Stage**: Early theoretical framing & idea exploration (no production code yet)

---

## 1. The Goal
Understand whether—and which—**efficiently computable QCAs or locality-preserving dualities beyond FDLUs** can remove the QMC/SSE sign problem for **perturbed (non-integrable) Levin-Wen string-net models** and related topological phases, enabling unbiased simulations of topological phase transitions.

---

## 2. Where Things Stand Right Now

- **Origin (2026-10-16, Xu & Wei)**: Inspired by Shackleton (PRL 2026) showing all Twisted Quantum Doubles (TQDs) are SSE sign-problem-free despite failing FDLU/stoquasticity, Shen-Hao Xu and Zhong-Chao Wei proposed using a QCA to diagonalize Levin-Wen models and map between sign-problem-free local Hamiltonians ([`archive/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](archive/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf)).
- **Collaborator Update (2026-12-26, Wei)**: Indications suggest Levin-Wen can be diagonalized by a QCA in an appropriate sense, **but the diagonalizing unitary is generically too expensive to compute**, so it cannot cure the sign problem in practice. TQD works because it relies on a **simply computable transformation** going one step beyond FDLU. **Core focus now**: *finding new classes of efficiently computable QCAs / dualities beyond FDLU* ([`archive/2026-12-26_Wei_update.md`](archive/2026-12-26_Wei_update.md)).
- **Legacy ChatGPT Draft Audited**: [`archive/Levin_Wen_QCA_SSE_note_zh.pdf`](archive/Levin_Wen_QCA_SSE_note_zh.pdf) was reviewed in [`archive/AUDIT_ChatGPT_note.md`](archive/AUDIT_ChatGPT_note.md):
  - *Keep / verify*: Sec. 2 cleanly proves no bounded-range QCA on the full tensor-product space can diagonalize a topologically degenerate torus Levin-Wen model into the product basis ($POP = c(O)P$). Appendix A exhibits an explicit 3-step negative SSE loop in $2\times 2$ Fibonacci LW (still **unverified by code**; if correct, it rules out *any* Shackleton-style diagonal phase unitary in the standard edge basis!).
  - *Discard*: Sec. 3–6 pivoted to re-sampling Vidal (2022)'s already-known analytical fixed-point partition function, breaks under any non-commuting perturbation, and is missing all 4 referenced code/data files.
- **Key Literature Clarification**:
  - **Shackleton (PRL 136, 186503, 2026; arXiv:2509.03708)** uses a **non-local diagonal unitary $\tilde{U}$** (gauged SPT FDLU) that acts locally **on the flux-free gauge-invariant algebra**. Because $\tilde{U}$ is diagonal, SSE closed-loop phases cancel automatically at zero runtime cost, and arbitrary diagonal perturbations stay sign-problem-free.
  - **Freedman–Hastings (CMP 2020)** shows every unconstrained 2D tensor-product QCA is stably $\text{FDLU} \times \text{shift}$. Hence any genuinely beyond-FDLU 2D transformation must act on a **constrained/symmetric subalgebra** (like Shackleton's $\tilde{U}$ or 2D bosonization), use **MPO/sequential dualities**, or move to **3D** (where genuinely non-FDLU Clifford QCAs exist).

---

## 3. Promising Directions on the Table

1. **Clarify & Formalize "Computable Beyond-FDLU QCA"**: Sharpen the exact boundary between 2D unconstrained QCA, subspace-restricted QCA (sQCA), and categorical/MPO dualities (and check with Wei what specific diagonalizer motivated his Dec 26 remark).
2. **Small-System Verification Lab** *(when ready to code)*: Build minimal ED + Hen loop-sign diagnostics for Double Semion, $\mathrm{Rep}(S_3)$, Ising, and Fibonacci; verify ChatGPT Appendix A's negative 3-cycle in $2\times 2$ Fibonacci.
3. **Group-Theoretical Non-Abelian Levin-Wen (e.g. $\mathrm{Rep}(S_3)$)**: Non-Abelian with negative $6j$-symbols in the string-net basis, yet Morita equivalent to strictly stoquastic $\mathcal{D}(S_3)$ (and twisted cases to Shackleton's $\mathcal{D}^\omega(G)$) — test explicit computable Morita / non-Abelian Fourier dualities + perturbations.
4. **Ising Levin-Wen via 2D Bosonization $\to$ Majorana Semigroup QMC**: $\mathcal{Z}(\mathrm{Ising}) = \mathrm{Ising}\boxtimes\overline{\mathrm{Ising}}$ is non-group-theoretical, yet arises from gauging $\mathbb{Z}_2^f$ of time-reversal-invariant $p\pm ip$ Majoranas. Test whether Chen–Kapustin 2D bosonization (an $O(1)$-computable sQCA) connects perturbed Ising LW directly to Wei's Majorana/semigroup sign-free DQMC.
5. **3D Non-FDLU Clifford QCAs (Haah / Shirley / Walker-Wang)**: In $d=3$, classically $O(1)$-computable non-FDLU Clifford QCAs exist on unconstrained tensor-product spaces and map stoquastic 3D models to perturbed Walker-Wang models hosting anomalous 2D boundary topological orders.
6. **Fibonacci Complexity Wall**: Quantify why diagonalizing/disentangling perturbed Doubled Fibonacci blows up classically (irrational $d_\tau = \varphi$, SQC operator spreading, BQP/\#P tension).

---

## 4. File Map

- [`archive/`](archive/) — Original Xu–Wei PDF, ChatGPT legacy PDF + [`AUDIT_ChatGPT_note.md`](archive/AUDIT_ChatGPT_note.md), [`2026-12-26_Wei_update.md`](archive/2026-12-26_Wei_update.md).
- [`literature/`](literature/) — [`bibliography.bib`](literature/bibliography.bib), [`Shackleton_2026_TQD_SPF.md`](literature/Shackleton_2026_TQD_SPF.md), [`SmithGolanRingel_2020_IntrinsicSign.md`](literature/SmithGolanRingel_2020_IntrinsicSign.md) *(PDFs cached locally in gitignored `literature/cache/`)*.
- [`notes/00_problem_and_landscape.md`](notes/00_problem_and_landscape.md) — Unified physics overview, QCA/sign-problem taxonomy, and current verified vs. open claims.
