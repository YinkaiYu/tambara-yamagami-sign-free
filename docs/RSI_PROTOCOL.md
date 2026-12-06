# Recursive Self-Improvement (RSI) Protocol

> *"注意仓库结构和内容不是一陈不变的，应当及时做好维护、整理、重构，实现 Recursive Self-Improvement。"* — PI Mandate (2026-12-26)

A long-term AI-for-Physics repository degrades into clutter if treated as append-only. Conversely, reckless restructuring destroys provenance. This protocol establishes a disciplined **closed-loop self-improvement cycle** for both the **repository architecture** and **agent workflows**.

---

## 1. The RSI Cycle

```text
  [Research Sprint] ──► [Observe Friction / Drift] ──► [Retrospective]
         ▲                                                    │
         │                                                    ▼
  [Updated Constitution & Repo] ◄── [Atomic RSI Refactor] ◄── [Propose Upgrade]
```

1. **Observe**: During normal research, whenever an agent hits friction (ambiguous notation, duplicated Hamiltonian code, stale `STATE.md`, bloated `lab_notebook/`, unclear test harness, or an outdated hypothesis lingering in `ROADMAP.md`), note it immediately under `Pending Friction` in `meta/RETROSPECTIVES.md`.
2. **Reflect**: At every RSI trigger, review `meta/RETROSPECTIVES.md`, `STATE.md`, `docs/CLAIMS_LEDGER.md`, and the directory tree.
3. **Refactor Atomically**: Execute structural, documentation, or code refactors in dedicated `rsi(...)` commits—never mix big refactors silently into a physics derivation commit.
4. **Record Evolution**: Log every architectural or workflow change (with rationale and before/after impact) in `meta/EVOLUTION_LOG.md`.

---

## 2. Mandatory RSI Triggers

Run an RSI maintenance pass whenever **any** of the following triggers fires:
- **Milestone Trigger**: Completion of a Phase or Track Gate in `ROADMAP.md`.
- **Entropy Trigger**: Any folder (`lab_notebook/`, `theory/derivations/`, `experiments/`) exceeds **5 new items** since the last synthesis pass.
- **Paradigm Pivot Trigger**: A major theoretical breakthrough, counterexample, or collaborator update (like Wei's Dec 26 pivot!) changes the core framing or taxonomy.
- **Code Duplication Trigger**: Two benchmark models or experiments duplicate lattice geometry, $F$-symbol handling, or SSE estimator code $\implies$ immediately factor into `src/lwqca/`.
- **Onboarding Bloat Trigger**: `AGENTS.md` exceeds ~200 lines or `STATE.md` exceeds ~120 lines $\implies$ distill details into `docs/` so session bootstrap stays sharp and low-token.

---

## 3. RSI Maintenance Checklist

- [ ] **Distill & Compress**: Promote mature insights from `lab_notebook/` into canonical `theory/` notes and `docs/CLAIMS_LEDGER.md`; add a one-line cross-link at the top of superseded notebook entries.
- [ ] **Prune & Supersede**: Mark obsolete roadmap branches as `[COMPLETED]` or `[SUPERSEDED / REFUTED]` with links to evidence. Never silently delete failed physics attempts—archive or tag them clearly!
- [ ] **Code Hygiene**: Run `uv run ruff check src tests` and `uv run pytest`; remove dead scratch scripts; verify every experiment in `experiments/` has a `README.md` or metadata JSON with exact seed & command.
- [ ] **Convention Alignment**: Check that notation in `docs/PROBLEM_STATEMENT.md`, `theory/`, and `src/lwqca/` docstrings agree 100%.
- [ ] **Prompt / Rule Tuning**: Refine `AGENTS.md` if agents repeatedly made a preventable mistake (e.g., sign convention mismatch, forgetting to update `STATE.md`).
- [ ] **Log It**: Append an entry to `meta/EVOLUTION_LOG.md` and `meta/RETROSPECTIVES.md`.
