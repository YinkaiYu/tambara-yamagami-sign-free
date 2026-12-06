# Multi-Agent Collaboration Protocol

This repository is co-developed by a **Human PI (Yin-Kai Yu)** and two distinct frontier AI agents—**Gemini 4 (Antigravity)** and **GPT-6.2 Astra (Codex)**—in close scientific collaboration with **Zhong-Chao Wei** and **Shen-Hao Xu**.

---

## 1. Roles & Complementary Strengths

- **Yin-Kai Yu (PI)**: Scientific direction, strategic decisions, collaborator communication (Zhong-Chao Wei / Shen-Hao Xu), final arbitration on proofs and manuscript claims.
- **Gemini 4 (Antigravity)**: Repository stewardship, architectural design, deep literature synthesis, analytical framing, cross-verification & anti-slop auditing, Recursive Self-Improvement refactors.
- **GPT-6.2 Astra (Codex)**: Parallel derivations, rapid prototyping and implementation of `src/lwqca/` numerical solvers/ED/SSE benchmarks, independent proof-checking & adversarial counterexample hunting.

> **Adversarial Verification Principle**: Whenever Agent A produces a nontrivial proof, algebraic construction, or numerical benchmark, Agent B should be asked to **independently audit or re-derive** it (especially edge cases, gauge conventions, boundary conditions, and scaling claims) before upgrading its tag in `docs/CLAIMS_LEDGER.md` to `[PROVEN]` or `[VERIFIED-*]`.

---

## 2. Git & Branching Discipline

1. **Main branch (`master` / `main`)**: Always clean, passing `pytest`, with synchronized `STATE.md` and `docs/CLAIMS_LEDGER.md`.
2. **Feature / Track branches** (recommended for multi-step or parallel work):
   - `track/t1-ec-qca-theory`
   - `track/t2-ed-verification`
   - `track/t3-rep-s3-morita`
   - `track/t4-ising-bosonization`
   - `track/t5-3d-clifford-qca`
   - `track/t6-fibonacci-complexity`
   - `rsi/refactor-<date>`
3. **Commit Message Format**:
   ```text
   <scope>(<area>): <imperative concise summary>

   <Optional 2-4 line explanation of WHY and verification performed>

   Co-Authored-By: <Agent Name (Platform)> <<agent@platform.local>>
   ```
   Allowed scopes: `repo`, `theory`, `lit`, `code`, `exp`, `note`, `paper`, `rsi`.
4. **No Unchecked Binary Bloat**: Never commit `.npz`, `.npy`, `.h5`, or downloaded external arXiv PDFs (`literature/cache/` is gitignored). Commit lightweight JSON/CSV/Markdown benchmark summaries and deterministic reproduction scripts + seeds instead.

---

## 3. Inter-Agent Handoff Standard

Because Antigravity and Codex do not share live conversation memory, **the git repository IS our shared brain**:
- **Start of Session**: Read `AGENTS.md` $\to$ `STATE.md` $\to$ `git log -n 5 --stat`.
- **During Session**: Write intermediate derivations directly into `theory/derivations/` or `lab_notebook/YYYY-MM-DD_NNN_slug.md` (not solely in ephemeral chat replies!).
- **End of Session**:
  1. Update `STATE.md` ("Last Updated", "Updated By", "Executive Summary", "Handoff Notes").
  2. Update `docs/CLAIMS_LEDGER.md` if any claim was proven, verified, refined, or refuted.
  3. Record failed attempts / negative results in `lab_notebook/` (negative results are high-value research output!).
  4. Commit cleanly so the next agent starts from a clean working tree.

---

## 4. Citation & Derivation Hygiene

- All cited papers must have an entry in `literature/bibliography.bib` with verified arXiv ID and/or DOI.
- Never copy an equation from memory without checking gauge/sign conventions (e.g., Fibonacci $F$-symbol normalization, vertex orientation in TQD 3-cocycles, sign of $H = -\sum A_v - \sum B_p$). Explicitly state convention choices at the top of every `theory/` note and `src/lwqca/` module.
