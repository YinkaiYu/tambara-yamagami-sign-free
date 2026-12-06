# STATE.md — Current Research Context

> **Last updated**: 2026-12-07
> **Stage**: Full-space & projected QMC, 69 Lean 4 theorems, PRL manuscript + 39-pp SM, bilingual HTML reader, and 6-track Round 8 review converged

---

## 1. Research Objective
Discover and rigorously construct **efficiently computable QCAs or locality-preserving transformations beyond finite-depth local unitary circuits (FDLUs)** that eliminate the QMC/SSE sign problem in **perturbed, non-integrable topological and Levin-Wen string-net models** beyond Shackleton's Twisted Quantum Double (TQD) framework, and benchmark unbiased SSE simulations against exact diagonalization (ED).

---

## 2. Established Results (Verified 2026-12-07)

1. **Exact Positive SSE for All Tambara–Yamagami String-Nets $\mathrm{TY}(A,\chi,\epsilon)$ ([`notes/01_tambara_yamagami_positive_sse.md`](notes/01_tambara_yamagami_positive_sse.md))**:
   - Strictly beyond finite-group TQDs whenever $|A|$ is non-square (e.g., Doubled Ising $d_\sigma = \sqrt{2}$, complex $\mathrm{TY}(\mathbb{Z}_3,\chi,+1)$ with $d_\sigma = \sqrt{3}$), and free of Shackleton's flux-freeze assumption at finite $K_v$ and finite $T$.
   - Proved positive SSE weights across all vertex defect sectors $q$, face characters $\eta$, and both Frobenius–Schur indicators $\epsilon = \pm 1$, with all-faces global trace $\operatorname{Tr}(W) = +|A|$ in all 4 spatial winding sectors (Eq. (4) in `paper/main.tex`), exact $d$-independence of bulk projected criticality + finite-size winding reweighting identity Eq. (5), and polynomial $O(d^2 N)$ fiber evaluation.
   - **Verified & Benchmarked (including 178 overnight HPC runs)**: Microscopic $\mathrm{TY}(\mathbb{Z}_3,+1)$ ($4^{12}$ states, $\le 2.59\sigma$) and $2\times 2$ Ising ED vs. SSE ($531{,}441$ states, $\le 2.86\sigma$, $p_{\mathrm{adm}}=0.01855(6)$ vs. ED $0.01849$), full-space PT-SSE up to $L=4$ ($d=3$, $4^{48}$ states) and $L=6$ ($d=2$, $3^{108}\approx 3.38\times 10^{51}$ states, $T_{\mathrm{def}}/J=0.477$), $h>0$ condensation $L=6\text{--}24$ ($204$ FM runs: $h_{c,+}/J=0.104843(17)$ vs. $0.104842(16)$), $h<0$ frustrated XY $L=6\text{--}30$ ($251$ XY runs: $h_{c,-}/J=-0.30312(30)$, $\nu_{\mathrm{XY}}=0.691(22)$), $80/96$ resolved winding reweighting pairs ($\le 2.82\sigma$), and $L=9$ central-phase plateau $0.6674(15)\approx 2/3 \to 0.5997(20)\approx 3/5$.
   - **Machine-Checked Formalization**: $69$ core algebraic/cohomology/no-go theorems verified in Lean 4 with zero custom axioms (`lean/TYSignFree`, `verification/axioms.txt` exact match).
2. **Global Torus Holonomy Obstruction in TQDs & Morita-Circuit Extension ([`notes/02_beyond_fdlu_framework_and_boundaries.md`](notes/02_beyond_fdlu_framework_and_boundaries.md))**:
   - Proved the **Global Torus Holonomy Theorem**: $\Phi_\omega(a,b,c) = +1\;\forall(a,b,c) \iff \mathrm{GSD}(\mathcal{D}^\omega(G),T^2) = \mathrm{GSD}(\mathcal{D}(G),T^2)$. Audited exhaustively across all 167 classes of $\mathbb{Z}_2,\mathbb{Z}_3,\mathbb{Z}_4,S_3,D_4,Q_8,\mathbb{Z}_2^3$; all 64 Type-III classes of $\mathbb{Z}_2^3$ break unprojected finite-$T$ vertex-basis positivity on $T^2$ at $E_0+1$ across 42 spatial sectors ($168/512$ triples).
   - Composing Lootens et al.'s depth-3 Morita FDLU with Shackleton's $\tilde{U}$ cures non-Abelian group-theoretical models ($\mathrm{Rep}(S_3)$, twisted $\mathcal{C}(S_3,\omega_{(0,1)},\mathbb{Z}_2,1)$) along flux-preserving lines at $O(1)$ mapping cost.
3. **Doubled Fibonacci No-Go & Computational-Cost Wall ([`notes/02_beyond_fdlu_framework_and_boundaries.md`](notes/02_beyond_fdlu_framework_and_boundaries.md))**:
   - Independently verified native negative 3-step walks ($-\varphi^{-6}/\mathcal{D}^6$ on ordinary hexagons; $-\varphi^{-4}/\mathcal{D}^6$ on $2\times 2$ tori) ruling out diagonal phase unitaries and constraint-preserving product edge rotations. Explicitly quantified the exponential $\Theta(\varphi^{2L})$ strip fiber scaling and quadratic $L_k^2$ fusion-tree widths behind Wei's 2026-12-06 computational-cost obstruction.
