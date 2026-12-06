# Changelog

All notable releases of this repository are documented in this file.

## [1.0.0] - 2026-12-06

### Added
- **Unified PRL Manuscript & Supplemental Material (`paper/main.tex`, `paper/SM.tex`, `paper/main.pdf`)**: Complete derivation of the $O(d^2 N)$-computable partial-trace stochastic series expansion for arbitrary Tambara–Yamagami string-nets $\mathrm{TY}(A,\chi,\epsilon)$, nonsquare dimension separation beyond twisted quantum doubles, Global Torus Holonomy Theorem ($167$-class audit and exhaustive $\mathbb{Z}_2^3$ Type-III classification), and Fibonacci obstruction analysis.
- **C++17 Cluster & Worm SSE Solvers (`code/ty_hpc/`)**: Arbitrary-$d$ projected continuous-time SSE (`ty_projected_sse.cpp`, including non-freezing triangular-lattice cluster moves for frustrated $h<0$) and full-$(d+1)^E$ SSE (`ty_fullspace_sse.cpp` with joint vertex-edge worm moves), cross-checked against exact diagonalization (`code/tests/`).
- **Standalone Lean 4.20.0 Formalization (`lean/TYSignFree/`)**: 69 machine-checked public theorems with zero custom axioms (`verification/axioms.txt`, `verification/paper-theorems.json`).
- **Bilingual Mobile-First Web Reader (`paper/main.html`, `paper/main.md`, `scripts/export_paper.py`, `scripts/paper_zh.py`)**: Responsive EN / 中文 KaTeX reader with interactive figure lightbox, collapsible mobile TOC, dark/light theme, and automated GitHub Pages deployment to `https://www.yykspace.com/tambara-yamagami-sign-free/`.
