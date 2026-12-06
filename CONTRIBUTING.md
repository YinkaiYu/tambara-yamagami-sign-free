# Contributing Guide

Contributions to the manuscript, synchronized bilingual web reader, C++17 cluster/worm SSE solvers, and Lean 4 formalization are welcome.

## Repository Structure

- **Manuscript (`paper/`):** [paper/main.tex](paper/main.tex) and [paper/SM.tex](paper/SM.tex) form the authoritative unified manuscript, backed by [paper/references.bib](paper/references.bib) and [paper/figures/](paper/figures/).
- **Synchronized Web & Markdown Readers:** [scripts/export_paper.py](scripts/export_paper.py) and [scripts/paper_zh.py](scripts/paper_zh.py) deterministically generate [paper/main.md](paper/main.md) and the bilingual (English / 中文) KaTeX reader [paper/main.html](paper/main.html).
- **Quantum Monte Carlo & Audits (`code/`):** Standalone C++17 continuous-time SSE solvers (`code/ty_hpc/`) and exact-diagonalization / cohomology / Fibonacci scaling tests (`code/tests/`).
- **Lean 4 Formalization (`lean/`):** Dependency-free Lean 4.20.0 proof suite verifying 69 core theorems using only standard kernel axioms ([verification/axioms.txt](verification/axioms.txt)).

## Editorial & Verification Standards

1. **Self-contained physics derivations:** Every claim in `paper/main.tex` and `paper/SM.tex` must stand on complete analytical reasoning on paper without relying on external proof assistants.
2. **Verified bibliography:** Every BibTeX entry in `paper/references.bib` must be verified against publisher or arXiv records before committing.
3. **Synchronized deliverables:** Whenever `paper/main.tex`, `paper/SM.tex`, `paper/references.bib`, or figures change, recompile `paper/main.pdf`, regenerate `paper/main.md` and `paper/main.html`, and verify `python scripts/export_paper.py --check`.

## Local Checks Before Submitting a Pull Request

1. Compile the unified manuscript inside `paper/`:

   ```sh
   pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
   ```

2. Regenerate and verify the bilingual HTML and Markdown editions:

   ```sh
   python scripts/export_paper.py
   python scripts/export_paper.py --check
   ```

3. Run the Python & C++17 verification suite inside `code/`:

   ```sh
   OPENBLAS_NUM_THREADS=1 uv run pytest
   ```

4. Run the Lean 4 verification build inside `lean/`:

   ```sh
   bash scripts/check.sh
   ```
