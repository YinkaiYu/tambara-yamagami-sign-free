# AGENTS.md

This is a physics research repository led by **Yin-Kai Yu** (IOP CAS) in collaboration with **Zhong-Chao Wei** and **Shen-Hao Xu**, exploring **efficiently computable QCAs / dualities and sign-problem-free QMC/SSE for Levin-Wen string-net models**.

Multiple AI agents (e.g., Antigravity, Codex, or any fresh session) will enter and leave this workspace. **Do not assume preset agent roles or rigid workflow bureaucracy.** The core job of this repository is **context management**—making it effortless for any new session to grasp the current state of the physics and keep pushing forward.

---

## 1. Quick Context Bootstrap
When starting a session:
1. Read [`STATE.md`](STATE.md) (current scientific picture, open questions, file map) and [`TODO.md`](TODO.md) (standing user principles and active issue checklist).
2. Check `git log -n 5 --oneline` to see the latest changes.
3. Open only the specific files in `notes/`, `literature/`, or `archive/` relevant to the current task.

---

## 2. Core Principles

- **Context First, Zero Bloat**: Put nontrivial derivations, counterexamples, or findings into `notes/` (not lost in ephemeral chat), and keep `STATE.md` short and up-to-date when conclusions or directions shift. Only commit established context, real results, and settled decisions—keep tentative brainstorming out of the repo so future sessions stay unboxed.
- **Independent Audit Before Closing Issues**: Record durable user principles and open issues in `TODO.md`; never check off an item yourself—have an independent subagent (not the author of that edit) verify full compliance against the final artifacts and cite its audit evidence before marking `[x]`.
- **Occam's Razor & Organic RSI (*如非必要，勿增实体*)**: The repo structure should fit the *current* research stage—never create empty scaffolding in advance. Add folders (e.g. `code/`, `paper/`) only when real code or drafts emerge, and merge, refactor, or prune files whenever the structure starts causing friction.
- **Scientific & Academic Integrity**:
  - Clearly distinguish what is **proven/verified** from what is a **conjecture, working idea, or unverified claim**.
  - Never skip steps in research derivations; verify every step thoroughly.
  - Be explicit about scope when it matters physically (Hilbert space, locality class, fixed point vs. perturbed Hamiltonian).
  - Never cite or trust numbers/claims from `archive/Levin_Wen_QCA_SSE_note_zh.pdf` without independent verification; keep `archive/` originals untouched.
  - **Exact BibTeX & DOI**: Every entry in `literature/bibliography.bib`—including authors, title, journal, volume, pages, year, and DOI—must be independently verified against publisher or arXiv metadata. Never write citations or DOIs from memory.
- **Clean Git**: Use `git` to track meaningful research steps with clear messages. Keep third-party downloaded PDFs inside gitignored `literature/cache/`.

---

## 3. Physics-First Derivation & Writing Standards

Apply these principles across research notes and especially when drafting papers or supplementary material:
- **Reader-Friendly & Physics-First**: Write for broad working physicists, not a narrow math clique. Minimize obscure mathematical jargon, minimize newly introduced variables/notations (*如非必要，勿增实体*), and never coin internal abbreviations or unexplained shorthand that shift cognitive burden onto the reader.
- **Smooth, Step-by-Step Logic**: Guide the reader patiently from start to finish with no logical jumps. Write supplementary material like clear lecture notes so others can follow and reproduce every detail.
- **Self-Contained & Confident Prose**: Assume the reader has zero internal collaboration context. Write directly and confidently—no unnecessary defensive hedging that undersells the physics, and never include meta-sentences written merely to echo an author's prompt or preference.
- **Avoid AIGC Prose Habits**: Avoid repetitive "not A, but B" (*不是……而是……*) constructions, excessive colons/semicolons, and laundry lists of piled-up buzzwords.
