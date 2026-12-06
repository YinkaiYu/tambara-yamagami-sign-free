# AGENTS.md

This is a physics research repository led by **Yin-Kai Yu** (IOP CAS) in collaboration with **Zhong-Chao Wei** and **Shen-Hao Xu**, exploring **efficiently computable QCAs / dualities and sign-problem-free QMC/SSE for Levin-Wen string-net models**.

Multiple AI agents (e.g., Antigravity, Codex, or any fresh session) will enter and leave this workspace. **Do not assume preset agent roles or rigid workflow bureaucracy.** The core job of this repository is **context management**—making it effortless for any new session to grasp the current state of the physics and keep pushing forward.

---

## 1. Quick Context Bootstrap
When starting a session:
1. Read [`STATE.md`](STATE.md) (current scientific picture, open directions, file map).
2. Check `git log -n 5 --oneline` to see the latest changes.
3. Open only the specific files in `notes/`, `literature/`, or `archive/` relevant to the current task.

---

## 2. Core Principles

- **Context First, Zero Bloat**: Put nontrivial derivations, counterexamples, or findings into `notes/` (not lost in ephemeral chat), and keep `STATE.md` short and up-to-date when conclusions or directions shift. Only commit established context, real results, and settled decisions—keep tentative brainstorming out of the repo so future sessions stay unboxed.
- **Occam's Razor & Organic RSI (*如非必要，勿增实体*)**: The repo structure should fit the *current* research stage—never create empty scaffolding in advance. Add folders (e.g. `code/`, `paper/`) only when real code or drafts emerge, and merge, refactor, or prune files whenever the structure starts causing friction.
- **Scientific Honesty**:
  - Clearly distinguish what is **proven/verified** from what is a **conjecture, working idea, or unverified claim**.
  - Be explicit about scope when it matters physically (Hilbert space: full tensor-product vs. $A_v=1$ vs. flux-free subspace; locality class: FDLU vs. 2D/3D QCA vs. subspace QCA vs. MPO/SQC duality; fixed point vs. perturbed Hamiltonian).
  - Never silently treat the unperturbed commuting-projector fixed point as solving the perturbed QMC problem.
  - Keep `archive/` originals untouched; do not trust numbers or claims from `archive/Levin_Wen_QCA_SSE_note_zh.pdf` without independent verification.
- **Physics-First Communication**: Be mathematically rigorous, yet **clear, direct, and accessible to a working physicist**. Lead with physical intuition and elementary derivations before formalism; avoid unnecessary defensive hedging or gratuitous abstraction.
- **Clean Git**: Use `git` to track meaningful research steps with clear, informative commit messages (git history is our chronological log). Keep third-party downloaded PDFs inside gitignored `literature/cache/`.
