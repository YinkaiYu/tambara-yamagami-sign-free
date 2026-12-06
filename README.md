# Computable QCA & Sign-Problem-Free QMC for Levin-Wen Models

> **A Long-Term Human–AI Collaborative Theoretical & Computational Physics Research Repository**
> Exploring whether—and which—**efficiently computable Quantum Cellular Automata (QCAs) and generalized locality-preserving dualities beyond FDLUs** can cure the Quantum Monte Carlo (SSE) sign problem in **Levin-Wen string-net models** and related topological phases of matter.

---

## Research Team

| Role | Member | Affiliation / Platform |
| :--- | :--- | :--- |
| **Principal Investigator** | **Yin-Kai Yu** | Institute of Physics, CAS (Li Group) |
| **Collaborators** | **Zhong-Chao Wei** (`zcwei@thp.uni-koeln.de`) | Qingdao Binhai University |
| | **Shen-Hao Xu** | Tianjin University of Technology |
| **AI Co-Researchers** | **Gemini 4** | Antigravity (Architecture, Theory Synthesis, Literature, Verification) |
| | **GPT-6.2 Astra** | Codex (Parallel Theory, Code Implementation, Numerical Benchmarks) |

---

## Core Scientific Question

Smith, Golan, and Ringel (2020) proved that many 2D bosonic topological phases—including the double semion model, twisted quantum doubles (TQDs), and non-Abelian Levin-Wen string-nets—have an **intrinsic sign problem** under **finite-depth local unitaries (FDLUs)** and local stoquasticity.

Recently, **Shackleton (PRL 136, 186503, 2026; arXiv:2509.03708)** showed that *all* Twisted Quantum Doubles $\mathcal{D}^\omega(G)$ of finite groups $G$ admit **sign-problem-free (SPF) Stochastic Series Expansion (SSE)** simulations—even with non-integrable perturbations driving topological phase transitions—via a **non-local diagonal unitary** (obtained by gauging an SPT FDLU) that acts locally on the gauge-invariant flux-free algebra.

Our central questions are:
1. **Beyond FDLU & Beyond TQD**: What exact class of **efficiently computable QCAs / constrained-space locality-preserving dualities** maps a local Hamiltonian with an apparent (or FDLU-intrinsic) sign problem to a sign-problem-free local Hamiltonian in SSE/QMC?
2. **Where does general Levin-Wen sit?**: General Levin-Wen fixed points admit exact diagonalizing unitaries, yet generic diagonalizers have prohibitive computational cost. Can we identify **computable non-FDLU transformations** (e.g., Morita/group-theoretical dualities, 2D bosonization $\to$ Majorana semigroup QMC, 3D Clifford QCAs, or categorical path-resummations) that extend sign-problem-free QMC to **non-Abelian Levin-Wen models and their phase transitions**—or prove sharp **computational-complexity / topological obstructions**?

---

## Repository Map

```text
2612_Levin-Wen/
├── AGENTS.md                 # Constitution & workflow protocol for Antigravity & Codex
├── STATE.md                  # Live "current truth" snapshot for instant session handoff
├── ROADMAP.md                # Research tracks, milestones, open questions & decision gates
├── archive/                  # Immutable historical notes, correspondence & legacy AI audits
├── docs/                     # Problem statement, Claims Ledger, Collaboration & RSI protocols
├── literature/               # Master BibTeX & deep technical reading notes (PDFs gitignored)
├── theory/                   # Mathematical taxonomies, proofs, constructions & counterexamples
├── src/lwqca/                # Modular Python physics package (models, QCA/dualities, SSE, ED)
├── experiments/              # Reproducible numerical runs (configs, scripts, benchmark summaries)
├── tests/                    # Automated physics-invariant & algebraic verification tests
├── lab_notebook/             # Chronological dated research entries & dead-end records
├── manuscripts/              # Paper drafts, collaborator memos & publication figures
└── meta/                     # Recursive Self-Improvement logs (architectural evolution & retros)
```

---

## Key Entry Points

- **Current Status & Next Actions**: [`STATE.md`](STATE.md)
- **Scientific Problem & Notation**: [`docs/PROBLEM_STATEMENT.md`](docs/PROBLEM_STATEMENT.md)
- **Verified vs. Open Claims**: [`docs/CLAIMS_LEDGER.md`](docs/CLAIMS_LEDGER.md)
- **Research Roadmap**: [`ROADMAP.md`](ROADMAP.md)
- **QCA / Sign-Problem Taxonomy**: [`theory/taxonomy/QCA_and_Sign_Problem_Taxonomy.md`](theory/taxonomy/QCA_and_Sign_Problem_Taxonomy.md)
- **Audit of Legacy ChatGPT Draft**: [`archive/legacy_ai_drafts/AUDIT_ChatGPT_note.md`](archive/legacy_ai_drafts/AUDIT_ChatGPT_note.md)
- **Collaborator Progress Log**: [`archive/correspondence/2026-12-26_Wei_progress_update.md`](archive/correspondence/2026-12-26_Wei_progress_update.md)

---

## Quickstart (Numerical Environment)

```powershell
# Create/sync Python environment with uv (when numerical work begins)
uv sync --extra dev

# Run automated physics verification suite
uv run pytest

# Lint code
uv run ruff check src tests
```

---

## Epistemic Discipline & Recursive Self-Improvement

Every claim is tagged (`[PROVEN]`, `[VERIFIED-ED]`, `[VERIFIED-QMC]`, `[CONJECTURE]`, `[HYPOTHESIS]`, `[REFUTED]`, `[UNVERIFIED-EXTERNAL]`) in [`docs/CLAIMS_LEDGER.md`](docs/CLAIMS_LEDGER.md). The repository itself evolves via [`docs/RSI_PROTOCOL.md`](docs/RSI_PROTOCOL.md), ensuring structure, abstractions, and documentation continuously sharpen as the physics matures.
