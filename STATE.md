# STATE.md — Current Research Context

> **Last updated**: 2026-12-26 *(research calendar date)*
> **Stage**: Primary materials, audit, and literature notes ready; next research direction open for discussion

---

## 1. Research Objective
Explore whether—and how—**efficiently computable QCAs (or locality-preserving transformations beyond FDLUs)** can remove the QMC/SSE sign problem in **Levin-Wen string-net models** (including perturbed, non-integrable Hamiltonians away from the exactly solvable fixed point).

---

## 2. Current Research Context (Established & Archived)

- **Initial Idea (2026-10-16, Shen-Hao Xu & Zhong-Chao Wei)**:
  Inspired by Shackleton (PRL 2026) showing that all Twisted Quantum Doubles (TQDs) are SSE sign-problem-free despite having an FDLU "intrinsic sign problem", Xu and Wei proposed diagonalizing torus Levin-Wen models via a QCA, so that a QCA can map one sign-problem-free local Hamiltonian (plus perturbations) to another ([`archive/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](archive/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf)).
- **Collaborator Progress Update (2026-12-26, Zhong-Chao Wei)**:
  Wei reported that while indications suggest Levin-Wen models can be diagonalized by a QCA, **the computational cost of the diagonalizing unitary is generically too high** (not as low as originally hoped), so it cannot be used directly to cure the sign problem. By contrast, sign-problem-free simulation of TQDs relies on a **simply computable QCA/transformation** going one step beyond FDLU. **Key open problem identified by Wei**: *finding a new class of efficiently computable QCAs beyond FDLU* ([`archive/2026-12-26_Wei_update.md`](archive/2026-12-26_Wei_update.md)).
- **Legacy ChatGPT Draft Audit**:
  [`archive/Levin_Wen_QCA_SSE_note_zh.pdf`](archive/Levin_Wen_QCA_SSE_note_zh.pdf) was audited in [`archive/AUDIT_ChatGPT_note.md`](archive/AUDIT_ChatGPT_note.md):
  - *Valid argument*: Sec. 2 cleanly proves (via topological local indistinguishability $POP = c(O)P$) that no bounded-range QCA on the full microscopic tensor-product Hilbert space can diagonalize a topologically degenerate torus Levin-Wen model into the microscopic product basis.
  - *Unverified claim worth checking*: Appendix A constructs an explicit 3-step negative SSE loop $a\to b\to c\to a$ for $2\times 2$ Fibonacci LW. If the arithmetic holds up under independent code verification, it rules out *any* diagonal phase unitary (Shackleton's mechanism) in the standard edge basis.
  - *Why it does not solve the problem*: Sec. 3–6 pivots to Monte Carlo sampling of Vidal (2022)'s already analytically known commuting fixed-point partition function, breaks under any non-commuting perturbation or finite vertex energy, and is missing all 4 code/data files it references.
- **Core Literature Anchors**:
  - **Smith, Golan & Ringel (PRR 2020, arXiv:2005.05343)**: Proves FDLU / local-stoquasticity obstructions from modular $(S, T)$ matrices ("intrinsic sign problem" under FDLUs).
  - **Shackleton (PRL 2026, arXiv:2509.03708)**: Proves all finite-group TQDs $\mathcal{D}^\omega(G)$ (including Double Semion) are SSE sign-problem-free—even with diagonal perturbations—via a **non-local diagonal unitary $\tilde{U}$** (gauged SPT FDLU) that acts locally on the **locally flux-free gauge-invariant algebra**. Because $\tilde{U}$ is diagonal, SSE closed-loop phases cancel automatically without evaluating $\tilde{U}$ explicitly.
  - **Freedman & Hastings (CMP 2020, arXiv:1902.10285)**: Every unconstrained 2D tensor-product QCA is stably equivalent to an $\text{FDLU} \times \text{shift}$.

---

## 3. Open Questions (Current State)

1. What exact construction underlies Wei's Dec 26 observation that Levin-Wen appears diagonalizable by a QCA yet with prohibitive computational cost?
2. What mathematically precise class of *efficiently computable*, *beyond-FDLU* transformations can cure sign problems in perturbed local Hamiltonians beyond TQDs?
3. Does ChatGPT Appendix A's negative 3-step loop in $2\times 2$ Fibonacci LW hold up under independent verification?

---

## 4. File Map

- [`archive/`](archive/) — Original Xu–Wei PDF, ChatGPT legacy PDF, [`2026-12-26_Wei_update.md`](archive/2026-12-26_Wei_update.md), [`AUDIT_ChatGPT_note.md`](archive/AUDIT_ChatGPT_note.md).
- [`literature/`](literature/) — [`bibliography.bib`](literature/bibliography.bib), [`Shackleton_2026_TQD_SPF.md`](literature/Shackleton_2026_TQD_SPF.md), [`SmithGolanRingel_2020_IntrinsicSign.md`](literature/SmithGolanRingel_2020_IntrinsicSign.md) *(local third-party PDFs in gitignored `literature/cache/`)*.
- [`notes/00_problem_and_landscape.md`](notes/00_problem_and_landscape.md) — Objective technical background: Levin-Wen setup, definitions, reconciliation of existing results.
