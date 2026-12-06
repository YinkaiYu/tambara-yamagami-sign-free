<div align="center">

# Tambara–Yamagami String-Nets Are Sign Problem-Free

**Shen-Hao Xu** ([ORCID](https://orcid.org/0009-0009-7186-9321)) · **Yin-Kai Yu**\* ([ORCID](https://orcid.org/0009-0006-2589-2772) · `yuyinkai@iphy.ac.cn`) · **Zhong-Chao Wei**† ([ORCID](https://orcid.org/0000-0002-1708-4306) · `zcwei@thp.uni-koeln.de`)

[![Online Reader](https://img.shields.io/badge/Online%20Reader-EN%20%2F%20%E4%B8%AD%E6%96%87-2e3092?style=flat-square)](https://www.yykspace.com/tambara-yamagami-sign-free/)
[![Lean 4](https://img.shields.io/badge/Lean%204-69%20Theorems%20%7C%200%20Custom%20Axioms-1f7a8c?style=flat-square)](lean/TYSignFree/VerifyAxioms.lean)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue?style=flat-square)](LICENSE)

</div>

<p align="center">
  <img src="paper/figures/fig1_schematic.png" alt="Partial-trace QMC mechanism, model scope, and projected phase diagram of Tambara–Yamagami string-nets" width="100%" />
</p>

## Read the Paper

| Format | Scope | Access |
| :--- | :--- | :--- |
| **Interactive Bilingual Web Reader** | Full Main Text & Supplemental Material, KaTeX, EN / 中文, Light / Dark, SVG zoom | [**www.yykspace.com/tambara-yamagami-sign-free**](https://www.yykspace.com/tambara-yamagami-sign-free/) |
| **Compiled LaTeX PDF** | 3-figure PRL Main Text + Supplemental Material (with `Fig. S1`) | [`paper/main.pdf`](paper/main.pdf) |
| **Static Markdown Export** | Clean math-rendered Markdown with SVG figures & bibliography | [`paper/main.md`](paper/main.md) |
| **Source Manuscript** | REVTeX 4-2 LaTeX (`main.tex`, `SM.tex`, `references.bib`) | [`paper/main.tex`](paper/main.tex) |

---

## Core Results

1. **Overcoming the 2D Full-Space QCA No-Go Wall (`SM Sec. II.D` & `Sec. III.D`)**:
   - Topological local indistinguishability (`Bravyi–Hastings–Michalakis`) forbids bounded-spread full-space diagonalizers on degenerate tori, while `Freedman–Hastings` collapses unconstrained 2D bosonic QCAs to $\mathrm{FDLU} \times \text{shift}$.
   - Rather than seeking a local stoquastic basis rotation, **partial-trace QMC** retains only a binary edge grade $x_e \in \{0,1\}$ (Abelian string $a \in A$ vs. noninvertible defect $\sigma$) across the full $(d+1)^E$ edge space and analytically traces out unseen Abelian labels within conserved $(q, \eta)$ sectors.

2. **Exact Positive Worldline Theorem (`Theorem 1`, `Eqs. (2)–(4)`)**:
   - Across **all** Tambara–Yamagami string-nets $\mathrm{TY}(A,\chi,\epsilon)$ ($d = |A|$, $d_\sigma = \sqrt{d}$, both Frobenius–Schur indicators $\epsilon = \pm 1$) at arbitrary temperature $\beta \ge 0$ and finite vertex-defect penalty $K_v \in \mathbb{R}$, every closed history reduces to either an $O(d^2 N)$-evaluated even fiber dimension $m(x_0,\eta,q) \ge 0$ or the all-faces odd torus trace:
     $$\operatorname{Tr}_{\mathcal{H}_{x_0,1,1}}(W) = +d \qquad \forall\, w \in H_1(T^2, \mathbb{Z}_2).$$
   - Holds identically across all four $\mathbb{Z}_2$ winding sectors via $2g_w - m_w = +d$, despite $d(d-1)/2$ microscopic $-1$ eigenvalues in the $w=0$ flip word $W$.

3. **Full-Space Defect Dominance & Exact Winding Reweighting (`Figs. 2–3`, `Eq. (5)`)**:
   - Validated against exact diagonalization on $2\times 2$ Doubled Ising ($3^{12} = 531{,}441$ states, $98.15\%$ of thermal weight carried by configurations with $\ge 1$ vertex defect at the benchmark point) and irrational-dimension $\mathrm{TY}(\mathbb{Z}_3,+1)$ ($4^{12} = 16{,}777{,}216$ states), and simulated in full space up to $3^{108} \approx 3.38 \times 10^{51}$ states ($L=6, d=2$) and $4^{48} \approx 7.92 \times 10^{28}$ states ($L=4, d=3$).
   - In the projected all-active sector, $(q,\eta)=(1,1)$ locks the eight spacetime twist weights to $(d,1,1,1,1,1,1,1)$, implying compatible $d$-independent $(2+1)$D Ising condensation ($L=6\text{--}24$: $h_{c,+}/J = 0.104843(17)$ for $d=2$ vs. $0.104842(16)$ for $d=3$), frustrated $(2+1)$D XY transitions ($L=6\text{--}30$: $h_{c,-}/J = -0.30312(30)$, $\nu_{\mathrm{XY}} = 0.691(22)$), exact finite-size winding reweighting (`Eq. (5)`, verified within $2.82\sigma$ across $80$ resolved pairs out of $96$ total), and central-phase plateaus $P_d(w\neq 0) = 6/(d+7)$ ($2/3$ for $d=2$ vs. $3/5$ for $d=3$).

4. **Structural Boundaries (`SM Secs. V–VI`, `Fig. S1`)**:
   - **Global Torus Holonomy Theorem**: Exhaustive audit of $167$ cohomology classes in $H^3(G, U(1))$ identifies all $64$ $\mathbb{Z}_2^3$ Type-III classes breaking unprojected torus positivity at $E_0 + 1$, while depth-3 Morita circuits + $\tilde{U}$ cover rank-$\le 2$ regular lines.
   - **Doubled Fibonacci Cost Wall**: Explicit native negative three-step walks plus $O((1+\sqrt{2})^L)$ non-Clifford operator branching under sequential $F$-moves.

---

## Machine-Verified Lean 4 Backbone

All core algebraic identities are formalized in standalone Lean 4 (`Lean 4.20.0`, `Lake 5.0.0`, zero `sorry`, zero custom axioms—see [`lean/TYSignFree/VerifyAxioms.lean`](lean/TYSignFree/VerifyAxioms.lean) and [`verification/axioms.txt`](verification/axioms.txt)):

| Module | Formalized Content |
| :--- | :--- |
| [`Algebra.lean`](lean/TYSignFree/Algebra.lean) | Commutative phase-group algebra & `phase` equivalence tactics |
| [`Walk.lean`](lean/TYSignFree/Walk.lean) | Edge transition graphs & closed-walk rephasing invariance |
| [`NoGoAndHen.lean`](lean/TYSignFree/NoGoAndHen.lean) | Hen's geometric-phase criterion & $T^2$ local-indistinguishability no-go (`TY.diagonalization_no_go`) |
| [`FlipWord.lean`](lean/TYSignFree/FlipWord.lean) | Commuting active involutions & connected honeycomb even/all-odd parity dichotomy |
| [`TambaraYamagami.lean`](lean/TYSignFree/TambaraYamagami.lean) | Native 4-step signs, universal $+d$ torus trace `TY.SSE.all_faces_trace`, permutation basis & $\sqrt{d}$ separation |
| [`Cochains.lean`](lean/TYSignFree/Cochains.lean) | 3-cocycle slant identity, cohomology invariance & projective regularity |
| [`Character.lean`](lean/TYSignFree/Character.lean) | Finite-group shift permutations & character orthogonality |
| [`TorusHolonomy.lean`](lean/TYSignFree/TorusHolonomy.lean) | Sharp Global Torus Holonomy Theorem & GSD comparison |
| [`TypeIII.lean`](lean/TYSignFree/TypeIII.lean) | Exhaustive kernel-verified $\mathbb{Z}_2^3$ Type-III witness & $168/512$ anomalous triple count |

---

## Quick Start & Reproduction

```bash
# 1. Verify Python/C++ simulation tests
cd code && OPENBLAS_NUM_THREADS=1 uv run pytest

# 2. Verify Lean 4 formalization & exact standard-axiom footprint (Linux / WSL)
bash scripts/check.sh > /tmp/axioms_out.txt && diff -u verification/axioms.txt /tmp/axioms_out.txt

# 3. Verify bilingual web reader synchronization (pure Python 3.12 stdlib)
python scripts/export_paper.py --check

# 4. Run manuscript, figure scale & deterministic data audit
python scripts/audit_manuscript.py
```

---

## Repository Structure

```text
.
├── .github/workflows/    # CI: Lean 4 build & axiom diff, LaTeX PDF + sync check, GitHub Pages deploy
├── code/                 # C++17 QMC solvers (cluster & full-space), ED checks, cohomology audits, pytest suite
├── lean/                 # Standalone Lean 4 formalization (TYSignFree) verified against axioms.txt
├── paper/                # PRL manuscript (main.tex, SM.tex, references.bib, main.pdf, main.html, main.md, figures/)
├── scripts/              # export_paper.py, paper_zh.py, audit_manuscript.py, check.sh
└── verification/         # Reference Lean 4 standard-axiom golden log (axioms.txt)
```

---

## Citation

```bibtex
@article{XuYuWei2026TambaraYamagami,
  author  = {Xu, Shen-Hao and Yu, Yin-Kai and Wei, Zhong-Chao},
  title   = {Tambara--Yamagami String-Nets Are Sign Problem-Free},
  year    = {2026},
  url     = {https://github.com/YinkaiYu/tambara-yamagami-sign-free}
}
```
