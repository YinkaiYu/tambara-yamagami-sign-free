# Agent & Workflow Retrospectives

Used by [`docs/RSI_PROTOCOL.md`](../docs/RSI_PROTOCOL.md) to capture friction, process mistakes, and concrete improvements across research sprints.

---

## Pending Friction (Log Immediately When Encountered)
- **Local Clock Skew**: Workstation system clock read `2026-12-06` during bootstrap whereas PI calendar date is `2026-12-26`. *Mitigation*: Explicitly record PI calendar dates in Markdown headers and note skew in `STATE.md`.
- **Python Environment Not Yet Synced**: Default system `python` lacks `numpy`/`scipy`, while `uv` is installed and ready. *Next Action*: Run `uv sync --extra dev` at the start of Track T2.

---

## Sprint 0 Retrospective — 2026-12-26 (Bootstrap & Audit)
- **What Worked Well**:
  - Downloading and reading `Shackleton (2026)` and `Smith–Golan–Ringel (2020)` directly from arXiv immediately exposed critical subtleties (e.g., Shackleton's $\tilde{U}$ being a non-local diagonal unitary that is local only on the flux-free algebra; untwisted $\mathcal{D}(S_3)$ being strictly stoquastic and Morita equivalent to non-Abelian $\mathrm{Rep}(S_3)$ Levin-Wen!).
  - Auditing ChatGPT's draft honestly—instead of blindly trusting OR blindly throwing everything away—salvaged two real mathematical anchors (Sec. 2 no-go + Appendix A negative 3-step loop hypothesis) while rejecting the fixed-point bait-and-switch.
- **Process Upgrade Adopted**:
  - Codified the **Adversarial Verification Principle** in `docs/COLLABORATION_PROTOCOL.md` so Gemini 4 and GPT-6.2 Astra cross-check each other's proofs and code before upgrading any Claim ID to `[PROVEN]` / `[VERIFIED-*]`.
