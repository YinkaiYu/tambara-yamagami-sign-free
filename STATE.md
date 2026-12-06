# STATE.md — Living Research Snapshot

> **Last Updated**: 2026-12-26
> **Updated By**: Gemini 4 (Antigravity)
> **Repository Phase**: `Phase 0 — Bootstrap, Archival Audit & Framing` (Complete $\to$ ready for `Phase 1`)
> **Date Note**: Research timeline follows PI's calendar (`2026-10-16` initial note, `2026-12-26` Wei update & repo launch). Note that the local workstation OS clock read `2026-12-06` during bootstrap; research logs use the true calendar date `2026-12-26`.

---

## 1. Executive Summary of Current Truth

1. **Collaborator's Initial Idea (`2026-10-16`)**: Shen-Hao Xu & Zhong-Chao Wei proposed that a Levin-Wen model on a torus can be diagonalized by a QCA, mapping a sign-problematic topological Hamiltonian to a sign-problem-free (SPF) local Hamiltonian in SSE (and enabling SPF perturbations around it).
2. **Collaborator's Progress Update (`2026-12-26`)**: Zhong-Chao Wei reported that while signs point toward QCA-type diagonalizability of Levin-Wen models, **the computational cost of the diagonalizing unitary is generically too high** to cure the sign problem in practice. By contrast, Twisted Quantum Double (TQD) sign-free simulation (Shackleton, PRL 2026) leverages a **simply computable transformation** going one step beyond FDLU. **Key strategic pivot**: *identifying new classes of efficiently computable QCAs / locality-preserving dualities beyond FDLU.*
3. **Audit of Legacy ChatGPT Draft (`Levin_Wen_QCA_SSE_note_zh.pdf`)**:
   - **Valid parts to retain (after independent code check)**:
     - Sec. 2 no-go proof: a bounded-range QCA on the *full microscopic tensor-product Hilbert space* cannot diagonalize a topologically degenerate torus Levin-Wen model into the microscopic product basis (local indistinguishability $POP = c(O)P$).
     - Appendix A (status `[UNVERIFIED-EXTERNAL]` until coded): explicit 3-step negative closed SSE loop $a \to b \to c \to a$ in $2\times 2$ Fibonacci Levin-Wen, which—if verified—rules out **any** diagonal phase unitary (Shackleton's mechanism!) in the standard edge-label basis.
   - **Why it missed the real research target**:
     - Sec. 3–6 pivoted to a trivial trace-resummed heat-bath sampling of the already analytically solvable unperturbed Fibonacci fixed point (Vidal 2022), which immediately fails under any non-commuting perturbation (e.g., string tension $-h\sum_e |1\rangle_e\langle 1|$) or finite vertex energy.
     - Its referenced Python scripts and `.npz`/`.json` artifacts are missing from the workspace.
4. **Sharp Literature Diagnosis**:
   - **Shackleton (PRL 136, 186503, 2026; arXiv:2509.03708)** works via **gauging a diagonal SPT FDLU** $\to$ a **non-local diagonal unitary $\tilde{U}$** that acts as a **locality-preserving automorphism on the flux-free gauge-invariant algebra**, mapping TQDs $\mathcal{D}^\omega(G)$ to untwisted stoquastic $\mathcal{D}(G)$. Because $\tilde{U}$ is diagonal, SSE loop phases cancel automatically without evaluating $\tilde{U}$ explicitly, and diagonal perturbations remain SPF.
   - **Freedman–Hastings (CMP 2020)** implies every 2D tensor-product QCA is stably an $\text{FDLU} \times \text{shift}$. Therefore, going *genuinely beyond FDLU* in 2D **requires** either: (i) **subspace/algebra-restricted QCAs** (like Shackleton's flux-free gauging unitary or 2D bosonization), (ii) **non-tensor-product / categorical dualities** (Morita equivalence / finite-bond-dimension MPO / sequential circuits), or moving to **(iii) 3D non-FDLU Clifford/monomial QCAs** (Haah / Shirley / Walker-Wang).

---

## 2. Active Research Tracks (Priority Order)

| Track | Status | Next Concrete Deliverable |
| :--- | :--- | :--- |
| **T1: Formalize EC-QCA / EC-sQCA Framework** | `READY` | Draft formal definitions & hierarchy theorem in `theory/derivations/001_ec_qca_definition.md` |
| **T2: Benchmark Codebase & Independent Verification** | `READY` | Implement `src/lwqca/` $2\times 2$ torus ED for Double Semion & Fibonacci; verify Appendix A negative 3-cycle & Hen loop-sign diagnostic |
| **T3: Group-Theoretical Non-Abelian Levin-Wen (`Rep(S_3)`)** | `QUEUED` | Construct explicit computable Morita / Fourier duality $\text{Rep}(S_3) \leftrightarrow \mathcal{D}(S_3)$ and test SPF perturbations |
| **T4: Ising Levin-Wen via 2D Bosonization $\to$ Majorana QMC** | `QUEUED` | Test hypothesis: Chen–Kapustin 2D bosonization QCA maps $\mathcal{Z}(\text{Ising})$ (+ perturbations) to Wei-semigroup SPF Majorana DQMC |
| **T5: 3D Non-FDLU Clifford QCA $\to$ SPF 3D Topological Models** | `QUEUED` | Construct explicit SPF perturbed Walker-Wang / 3D twisted model via Haah/Shirley Clifford QCA |
| **T6: Fibonacci Complexity / Cost Quantification** | `QUEUED` | Quantify classical cost of exact diagonalizers / SQC / tube basis for $\mathcal{Z}(\text{Fib})$ and probe sharp obstructions |

---

## 3. Open Questions Requiring PI / Collaborator Alignment

1. **Clarify Wei's Dec 26 remark**: Ask Zhong-Chao Wei what specific construction gave him "种种迹象表明Levin-Wen模型可以被QCA对角化" (e.g., constrained-space QCA, sequential circuit / MERA disentangler, or tube-algebra unitary) and how he quantifies its computational cost.
2. **Prioritize First Sprint**: Should Gemini 4 + GPT-6.2 Astra attack **Track T1 + T2** first (rigorous foundation + verified ED/SSE diagnostic toolkit), or jump directly into **Track T3 (`Rep(S_3)` Morita duality)** / **Track T4 (Ising bosonization $\to$ Majorana QMC)** / **Track T5 (3D Clifford QCA)**?

---

## 4. Handoff Notes for Next Agent (Antigravity or Codex)

- Workspace is cleanly initialized with git, structured archive, literature notes (`Shackleton 2026`, `Smith-Golan-Ringel 2020`), initial taxonomy, and `pyproject.toml`.
- Local copies of `Shackleton_2509.03708.pdf` and `SmithGolanRingel_2005.05343.pdf` are cached in `literature/cache/` (gitignored) for immediate reading.
- No Python dependencies have been installed yet (`uv sync --extra dev` is ready to run on the first coding sprint).