4. **3D Full-Space Non-FDLU Clifford QCA $\tilde{\alpha}_{3F}$ ([`notes/03_3d_clifford_qca_sse.md`](notes/03_3d_clifford_qca_sse.md))**:
   - Escapes Freedman–Hastings in 3D via an explicit involutionary Clifford QCA ($\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$) mapping perturbed 3F Walker–Wang ($\mathrm{GSD}=1$) and coupled twisted $\mathbb{Z}_2$ topological order ($\mathrm{GSD}=8\to 1$) to stoquastic 3D models with $O(1)$ observable mapping.
   - Verified isospectrality against 12-qubit full ED ($\max|\Delta E| = 2.70\times 10^{-13}$), ED vs. SSE ($\le 0.77\sigma$), and $L=4..10$ (up to $6{,}000$ qubits) C++14 PT-SSE with $\langle\mathrm{sign}\rangle \equiv 1$ in both pure-gauge ($\lambda_{1,c} = 1.000$) and non-integrable coupled ($\lambda_{1,c} \approx 0.80$) regimes. Contrasted with fermionic-point-charge `FcBl`, where point-charge statistics forbid full-algebra QCA maps onto bosonic TC.

---

## 3. Open Questions

1. Does Doubled Fibonacci (or more general non-Abelian non-TY categories such as $\mathrm{SU}(2)_3$) admit a *classical polynomial-time* non-diagonal trace reduction on any non-trivial perturbation family, or is #P-hardness of the $6j$-weighted loop sum an intrinsic barrier at non-integral $q$-deformations?
2. For coupled 3D beyond-FDLU Clifford QCA phases, can non-Pauli / higher-dimensional non-FDLU Clifford QCAs yield direct gauge-matter critical universality beyond first-order confinement jumps, and what are the general FDLU bounds on closed $T^3$?
3. Extending [`notes/01`](notes/01_tambara_yamagami_positive_sse.md): which physical observables and perturbations mixing $A$-charges or breaking $\mathbb{Z}_2$ grade symmetry remain efficiently accessible in $\mathrm{TY}(A,\chi,\epsilon)$?

---

## 4. Remote HPC Compute Resources

- **Access**: `ssh iopcas` (Slurm scheduler)
- **Available Partitions**: `node6348`, `fat6348`
- **Remote Workspace**: `/home/zxli_1/yyk2026/2612_Levin-Wen` (keep clean and self-contained; configure environment there)
- **Strict Job Rules**:
  - Every Slurm job name **must** start with `yyk_` (e.g., `yyk_ty_afm`).
  - **Only** inspect, modify, or cancel jobs starting with `yyk_`; never touch any other jobs running under this shared account.
  - Always check idle nodes/cores (`sinfo`, `squeue`) and plan resource allocation before submitting jobs.

---

## 5. File Map

- [`archive/`](archive/) — Original Xu–Wei PDF, ChatGPT legacy PDF, [`2026-12-06_Wei_update.md`](archive/2026-12-06_Wei_update.md), [`AUDIT_ChatGPT_note.md`](archive/AUDIT_ChatGPT_note.md).
- [`literature/`](literature/) — Verified [`bibliography.bib`](literature/bibliography.bib), [`Shackleton_2026_TQD_SPF.md`](literature/Shackleton_2026_TQD_SPF.md), [`SmithGolanRingel_2020_IntrinsicSign.md`](literature/SmithGolanRingel_2020_IntrinsicSign.md) *(PDFs in gitignored `literature/cache/`)*.
- [`notes/00_problem_and_landscape.md`](notes/00_problem_and_landscape.md) — Objective baseline and definitions.
- [`notes/01_tambara_yamagami_positive_sse.md`](notes/01_tambara_yamagami_positive_sse.md) — General $\mathrm{TY}(A,\chi,\epsilon)$ positive SSE proof, cluster algorithm, and Ising benchmarks.
- [`notes/02_beyond_fdlu_framework_and_boundaries.md`](notes/02_beyond_fdlu_framework_and_boundaries.md) — Five-regime framework, Global Torus Holonomy Theorem, Morita+$\tilde{U}$ duality, and Fibonacci cost wall.
- [`notes/03_3d_clifford_qca_sse.md`](notes/03_3d_clifford_qca_sse.md) — 3D $\tilde{\alpha}_{3F}$ Clifford QCA, ED/SSE benchmarks up to $6{,}000$ qubits, and `FcBl` scope contrast.
- [`code/`](code/) — Python/C++17 implementations, summary & overnight datasets, figures, and `pytest` suite (`uv run pytest`: 92 passed across `code/ising_ty/`, `code/qca3d/`, `code/tqd_holonomy/`, `code/ty_hpc/`, and `code/tests/`).
- [`paper/`](paper/) — PRL manuscript (`main.tex`), 39-pp compiled PDF (`main.pdf`), Chinese source (`main_zh.tex`, `SM_zh_part{1,2}.tex`), minimalist bilingual interactive HTML/MD reader (`main.html`, `main.md`), and publication figures (`paper/figures/`).
- [`lean/`](lean/) & [`verification/`](verification/) — Standalone Lean 4 formalization (`TYSignFree`), indexed theorem list (`paper-theorems.json`), and kernel axiom whitelist (`axioms.txt`).
- [`TODO.md`](TODO.md) — Local standing user principles & audit-gated issue checklist (excluded from `public-release`).
