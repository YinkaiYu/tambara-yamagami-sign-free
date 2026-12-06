# Archive Index & Provenance Ledger

Files in `archive/` are **immutable primary historical records**. Never silently overwrite, reformat, or delete original collaborator notes, correspondence, or legacy AI drafts. Add critical evaluations or errata as companion Markdown files.

---

## Inventory

| Category | File | Original Date | Author / Source | SHA-256 | Status / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Collaborator Note | [`collaborator_notes/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](collaborator_notes/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf) | 2026-10-16 | Shen-Hao Xu & Zhong-Chao Wei | `A0224D9843538CBE15521D40D87C8FD0681A1A2096B9DD7C90D0938EB066FFC9` | Original 1-page research idea note motivating this project |
| Correspondence | [`correspondence/2026-12-26_Wei_progress_update.md`](correspondence/2026-12-26_Wei_progress_update.md) | 2026-12-26 | Zhong-Chao Wei (relayed by Yin-Kai Yu) | *(Markdown record)* | Crucial strategic update pivoting focus to *efficiently computable QCAs* |
| Legacy AI Draft | [`legacy_ai_drafts/Levin_Wen_QCA_SSE_note_zh.pdf`](legacy_ai_drafts/Levin_Wen_QCA_SSE_note_zh.pdf) | 2026-10-16 *(compiled 2026-12)* | ChatGPT (prior ad-hoc attempt) | `FA4AC8402420A5153FA52E541F3E1D22BBA55B5EC77B9A6D385FA7667AB14537` | **Quarantined legacy draft**; see companion peer-review audit below |
| Audit Report | [`legacy_ai_drafts/AUDIT_ChatGPT_note.md`](legacy_ai_drafts/AUDIT_ChatGPT_note.md) | 2026-12-26 | Gemini 4 (Antigravity) | *(Markdown audit)* | Section-by-section verification & anti-slop critique of the ChatGPT draft |

---

## Archival Rules

1. **Adding new collaborator materials**: Place new PDFs/slides from Zhong-Chao Wei or Shen-Hao Xu under `archive/collaborator_notes/` with date prefix `YYYY-MM-DD_...` (existing initial PDF keeps its exact original filename for searchability). Record SHA-256 in the table above.
2. **Adding correspondence**: Log key email/message exchanges under `archive/correspondence/YYYY-MM-DD_<sender>_<topic>.md` with verbatim quote + structured technical takeaways.
3. **Epistemic quarantine**: Claims inside `archive/legacy_ai_drafts/` default to `[UNVERIFIED-EXTERNAL]` in [`docs/CLAIMS_LEDGER.md`](../docs/CLAIMS_LEDGER.md) until independently proven or reproduced by code in `src/lwqca/` + `tests/`.
