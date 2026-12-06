# AGENTS.md — AI-for-Physics Research Constitution

> **Repository**: `2612_Levin-Wen` — *Computable QCA, Dualities, and Sign-Problem-Free QMC/SSE for Levin-Wen Models*
> **Human PI**: Yin-Kai Yu (Institute of Physics, CAS / Li Group)
> **Collaborators**: Zhong-Chao Wei (Qingdao Binhai University), Shen-Hao Xu (Tianjin University of Technology)
> **AI Co-Researchers**: Gemini 4 (Antigravity) & GPT-6.2 Astra (Codex)

This file is the **authoritative operating manual** for every AI agent entering this workspace. Read it alongside [`STATE.md`](STATE.md) before making any analytical claim, code edit, or git commit.

---

## 1. Session Bootstrap Protocol (Mandatory First 60 Seconds)

Before starting work on any task:
1. Read **`STATE.md`** to synchronize with the latest verified findings, active hypotheses, and open blockers.
2. Read **`docs/CLAIMS_LEDGER.md`** before citing or building on any theorem, no-go result, or numerical benchmark.
3. Read **`ROADMAP.md`** if choosing or re-prioritizing research directions.
4. Check `git status` and `git log -n 5 --oneline` to inspect recent commits from Yin-Kai Yu or peer agents (Antigravity / Codex).

---

## 2. Scientific Integrity & Anti-Slop Rules (Zero Tolerance)

This repository exists to produce **publication-grade theoretical and computational physics**, never plausible-sounding filler.

1. **Epistemic Tagging**: Every nontrivial claim in `docs/`, `theory/`, `literature/notes/`, and `lab_notebook/` MUST carry one of the standard status tags:
   - `[PROVEN]` — Complete, line-by-line verified mathematical derivation with explicit hypotheses and domain of validity.
   - `[VERIFIED-ED]` / `[VERIFIED-QMC]` — Independently reproduced by code in `src/` + passing test(s) in `tests/` with recorded seed and residual tolerances.
   - `[CONJECTURE]` — Well-motivated mathematical/physical expectation supported by partial evidence or literature, not yet proven.
   - `[HYPOTHESIS]` — Candidate research direction to be tested and potentially falsified.
   - `[REFUTED]` — Disproven with explicit counterexample or proof; retained in the ledger so no agent repeats the dead end.
   - `[UNVERIFIED-EXTERNAL]` — Claim from an external draft or legacy AI output (e.g., `archive/legacy_ai_drafts/`) not yet independently re-derived or reproduced by our codebase.
2. **Scope Precision**: Never blur distinct mathematical objects! Always state explicitly:
   - Hilbert space: full microscopic tensor-product space $\mathcal{H}_{\text{full}}$ vs. vertex-constrained ($A_v = 1$) vs. locally flux-free subspace vs. fusion/syndrome space.
   - Locality class: FDLU vs. 2D/3D tensor-product QCA vs. subspace-restricted QCA (sQCA) vs. non-local diagonal phase unitary vs. sequential quantum circuit (SQC) / finite-bond-dimension MPO duality.
   - Model regime: commuting-projector fixed point vs. diagonal perturbation vs. generic non-commuting perturbation.
   - Sign-problem definition: term-wise stoquasticity vs. SSE closed-loop positivity (Hen criterion / diagonal-unitary equivalence) vs. resummed/coarse-grained positivity vs. fermionic/Majorana DQMC positivity.
3. **No Silent Goalpost-Moving**: The ultimate goal is **sign-problem-free QMC/SSE for *non-integrable / perturbed* topological phases beyond FDLU (especially Levin-Wen string-nets)** via **efficiently computable QCA/dualities** — NOT merely re-sampling known exact partition functions of unperturbed commuting-projector fixed points.
4. **Verify Before Trusting**: Never cite numerical tables, $F$-symbols, or matrix identities from `archive/legacy_ai_drafts/` without re-verifying them via `src/` and `tests/`.
5. **Preserve Immutables**: Files inside `archive/` are **read-only historical records**. Add audit notes alongside them; never modify or delete original archival files.

---

## 3. Repository Architecture & Ownership Map

