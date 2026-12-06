## Summary

Describe what changed and why.

## Scope

- [ ] Manuscript (`paper/main.tex`, `paper/SM.tex`, `paper/references.bib`)
- [ ] Synchronized exports (`paper/main.md`, `paper/main.html`, `paper/figures/`)
- [ ] QMC solvers, exact diagonalization, or pytest suite (`code/`)
- [ ] Lean 4 formalization (`lean/TYSignFree/`) and axiom audit (`verification/`)

## Checklist

- [ ] `python scripts/export_paper.py --check` passes with exit code 0.
- [ ] `pdflatex` + `bibtex` compiles `paper/main.tex` cleanly with zero errors or undefined references.
- [ ] `uv run pytest` passes in `code/`.
- [ ] `lake build` and `lake env lean TYSignFree/VerifyAxioms.lean` pass in `lean/` with zero warnings or custom axioms.
