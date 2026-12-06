# Literature Knowledge Base

This folder curates verified references and structured technical reading notes directly relevant to QCA, dualities, Levin-Wen string-nets, and the QMC sign problem.

## Structure
- [`bibliography.bib`](bibliography.bib) — Master BibTeX file with verified arXiv IDs and DOIs.
- [`notes/`](notes/) — Concise, equation-accurate technical breakdowns extracting exact theorems, hypotheses, mechanisms, and limitations:
  - [`Shackleton_2026_TQD_SPF.md`](notes/Shackleton_2026_TQD_SPF.md) — PRL 136, 186503 (2026), arXiv:2509.03708
  - [`SmithGolanRingel_2020_IntrinsicSign.md`](notes/SmithGolanRingel_2020_IntrinsicSign.md) — PRR 2, 033515 (2020), arXiv:2005.05343
- `cache/` *(gitignored)* — Local third-party arXiv PDFs and API JSON metadata (never committed to git; see `.licenses/literature_search_arxiv_LICENSE.txt`).

## Priority Reading Queue (Next Additions)
- [ ] **Freedman & Hastings (2020)**, *Classification of Quantum Cellular Automata*, CMP 376, 1171 (arXiv:1902.10285) — 2D QCA = FDLU $\times$ shift vs. 3D non-FDLU QCAs.
- [ ] **Hen (2021)**, *Determining QMC simulability with geometric phases*, PRR 3, 023080 (arXiv:2012.02022) — Exact loop-phase criterion underlying Shackleton (2026).
- [ ] **Chen, Dua, Hermele, Stephen, Tantivasadakarn, Vanhove & Zhao (2024)**, *Sequential quantum circuits as maps between gapped phases* — Sequential preparation/disentangling of string-nets.
- [ ] **Chen, Kapustin & Radicevic (2018)**, *Exact bosonization in two spatial dimensions and a new class of lattice gauge theories*, Ann. Phys. 393, 234 — Exact 2D bosonization QCA for Track T4.
- [ ] **Haah (2021/2023) & Shirley (2022)** — 3D Clifford QCAs disentangling Walker-Wang models for Track T5.
- [ ] **Wei, Wu, Li, Zhang & Xiang (2016) / Wei (2018)** — Semigroup & Majorana approach to sign-problem-free QMC for Track T4.