| Path | Role | Mutability Policy |
| :--- | :--- | :--- |
| `AGENTS.md`, `README.md`, `STATE.md`, `ROADMAP.md` | Governance, overview, live state, research plan | Keep concise & synchronized |
| `archive/` | Collaborator notes, correspondence, legacy AI drafts + audits | **Immutable originals**; append-only audits/logs |
| `docs/` | Canonical problem statement, claims ledger, collaboration & RSI protocols | Curated living truth |
| `literature/` | `bibliography.bib`, structured technical notes, gitignored PDF cache | Track `.bib` & `.md`; gitignore `cache/` |
| `theory/` | Taxonomies, proofs, constructions, counterexamples | Rigorous LaTeX-ready Markdown |
| `src/lwqca/` | Reusable, modular, typed Python physics library | Clean code, zero hard-coded scratch paths |
| `experiments/` | Self-contained reproducible numerical runs (config + script + summary) | Commit configs/summaries; gitignore heavy raw binaries |
| `tests/` | Automated physics-invariant & algebraic verification tests (`pytest`) | Must pass before merging/closing numerical tasks |
| `lab_notebook/` | Dated session records (`YYYY-MM-DD_NNN_slug.md`) | Chronological log; periodically synthesized into `docs/` & `theory/` |
| `manuscripts/` | Paper drafts, collaborator memos, publication figures | Synced only with `[PROVEN]` / `[VERIFIED-*]` results |
| `meta/` | `EVOLUTION_LOG.md` & `RETROSPECTIVES.md` for Recursive Self-Improvement | Updated on refactors and milestone closures |

---

## 4. Multi-Agent Workflow & Git Discipline

Both **Gemini 4 (Antigravity)** and **GPT-6.2 Astra (Codex)** operate in this repository under Yin-Kai Yu's supervision. See [`docs/COLLABORATION_PROTOCOL.md`](docs/COLLABORATION_PROTOCOL.md) for full details.

- **Atomic, Descriptive Commits**: Use Conventional Commits scoped by domain:
  - `repo(...)`: structure, tooling, docs governance, RSI refactors
  - `theory(...)`: proofs, derivations, taxonomies, counterexamples
  - `lit(...)`: bibliography updates, literature reading notes
  - `code(...)`: `src/lwqca/` library changes and `tests/`
  - `exp(...)`: numerical experiments and benchmark summaries
  - `note(...)`: lab notebook entries, collaborator correspondence logs
  - `paper(...)`: manuscript drafts and figures
- **Agent Attribution Trailer**: Every commit authored by an AI agent MUST include a git trailer identifying the agent and session focus:
  ```text
  Co-Authored-By: Gemini 4 (Antigravity) <agent@antigravity.local>
  ```
  or
  ```text
  Co-Authored-By: GPT-6.2 Astra (Codex) <agent@codex.local>
  ```
- **Session Closeout Checklist**: Before ending a nontrivial session:
  1. Run `pytest` if any code in `src/` or `tests/` changed.
  2. Update `STATE.md` (current status, last completed work, next concrete action).
  3. Update `docs/CLAIMS_LEDGER.md` if any claim status changed.
  4. Record nontrivial exploration or dead ends in `lab_notebook/`.
  5. Commit cleanly with `git status` showing a clean working tree (unless WIP is intentionally left with an explicit note in `STATE.md`).

---

## 5. Recursive Self-Improvement (RSI) Mandate

This repository is a **living research organism**, NOT a static folder. Follow [`docs/RSI_PROTOCOL.md`](docs/RSI_PROTOCOL.md):
- **Trigger Conditions**: Conduct a lightweight structural audit whenever: (a) a milestone closes, (b) 5+ new notes/experiments accumulate in any folder, (c) a peer agent reports friction finding context or running code, or (d) our mathematical framing pivots (e.g., new definition of computable QCA).
- **RSI Actions**:
  1. Distill scattered `lab_notebook/` insights into canonical `theory/` and `docs/` files.
  2. Refactor `src/lwqca/` abstractions as soon as duplicated code appears across two models or experiments.
  3. Prune obsolete todos, supersede outdated hypotheses (moving them to `[REFUTED]` with rationale), and tighten `AGENTS.md` / `STATE.md` so agent bootstrap remains fast.
  4. Log every meaningful architectural or process upgrade in `meta/EVOLUTION_LOG.md` and lessons learned in `meta/RETROSPECTIVES.md`.

---

## 6. Tooling & Environment Notes

- **Python / Package Management**: Managed via `pyproject.toml` and `uv` (`uv sync`, `uv run pytest`, `uv run ruff check`). Do not pollute the global Python environment.
- **Third-Party Papers**: Downloaded arXiv PDFs belong exclusively in `literature/cache/` (gitignored). Always respect arXiv API rate limits and paper licenses (see `.licenses/`).
- **Date Convention**: Historical correspondence and research entries use the actual research calendar date provided by the PI (note: check `STATE.md` for date notes if local OS clock differs).
