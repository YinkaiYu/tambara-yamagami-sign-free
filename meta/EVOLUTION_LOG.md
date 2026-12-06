# Architectural Evolution Log (RSI History)

Records every structural, governance, tooling, or convention change made to this repository under [`docs/RSI_PROTOCOL.md`](../docs/RSI_PROTOCOL.md).

---

## `v0.1.0` — 2026-12-26 — Initial AI-for-Physics Architecture Bootstrap
- **Author**: Gemini 4 (Antigravity)
- **Trigger**: Project kickoff by Yin-Kai Yu following Zhong-Chao Wei's Dec 26 progress update.
- **Architectural Decisions**:
  1. **Universal Multi-Agent Constitution (`AGENTS.md` + `STATE.md`)**: Designed explicitly for seamless handoff between Gemini 4 (Antigravity), GPT-6.2 Astra (Codex), and Yin-Kai Yu, using git history and `STATE.md` as shared memory.
  2. **Epistemic Anti-Slop Layer (`docs/CLAIMS_LEDGER.md` + `archive/legacy_ai_drafts/AUDIT_ChatGPT_note.md`)**: Introduced mandatory epistemic status badges (`[PROVEN]`, `[VERIFIED-ED]`, `[CONJECTURE]`, `[HYPOTHESIS]`, `[REFUTED]`, `[UNVERIFIED-EXTERNAL]`) so legacy AI outputs or unverified extrapolations never contaminate research proofs.
  3. **Immutable Provenance Archive (`archive/`)**: Preserved collaborator PDFs and ChatGPT's prior draft verbatim with SHA-256 hashes while keeping the root directory clean.
  4. **Third-Party Literature Hygiene (`literature/cache/` gitignored)**: Keeps verified `.bib` and structured reading notes in git while keeping downloaded external arXiv PDFs local-only in compliance with redistribution licenses.
  5. **Closed-Loop RSI (`docs/RSI_PROTOCOL.md` + `meta/`)**: Embedded concrete refactoring triggers (entropy, duplication, onboarding bloat, paradigm pivots) so the repository continuously refines itself.
- **Expected Next Evolution (`v0.2.0`)**: Once Track T2 (`src/lwqca/`) populates with active Python modules and tests, evaluate adding a lightweight `Makefile` / `justfile` or GitHub Actions CI workflow if remote hosting is added.
