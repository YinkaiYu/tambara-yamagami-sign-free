# Tambara–Yamagami String-Nets Are Sign Problem-Free

**Tambara–Yamagami 弦网是无符号问题的**

**Authors:** Shen-Hao Xu, Yin-Kai Yu (`yuyinkai@iphy.ac.cn`), and Zhong-Chao Wei (`zcwei@thp.uni-koeln.de`)
**作者：** 徐绅毫、余荫铠（通讯作者）、魏忠超（共同通讯作者）

**Links:** [Compiled PDF](main.pdf) · [BibTeX](references.bib) · [Online Reader](https://www.yykspace.com/tambara-yamagami-sign-free/)

## Abstract

Non-Abelian topological phases resist unbiased quantum Monte Carlo because string-rewiring phases create signs and irrational dimensions lie outside finite-group gauge theories. We solve the infinite Tambara–Yamagami family, spanning Doubled Ising and $\sqrt{3}$ parafermion-like phases, for real potentials tracking Abelian vs defect bonds by tracing out internal Abelian labels. Closed histories give nonnegative weights at any temperature and finite vertex energy, with group-order-independent bulk criticality and exact winding reweighting upon defect projection.

### 中文摘要

非阿贝尔拓扑物态在无偏量子蒙特卡洛模拟中长期面临符号问题，弦重连相位会产生干涉负号，无理量子维数又超出了有限群规范理论的范畴。本文针对整类无穷 Tambara–Yamagami 弦网家族（涵盖双伊辛与 $\sqrt{3}$ 类仲费米子物相）以及仅依赖每条边携带阿贝尔弦还是缺陷的实势解决了这一难题，只对这一二值选择抽样并将内部阿贝尔标签解析求迹消去。在所有温度与有限顶点能量下，闭合历史均给出非负权重，并在无缺陷投影扇区给出与阿贝尔群阶无关的体临界行为及精确缠绕重加权关系。

## Contents

- [Introduction](#sec-introduction) / 引言
- [Tambara–Yamagami models and native obstructions](#sec-model) / Tambara–Yamagami 模型与原生符号阻碍
- [Positive worldline expansion and universal $+d$ torus trace](#sec-theorem) / 非负世界线展开与普适 $+d$ 环面迹
- [Full-space benchmarks and finite-$K_v$ thermal crossovers](#sec-benchmarks) / 全空间基准验证与有限 $K_v$ 热力学交叉
- [Exact twist reweighting and projected phase transitions](#sec-transitions) / 精确扭转重加权与投影相变
- [Discussion and outlook](#sec-concluding) / 讨论与展望
- [Acknowledgments](#Acknowledgments) / 致谢
- [Data and code availability](#DataAvailability) / 数据与代码可用性
- **Supplemental Material**
  - [Sec. I. Microscopic $\mathrm{TY}(A,\chi,\epsilon)$ String-Net Hamiltonian and Oriented Plaquette Kernels](#sec-S1)
  - [Sec. II. Native Edge-Basis Sign Obstructions and Local Rotation No-Go Theorems](#sec-S2)
  - [Sec. III. Non-Negative Finite-$T$, Finite-$K_v$ SSE, Fiber Counting, Torus Trace, and FDLU Obstruction](#sec-S3)
  - [Sec. IV. Unbiased QMC Algorithms and Numerical Benchmarks](#sec-S4)
  - [Sec. V. Global Torus Holonomy Theorem, 167-Class Audit, and Morita Extensions](#sec-S5)
  - [Sec. VI. Doubled Fibonacci: Native Sign Obstruction and Branching Cost Wall](#sec-S6)
  - [Sec. VII. Index of Standalone Lean 4 Machine Verification and Physical Inputs](#sec-S7)
- [References](#references)

<a id='sec-introduction'></a>
## Introduction

Non-Abelian topological phases occupy a premier frontier across condensed-matter physics and fault-tolerant quantum computation, hosting emergent excitations whose braiding and non-unit quantum dimensions encode quantum information nonlocally [[1]](#ref-LevinWen2005StringNet). To construct microscopic lattice spin models for these phases, two-dimensional Levin–Wen string-net Hamiltonians generalize Kitaev's Toric Code from simple closed $\mathbb{Z}_2$ electric loops to branching networks of discrete strings on a honeycomb lattice, providing a broad framework for doubled (zero chiral central charge) topological orders. At their solvable fixed points, commuting projectors freeze excitations and yield exact partition functions. Once interactions and thermal fluctuations together melt topological order or drive defect proliferation, anyon condensation, and geometric frustration, analytical solvability breaks down and unbiased, numerically exact quantum Monte Carlo (QMC) becomes indispensable [[2]](#ref-Sandvik1999SSE), [[3]](#ref-Wei2024Semigroup). Precisely the local string-rewiring amplitudes that produce non-Abelian statistics generate negative and complex phases that bar conventional worldline sampling [[4]](#ref-Hen2021GeometricPhases).
Resolving this sign problem has grown into a deep theoretical puzzle. A natural hope is that a locality-preserving unitary circuit or quantum cellular automaton (QCA) could map a perturbed string-net Hamiltonian onto a sign-free classical or local basis. Because local measurements cannot distinguish degenerate topological ground states on a large torus, no unitary keeping local operators within a fixed radius can diagonalize the model in a product basis [[5]](#ref-BravyiHastingsMichalakis2010TQO), [[6]](#ref-FreedmanHastings2020QCA), while anyon statistics further constrain when finite-depth local unitary circuits (FDLUs) can remove signs [[7]](#ref-SmithGolanRingel2020Intrinsic), [[8]](#ref-SeoYouKimCho2025GaussSum) (Supplemental Material, Sec. [II.D](#sec-S2_qca_nogo)). Recent nonlocal gauge dualities handle finite-group twisted quantum doubles with conserved magnetic flux, including a Double Semion benchmark with finite-energy Gauss-law defects [[9]](#ref-HuWanWu2013TQD), [[10]](#ref-Shackleton2026TQD), yet their anyons carry strictly integer quantum dimensions [[11]](#ref-Ostrik2003ModuleCategories), leaving irrational dimensions outside their scope and a full-vertex-defect thermal trace map unestablished for general Tambara–Yamagami models [Fig. [1](#fig-1)(b)]. Whether an unbiased algorithm can access finite-temperature excitations and irrational quantum dimensions across the complete Hilbert space has therefore remained a central open question.
Here we answer that question affirmatively by establishing partial-trace QMC across an entire canonical infinite class of non-Abelian topological phases, the Tambara–Yamagami family of string-net models [[12]](#ref-TambaraYamagami1998SelfDual) [Fig. [1](#fig-1)(a)]. Far from being an isolated toy construction, Tambara–Yamagami classifies the universal way to extend any finite Abelian lattice loop model—the direct generalization of the $\mathbb{Z}_2$ Toric Code—by coupling its Abelian strings to a single non-Abelian Kramers–Wannier duality defect. Physically, this infinite family spans cornerstone non-Abelian phases across condensed-matter physics and topological quantum computation, from Doubled Ising and Majorana twist defects ($\sqrt{2}$), doubled $\mathrm{SU}(2)_2$, and electric-magnetic duals of finite-group gauge theories such as $D_4$ ($\mathrm{Rep}(D_4)$) to parafermion-like phases with irrational quantum dimensions ($\sqrt{3}$) outside finite-group gauge theories. Much like auxiliary-field QMC integrates out fermion modes to leave positive determinants, our criterion requires no restrictive tuning and applies across arbitrary finite Abelian group $A$, arbitrary temperature, finite vertex gaps, spatially inhomogeneous or disordered plaquette couplings, and any real interaction tracking only whether each bond is Abelian or non-Abelian. By sampling that binary choice and summing out all unseen Abelian labels inside conserved symmetry blocks, negative plaquette signs cancel identically via polynomial integer counting with zero determinants, whose algebraic positivity and torus-trace backbone is machine-checked by sixty-nine Lean 4 theorems with zero custom axioms.
Crucially, this exact formulation unlocks physical discoveries beyond fixed-point benchmarks across an entire family whose flagship Doubled Ising member previously lacked unbiased full-space simulations at finite temperature. Full-space simulations demonstrate why retaining finite-temperature vertex defects is essential for assessing thermal stability in topological quantum memories, showing that strict vertex projection misses over $98\%$ of the thermal partition weight at a representative Doubled Ising point and revealing a tunable two-scale melting crossover. At low temperatures in the defect-free sector, the universal torus trace forces distinct non-Abelian orders to share identical bulk critical behavior across both anyon condensation and geometric frustration, while cleanly separating them through an exact finite-size topological winding reweighting law [Eq. ([5](#eq-5)) and Fig. [3](#fig-3)(d)] whose central topological-liquid plateau jumps sharply from $2/3$ to $3/5$.

<a id='fig-1'></a>

![Figure 1](figures/fig1_schematic.svg)

**FIG. 1.** **Partial-trace mechanism, model scope, and projected phase diagram of $\mathrm{TY}(A,\chi,\epsilon)$.**
 **a**, Tracking only binary bond indicators $x_e\in\{0,1\}$ (Abelian $a\in A$ vs defect $\sigma$) while tracing out internal Abelian labels ($\Tr_A$) yields nonnegative full-space weights $\mathcal{M}\ge 0$ under defect-loop flips $T_p$, reducing to the $O(d^2 N)$ block count $m(x_0,\eta,q)$ for even flips and torus trace $\Tr(W)=+d$ for all-odd flips, and mapping onto dual triangular Ising spins in the defect-free sector ($q=\eta=1$).
 **b**, Scope comparison contrasting finite-group twisted quantum doubles (TQDs, integer anyon dimensions) and locally sign-free $\mathcal{D}(G)$ gauge phases [including Abelian $\mathcal{D}(\mathbb{Z}_3)$ and non-Abelian $\mathcal{D}(S_3)$ outside $\mathrm{TY}$] with finite-$K_v,T$ partial-trace $\mathrm{TY}(A,\chi,\epsilon)$, which reaches irrational $\sqrt{d}$ ($d=2,3$) and meets TQDs at the square-$d$ string-net inputs $\mathrm{Rep}(D_4)$ and $\mathrm{Rep}(H_8)$. Here $\mathrm{Rep}(D_4)$ shares the exact same doubled bulk topological phase as the pure Type-III twisted $\mathbb{Z}_2^3$ gauge model, whose microscopic gauge representation suffers negative thermal histories on a torus, while Doubled Fibonacci lies outside both families (Supplemental Material, Secs. [V](#sec-S5)–[VI](#sec-S6)).
 **c**, Defect-free ($q=\eta=1$) phase diagram vs $\sigma$-tension $h/J$ ($L=12, d=2$, trivial boundary sector $w=t=0$), plotting rescaled three-sublattice clock ($3\langle|m_K|^2\rangle$, reaching $0.747$ at $h/J=-0.6$) and ferromagnetic Ising ($\langle m_{\mathrm{FM}}^2\rangle$) order parameters across $(2+1)$D XY criticality at $h_{c,-}/J=-0.30312(30)$ into $\sqrt{3}\times\sqrt{3}$-ordered $\mathcal{D}(A)$, the central $\mathcal{Z}(\mathrm{TY})$ topological liquid, and condensation at $h_{c,+}/J=0.104843(17)$. Bottom labels list torus degeneracies $(4),(9),(15)$ for $d=2,3$ (tripled to $12,27$ by broken clock translations modulo spin flip).


<a id='sec-model'></a>
## Tambara–Yamagami models and native obstructions

In Kitaev's Toric Code ($\mathbb{Z}_2$ lattice gauge theory), each lattice bond either stays empty or carries an electric loop, vertex projectors enforce closed loops via Gauss's law, and plaquette operators fluctuate loops into a topological spin liquid. To host non-Abelian excitations on a lattice, Levin–Wen string-net models generalize this construction by allowing each honeycomb bond to carry one of finitely many discrete string types that can branch and merge at trivalent vertices [[1]](#ref-LevinWen2005StringNet). Vertex projectors enforce allowed branching rules, while plaquette flips rewire local four-string junctions using self-consistent unitary amplitudes ($F$-symbols, directly analogous to Wigner $6j$-symbols in angular-momentum recoupling) so different planar redrawings of a network give the same quantum state. Together, these string types, branching rules, and consistent rewiring weights form a fusion category, and its lattice ground state realizes a doubled topological phase $\mathcal{Z}$ (Supplemental Material, Sec. [I.A](#sec-S1_primer)).
Within this framework, the Tambara–Yamagami family $\mathrm{TY}(A,\chi,\epsilon)$ starts from any finite Abelian loop group $A$ of order $d=|A|$ (vacuum $0$, like $\mathbb{Z}_2$ or $\mathbb{Z}_3$ gauge fluxes) and introduces a single non-Abelian Kramers–Wannier duality defect string $\sigma$ [[12]](#ref-TambaraYamagami1998SelfDual), [[13]](#ref-GelakiNaiduNikshych2009Centers). Ordinary Abelian strings combine via group addition ($a\otimes b=a+b$, loop weight or quantum dimension $d_a=1$), whereas the defect $\sigma$ absorbs any Abelian string ($a\otimes\sigma=\sigma\otimes a=\sigma$) and splits in pairs into all Abelian channels ($\sigma\otimes\sigma=\bigoplus_{a\in A} a$). Since the defect count grows asymptotically as $d_\sigma^n$ while preserving squared weight $d_\sigma^2=d$, $\sigma$ carries quantum dimension $d_\sigma=\sqrt{d}$ (irrational whenever $d$ is nonsquare) and total squared dimension $\mathcal{D}^2=2d$. Planar consistency fixes all nontrivial $F$-symbols through a phase factor $\chi$ exchanged across $\sigma$ and a bending sign $\epsilon=\pm 1$ for $\sigma$ worldlines (explicit matrices in Supplemental Material, Sec. [I](#sec-S1)). Examples include Doubled Ising ($\mathbb{Z}_2,+1$), doubled $\mathrm{SU}(2)_2$ ($\mathbb{Z}_2,-1$), and the $\mathbb{Z}_3$ family carrying $d_\sigma=\sqrt{3}$. Whenever $d$ is nonsquare ($d=2,3,\dots$), irrational anyon dimensions exclude finite-group twisted doubles [[13]](#ref-GelakiNaiduNikshych2009Centers), [[11]](#ref-Ostrik2003ModuleCategories), while the anyon-spin test for removing signs via shallow circuits extends to non-Abelian orders under a wave-function-overlap conjecture [[7]](#ref-SmithGolanRingel2020Intrinsic) (Supplemental Material, Sec. [II.D](#sec-S2_qca_nogo)).
We place $\mathrm{TY}(A,\chi,\epsilon)$ on a connected periodic honeycomb torus of $N$ unit cells, where every oriented bond carries all $d+1$ discrete string states in an unconstrained tensor-product Hilbert space [[1]](#ref-LevinWen2005StringNet), [[14]](#ref-HahnWolf2020GeneralizedSN). At each vertex $v$, the diagonal projector $Q_v$ checks whether the three incoming strings obey the fusion branching rules. At each hexagon $p$, the operator $B_p^s$ inserts a loop of string type $s$ inside $p$ whenever all six corner vertices satisfy $Q_v=1$ before and after the move. Tracking only whether each bond holds an Abelian string ($x_e=0$) or the defect $\sigma$ ($x_e=1$), the perturbed full-space Hamiltonian reads

<a id='eq-1'></a>

$$
H = -\sum_v K_v Q_v - \sum_p J_p B_p + V(x), \tag{1}
$$

with plaquette operator $B_p=(2d)^{-1}(\sum_{a\in A} B_p^a+\sqrt{d}\,B_p^\sigma)$, couplings $J_p\ge 0$, finite vertex energies $K_v\in\mathbb{R}$, and a binary-grade potential such as the string tension $V(x)=-h\sum_e(-1)^{x_e}$. Since $(-1)^{x_e}=+1$ on Abelian strings and $-1$ on $\sigma$, positive $h$ penalizes $\sigma$ strings and drives condensation into $\mathcal{D}(A)$ for $h/J>h_{c,+}/J$ within the defect-free ground-state sector at uniform $J_p=J>0$ (governing the transition at sufficiently large $K_v$), whereas negative $h$ favors dense $\sigma$ strings and frustrates the projected spins. Because $V(x)$ reads only the binary grades $x_e$, internal Abelian conservation laws and vertex projectors commute with $H$ everywhere across the full Hilbert space.
In the microscopic edge basis, Eq. ([1](#eq-1)) suffers from a severe sign problem whenever the plaquette term is active (Supplemental Material, Sec. [II](#sec-S2)). Fixing noninvertible $\sigma$ strings on the outer legs of a plaquette couples internal Abelian loops through complex $\chi$ phases [[13]](#ref-GelakiNaiduNikshych2009Centers), generating four-step closed loops with negative or complex weights on both isolated hexagons and compact tori. Because diagonal phase redefinitions leave closed-loop products invariant [[4]](#ref-Hen2021GeometricPhases), and every single-edge unitary acting away from at least one active hexagon (or preserving unique spectator completions) as well as every $Q_v$-preserving product rotation retains these negative loops, removing the sign problem requires stepping outside these local-basis transformations.

<a id='sec-theorem'></a>
## Positive worldline expansion and universal $+d$ torus trace

Why does the sign problem vanish once we track only the binary bond grades $x=(x_e)$? Fixing which bonds hold Abelian strings or $\sigma$ defects leaves two conserved local symmetries intact, letting us trace out hidden Abelian labels just as determinant QMC integrates out fermion modes. First, the commuting vertex projectors $Q_v$ have eigenvalues $q_v\in\{0,1\}$ specifying the set $G$ of defect-free hexagons whose six corners obey $q_v=1$. Second, on every $p\in G$, the Abelian loop operators $B_p^a$ commute with $H$ and preserve each grade pattern, splitting the Hilbert space by their local flux eigenvalues $\eta_p(a)$ ($\eta_p=1$ marking zero flux) into conserved symmetry sectors $\bigoplus_x \mathcal{H}_{x,\eta,q}$, whose component at fixed grade $x$ has integer dimension $m(x,\eta,q)=\dim\mathcal{H}_{x,\eta,q}$ while the thermal sampler changes $q$ between histories.
Splitting each plaquette operator into its Abelian projector $P_p=d^{-1}\sum_{a\in A} B_p^a$ and its defect-loop flip $T_p=B_p^\sigma/\sqrt{d}$ makes the imaginary-time weights transparent. By the fusion rule $\sigma\otimes\sigma=\bigoplus_{a\in A}a$, each flip obeys $T_p^2=P_p$ and $T_p^\dagger=T_p$. Nonvanishing flips act only on zero-flux defect-free hexagons $D=\{p\in G:\eta_p=1\}$, where each $T_p$ acts as a commuting involution inverting the six boundary bond grades of hexagon $p$ ($x\mapsto x+\partial p\pmod 2$, where $\partial p$ denotes the six rim bonds) and mapping $\mathcal{H}_{x,\eta,q}$ unitarily onto $\mathcal{H}_{x+\partial p,\eta,q}$. Expanding the partition function $Z=\Tr(\ee^{-\beta H})$ in continuous imaginary time [[2]](#ref-Sandvik1999SSE) over flip rates $\Gamma_p=J_p/2\ge 0$, sector energy constant $C=\sum_v K_v q_v+\sum_{p\in D}\Gamma_p$, and ordered flip sequences $(p_1,\dots,p_n)\in D^n$ yields

<a id='eq-2'></a>

$$
\begin{aligned}
    Z &= \sum_{q,\eta,x_0} \sum_{n\ge 0} \sum_{(p_1,\dots,p_n)\in D^n}
    \left(\prod_{j=1}^n \Gamma_{p_j}\right) \\
    &\quad \times \int_{0<t_1<\dots<t_n<\beta} \dd^n t\,\ee^{\beta C-\int_0^\beta V(x(t))\dd t}
    \,\delta_{x(\beta),x_0}\,\mathcal{M},
\end{aligned} \tag{2}
$$

with block trace $\mathcal{M}=\Tr_{\mathcal{H}_{x_0,\eta,q}}(\prod_{j=1}^n T_{p_j})$.
Because commuting involutions cancel in pairs, the operator product reduces to a parity $k_p\in\{0,1\}$ on each plaquette ($k_p=0$ outside $D$). On a connected honeycomb torus, every bond is shared by two hexagons, so returning to the initial grade pattern $x(\beta)=x_0$ locks neighboring plaquettes to the same flip parity. Every closed worldline history therefore falls into just two global branches,

<a id='eq-3'></a>

$$
\mathcal{M} = \begin{cases}
        m(x_0,\eta,q), & k_p = 0 \;\forall p, \\
        \Tr_{\mathcal{H}_{x_0,1,1}}(W), \quad W = \prod_p T_p, & k_p = 1 \;\forall p.
    \end{cases} \tag{3}
$$


<a id='theorem-1'></a>

> **Theorem 1 (Positive trace SSE).** Every $\mathrm{TY}(A,\chi,\epsilon)$ string-net on a connected honeycomb torus admits a real, nonnegative worldline expansion in Eqs. ([2](#eq-2))–([3](#eq-3)) at arbitrary $\beta\ge 0$, $K_v\in\mathbb{R}$, $J_p\ge 0$, and real binary-grade potential $V(x)$. The even branch equals the integer block dimension $m(x_0,\eta,q)\ge 0$ computable in $O(d^2 N)$ steps, while across all four $\mathbb{Z}_2$ spatial winding sectors $w\in\mathbb{Z}_2^2$ (measuring the parity of $\sigma$ loops wrapping the two torus cycles), the all-faces odd-flip branch ($q_v=\eta_p=1$ everywhere) satisfies
> <a id='eq-4'></a>
> 
> $$
> \Tr_{\mathcal{H}_{x_0,1,1}}(W) = +d \qquad \forall\, w \in \mathbb{Z}_2^2. \tag{4}
> $$

The universal $+d$ torus trace in Eq. ([4](#eq-4)) originates directly from bulk topological degeneracy (Supplemental Material, Sec. [III.C](#sec-S3_traceW)). Because $W^2=I$ on the $m_w$-dimensional block $\mathcal{H}_{x_0,1,1}$, its eigenvalues are $\pm 1$, splitting the trace into $\Tr(W)=g_w-(m_w-g_w)=2g_w-m_w$, where $g_w$ counts $+1$ eigenstates of $W$ and $m_w$ counts the gauge-invariant zero-flux Abelian sectors compatible with $x_0$. At the unperturbed fixed point ($V=0$), $g_w$ reproduces the topological ground-state degeneracy of $\mathcal{Z}(\mathrm{TY})$ in winding sector $w$ [[13]](#ref-GelakiNaiduNikshych2009Centers), giving $g_0=d(d+1)/2$ and $g_{w\neq 0}=d$, whereas gauge-invariant zero-flux Abelian counting yields $m_0=d^2$ and $m_{w\neq 0}=d$. Remarkably, $2g_w-m_w$ simplifies identically to $+d$ in every winding sector, even though the global flip operator $W$ retains $d(d-1)/2$ microscopic $-1$ eigenvalues in the trivial sector.
Away from the defect-free subspace, each even-branch block dimension evaluates deterministically in $O(d^2 N)$ operations by propagating two root variables across a lattice spanning tree with multiplicity bounded by $d^2$ alone (Supplemental Material, Sec. [III.B](#sec-S3_counting)). At the same time, long-range topological correlations between separated string loops prevent any finite-depth local unitary circuit or unconstrained two-dimensional QCA from preparing this symmetry-block basis locally, confirming the genuine beyond-FDLU nature of the representation (Supplemental Material, Secs. [II.D](#sec-S2_qca_nogo) and [III.D](#sec-S3_fdlu)).

<a id='fig-2'></a>

![Figure 2](figures/fig2_fullspace.svg)

**FIG. 2.** **Full-space ED benchmarks ($L=2$) and finite-$K_v$ thermal crossovers up to $3^{108}$ states ($L=4,6$).**
 **a**, **b**, Temperature scans ($T/J=0.4\text{--}2.5$) on the $2\times 2$ torus ($N_p=4$ hexagons) comparing ED (curves) and full-space SSE (open symbols, $\langle\mathrm{sign}\rangle\equiv 1$) across $-E/N_p$, $C_V/N_p$, $\langle B_p\rangle$, and $\langle(-1)^{x_e}\rangle$ for $d=2$ ($K_v=0.75J$, $h=0.12J$) and $d=3$ ($K_v=1.40J$, $h=-0.21J$).
 **c**, **d**, Full-space thermodynamics at $h=0.12J > h_{c,+}$ (Abelian-condensed side, random initial starts) on $L=4$ tori for $d=2$ ($3^{48}$ states, $K_v/J\in\{0.6,1.0,1.6,3.0\}$) and $d=3$ ($4^{48}$ states, $K_v/J=1.0,3.0$, black dashed and slate dash-dotted), plus $L=6$ ($d=2, K_v=1.0J$, $3^{108}$ states, purple stars), showing vertex defects $1-\langle Q_v\rangle$ (all curves) and $1-\langle P_p\rangle$ tracking both vertex defects and flux violations ($L=4, d=2$, dotted) in **c** alongside the $C_V/N_p$ two-scale crossover ($K_v=3.0J$ for $d=2,3$) coalescing as $K_v$ decreases in **d**.


<a id='sec-benchmarks'></a>
## Full-space benchmarks and finite-$K_v$ thermal crossovers

To establish the numerical exactness of partial-trace QMC ($\langle\mathrm{sign}\rangle\equiv 1$), we first benchmark our continuous-time stochastic series expansion (SSE) against exact diagonalization (ED) on the $2\times 2$ torus ($N_p=4$ hexagons) across both $d=2$ Doubled Ising ($3^{12}$ states) and nonsquare $d=3$ $\mathrm{TY}(\mathbb{Z}_3,+1)$ ($4^{12}$ states) [Fig. [2](#fig-2)(a)–(b)]. Across energy, specific heat, plaquette expectations, and string polarization, SSE shows close statistical agreement across all temperature scans alongside high-precision small-cluster and high-order moment checks (Supplemental Material, Secs. [I](#sec-S1) and [IV](#sec-S4)). At a representative finite-temperature Doubled Ising point (Supplemental Material, Table [S7](#tab-S7)), the globally vertex-admissible thermal fraction $p_{\mathrm{adm}}\equiv\langle\prod_v Q_v\rangle$ reaches only $0.01855(6)$ against ED $0.01849$, directly demonstrating that $98.15\%$ of the thermal partition weight resides in vertex-defect configurations missed by $Q_v=1$ projection.
Beyond small clusters accessible to ED, parallel-tempered full-space SSE tracks the thermal proliferation of vertex defects across large $L=4$ and $L=6$ tori containing up to $3^{108}$ states via the crossover temperature $T_{\mathrm{def}}(L)$ where $p_{\mathrm{adm}}=1/2$ (Supplemental Material, Table [S8](#tab-S8)), while local defect densities and specific heat appear in Fig. [2](#fig-2)(c)–(d). At large vertex stiffness ($K_v=3.0J$), the specific heat cleanly separates a low-temperature plaquette scale from a high-temperature vertex-defect Schottky peak across both $d=2$ and $d=3$. Lowering $K_v$ pulls $T_{\mathrm{def}}$ monotonically downward until the two energy scales merge into a single sharp peak. Raising the Abelian degeneracy from $d=2$ to $d=3$ or enlarging the system size enhances defect entropy and suppresses $T_{\mathrm{def}}$ further, with opposite-start convergence audits and tabulated thermodynamics collected in Supplemental Material, Sec. [IV](#sec-S4).

<a id='fig-3'></a>

![Figure 3](figures/fig3_transitions.svg)

**FIG. 3.** **Projected XY criticality, $d$-independent condensation, and exact winding reweighting ($\langle\mathrm{sign}\rangle\equiv 1$).**
 **a**, **b**, Frustrated $h<0$ transition on $3\mid L$ tori ($d=2$, $w=t=0$, $\beta J=2L$, $L=6\text{--}30$), showing clock Binder crossings $U_K$ (**a**) and collapse subtracting leading correction $b_0(L/12)^{-\omega}$ with fitted amplitude $b_0$ and $\omega=0.789$ (**b**). Insets plot $L=15, \beta J=30$ clock $m_K$ histograms near $h_{c,-}$ and at $h/J=-0.50$.
 **c**, Ferromagnetic $h>0$ condensation ($L=6\text{--}24$, $\beta J=2L$) comparing $d=2$ ($h_{c,+}/J=0.104843(17)$) and $d=3$ ($h_{c,+}/J=0.104842(16)$), with inset rescaled using $d=2$ collapse parameters.
 **d**, $L=9$ winding $P(w\neq 0)$ confirming Eq. ([5](#eq-5)) (curve) and plateaus at $2/3$ and $3/5$.


<a id='sec-transitions'></a>
## Exact twist reweighting and projected phase transitions

Finally, we connect the universal $+d$ torus trace directly to measurable bulk and finite-size criticality in the low-temperature defect-free sector ($q=\eta=1$) under the string tension $V(x)=-h\sum_e(-1)^{x_e}$ (Supplemental Material, Sec. [IV.B](#sec-S4_cluster)). Generalizing Schulz and Burnell's $d=2$ dual spin mapping [[15]](#ref-SchulzBurnell2016Frustrated) to arbitrary group order $d$ and all eight spacetime boundary twists $(w,t)$, each binary bond variable $x_e$ marks domain walls between dual Ising spins $s_p=\pm 1$ placed at hexagon centers, while each plaquette move $T_p$ flips $s_p$ like a transverse field. Periodic imaginary-time boundaries ($t=0$) correspond to even flip histories of weight $m_w$ modulo the global spin-reversal redundancy $s_p\leftrightarrow -s_p$, whereas antiperiodic imaginary time ($t=1$) selects the all-odd branch of weight $\Tr(W)=+d$. Combining $m_0=d^2$ and $m_{w\neq 0}=d$ with Theorem [1](#theorem-1) and factoring out the common scale $d/2$ locks the eight relative boundary weights across $(w,t)$ strictly to $(d,1,1,1,1,1,1,1)$.
This theorem-driven weight structure yields an immediate and sharp topological signature. Raising $d$ rescales only the single trivial sector $(w,t)=(0,0,0)$ by $d/2$, rendering projected bulk free-energy densities, critical couplings $h_{c,\pm}/J$, and common spin-mapped critical exponents strictly $d$-independent, while relating finite-size winding probabilities exactly through

<a id='eq-5'></a>

$$
P_3(w\neq 0) = \frac{P_2(w\neq 0)}{1 + \frac{1}{2}P_2(0,0,0)}, \tag{5}
$$

which reduces deep inside each central $\mathcal{Z}(\mathrm{TY})$ phase—where the eight unweighted Ising twist partition sums equalize—to $P_d(w\neq 0)=6/(d+7)$, yielding $2/3$ ($d=2$) vs $3/5$ ($d=3$).
To test these predictions, we simulate the projected sector using continuous-time cluster updates [[16]](#ref-BloteDeng2002TFIM), [[17]](#ref-KandelBenAvDomany1990Cluster), [[18]](#ref-BiswasRakalaDamle2016Cluster). Under geometric frustration ($h<0$, $d=2$, $L=6\text{--}30$, Fig. [3](#fig-3)(a)–(b)), finite-size Binder crossings of the three-sublattice clock order locate a continuous $(2+1)$D XY quantum critical point at $h_{c,-}/J=-0.30312(30)$ with $\nu_{\mathrm{XY}}=0.691(22)$ [[19]](#ref-Hasenbusch2019XY), [[20]](#ref-CampostriniHasenbuschPelissettoVicari2006XY). Beyond this critical point, translation-breaking $\sqrt{3}\times\sqrt{3}$ order coexists with deconfined Abelian gauge order $\mathcal{D}(A)$ inside the projected phase [[21]](#ref-HeinrichBurnellFidkowskiLevin2016SET), while finite-$K_v$ defect stability bounds and sixfold anisotropy histograms are analyzed in Supplemental Material, Sec. [IV](#sec-S4).
On the condensation wing ($h>0$, $L=6\text{--}24$, Fig. [3](#fig-3)(c)), ferromagnetic Ising order confirms $d$-independent $(2+1)$D Ising criticality [[22]](#ref-Hasenbusch2010Ising3D), yielding identical critical couplings $h_{c,+}/J=0.104843(17)$ for $d=2$ and $0.104842(16)$ for $d=3$. Across both wings, independent $d=2$ and $d=3$ simulations obey the exact finite-size reweighting identity Eq. ([5](#eq-5)) and cleanly distinguish the $2/3$ ($d=2$) and $3/5$ ($d=3$) topological winding plateaus at $L=9$ [Fig. [3](#fig-3)(d)]. All order-parameter definitions, critical exponents, and statistical checks are collected in Supplemental Material, Sec. [IV](#sec-S4).

<a id='sec-concluding'></a>
## Discussion and outlook

Partial-trace QMC establishes a general paradigm for solving non-Abelian sign problems by shifting positivity from local matrix elements to hidden internal symmetries. Across any Tambara–Yamagami grading coupling a single noninvertible defect to a finite Abelian group, summing out unseen internal labels inside conserved symmetry blocks eliminates all interference signs across the full lattice Hilbert space without invoking any local sign-free basis rotation. Because this mechanism holds across arbitrary temperature, arbitrary finite excitation gaps, spatial disorder in plaquette couplings, and arbitrary bond-type interactions with simple polynomial integer weights and zero determinants, it provides the first unbiased numerical laboratory for studying thermal defect proliferation, disorder resilience, and phase boundaries in non-Abelian Majorana/Ising and parafermion-like topological quantum memories. Our algebraic positivity and torus-trace theorems (taking the doubled topological degeneracy counts of $\mathcal{Z}(\mathrm{TY})$ and block dimensions as inputs) are machine-checked by sixty-nine Lean 4 theorems with zero custom axioms ([`lean/TYSignFree`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/tree/main/lean/TYSignFree), Supplemental Material, Sec. [VII](#sec-S7)).
Looking forward, our framework maps out clear structural boundaries for unbiased simulations of broader topological phases in the Supplemental Material. For finite-group gauge theories [[9]](#ref-HuWanWu2013TQD), [[10]](#ref-Shackleton2026TQD), a global torus-phase theorem identifies negative thermal histories in the gauge representation, while transferring a sign-free thermal trace to a dual string-net requires matching both the excited sectors and their Hamiltonians (Sec. [V](#sec-S5) and Fig. [S1](#fig-S1)(a)). Beyond finite-group duals, Doubled Fibonacci exhibits native negative closed walks and exponentially many matrix entries in a specific fusion-tree basis [[23]](#ref-ChenDuaHermeleStephenTantivasadakarnVanhoveZhao2024SQC), [[24]](#ref-KoenigReichardtVidal2009ER), framing the open question of whether a hidden symmetry compression bypasses the quantum-complexity hardness of approximating Fibonacci invariants [[25]](#ref-JordanAlagic2011TuraevViro) (Sec. [VI](#sec-S6) and Fig. [S1](#fig-S1)(b)). Taken together, partial-trace QMC unlocks unbiased finite-temperature and critical simulations across canonical non-Abelian quantum matter while offering a concrete blueprint for taming sign problems in other graded lattice theories.

<a id='Acknowledgments'></a>
## Acknowledgments

Zhong-Chao Wei and Shen-Hao Xu originally proposed investigating quantum cellular automata to diagonalize and cure the sign problem in Levin–Wen string-net models; Yin-Kai Yu formulated the research plan, built and steered the multi-agent AI research workflow, provided high-performance computing resources, reviewed the manuscript and numerical results, and shares authorial responsibility with the coauthors. We disclose the specific contributions of artificial intelligence systems to this work. OpenAI's GPT-6.2 Astra led the analytical proof of the Tambara–Yamagami partial-trace theorem (including the parity dichotomy, universal $+d$ torus trace, and $O(d^2 N)$ fiber counting), implemented and verified the C++17 continuous-time cluster and full-space defect-worm QMC solvers, produced the standalone Lean 4 formalization, and performed multi-round adversarial refereeing of the derivations, data, and bibliography. Google's Gemini 4 Neon orchestrated the multi-agent research workflow, carried out the Global Torus Holonomy Theorem proof, seven-group $167$-class cohomology audit, and Doubled Fibonacci obstruction analysis, executed the large-scale HPC simulations and finite-size scaling fits, created the publication figures and bilingual online reader, and drafted the manuscript and Supplemental Material.

<a id='DataAvailability'></a>
## Data and code availability

The C++17 QMC solvers, exact-diagonalization checks, $167$-class holonomy scripts, summary datasets, and standalone Lean 4 formalizations accompany this manuscript at [https://github.com/YinkaiYu/tambara-yamagami-sign-free](https://github.com/YinkaiYu/tambara-yamagami-sign-free), together with an interactive online reader at [https://www.yykspace.com/tambara-yamagami-sign-free/](https://www.yykspace.com/tambara-yamagami-sign-free/).

---

<a id='supplemental-material'></a>
## Supplemental Material

<a id='sec-S1'></a>
## Sec. I. Microscopic $\mathrm{TY}(A,\chi,\epsilon)$ String-Net Hamiltonian and Oriented Plaquette Kernels


<a id='sec-S1_primer'></a>

### I.A Physical primer: why string-nets, fusion categories, and Tambara–Yamagami models enter

Before writing formal fusion data and six-corner plaquette kernels, it helps to step back and see why each mathematical concept enters from standard condensed-matter and lattice gauge physics. Every ingredient below arises directly when trying to generalize Kitaev's Toric Code ($\mathbb{Z}_2$ lattice gauge theory) to support non-Abelian anyons on a two-dimensional spin lattice.
**Starting from Kitaev's Toric Code.** 
Consider a honeycomb lattice of spin-$1/2$ degrees of freedom living on the edges, where state $|0\rangle$ denotes an empty bond and state $|1\rangle$ denotes an electric string segment. At every three-edge vertex $v$, the Gauss-law projector $Q_v$ equals $1$ when an even number of edges carry strings ($0$ or $2$ strings meeting at $v$, enforcing closed loops) and $0$ otherwise. Around each hexagon $p$, the plaquette operator $B_p = \frac{1}{2}(I + \prod_{e \in \partial p} \sigma_e^x)$ attempts to insert a $\mathbb{Z}_2$ loop along the perimeter, creating, annihilating, or deforming loops mod $2$. Because $[Q_v, B_p] = 0$, the ground state of $H_{\mathrm{TC}} = -\sum_v Q_v - \sum_p B_p$ is an equal-weight quantum superposition of all closed-loop configurations, supporting a fourfold ground-state degeneracy on a torus and four Abelian anyon species $\{1, e, m, \psi\}$. Crucially for quantum Monte Carlo, every nonzero off-diagonal matrix element of $-B_p$ (flipping a single hexagon) is $-1/2 < 0$, so the Toric Code and its diagonal string-tension perturbations are immediately sign-free.
**Why Levin–Wen string-nets generalize closed loops.** 
Closed $\mathbb{Z}_2$ loops can host only Abelian excitations whose braiding produces simple scalar phases. To realize non-Abelian anyons—whose exchange rotates states inside a protected topological subspace and whose asymptotic state count grows by a quantum dimension $d_s > 1$ per excitation (irrational in generic non-Abelian models such as Doubled Ising and Fibonacci)—Levin and Wen [[1]](#ref-LevinWen2005StringNet) let each oriented honeycomb edge carry one of finitely many discrete string types $s \in I$ (including an empty vacuum bond $0$, and an arrow-reversed dual $\bar{s}$). Beyond simply passing closed loops through vertices, three edges meeting at a vertex $v$ may now *branch and merge* according to local fusion rules $a \otimes b = \bigoplus_c N_{ab}^c c$ checked by the vertex projector $Q_v$. Around each hexagon $p$, the plaquette projector $B_p = \mathcal{D}^{-2} \sum_{s \in I} d_s B_p^s$ fluctuates loops of every string type $s$ weighted by its loop amplitude $d_s$, building a doubled topological spin liquid whose bulk excitations form the doubled topological phase (Drinfeld center $\mathcal{Z}$, with vanishing chiral central charge).
**Why fusion categories and $F$-symbols are needed (and why signs appear).** 
Once strings can branch at vertices, four strings connecting across a region can be wired internally in two topologically equivalent ways, exactly analogous to recoupling three angular momenta as $((j_1 \otimes j_2) \otimes j_3)$ versus $(j_1 \otimes (j_2 \otimes j_3))$ in ordinary quantum mechanics. Requiring the topological ground state to be invariant under local diagram redrawings demands a unitary $2 \to 2$ recoupling matrix—called an $F$-symbol, the direct generalization of Wigner $6j$-symbols—converting one internal wiring into the other while obeying a four-string recoupling consistency identity (the pentagon equation). Consistent string labels, fusion rules, and unitary recoupling matrices define a *unitary fusion category*; for the duality-extended fusion rules specified below, Tambara and Yamagami classified every consistent solution [[12]](#ref-TambaraYamagami1998SelfDual). This same $F$-symbol structure immediately explains why non-Abelian string-nets resist QMC: fusing an inserted plaquette loop into the six outer edges of a hexagon multiplies six local $F$-matrices in sequence, introducing negative and complex matrix elements whose products remain negative around closed imaginary-time worldlines.
**Why Tambara–Yamagami is a canonical universal family, not a special toy example.** 
Suppose we start from any familiar Abelian lattice gauge model with finite Abelian string labels $a \in A$ of group order $d = |A|$ (where $d_a = 1$ and strings simply add modulo $A$, generalizing $\{0,1\}$ in the Toric Code) and adjoin one non-Abelian defect string $\sigma$ representing a Kramers–Wannier duality wall. Physically, crossing a duality wall swaps electric and magnetic sectors, so $\sigma$ absorbs any Abelian string ($a \otimes \sigma = \sigma$) and two $\sigma$ walls annihilate into all $d$ Abelian fusion channels ($\sigma \otimes \sigma = \bigoplus_{a \in A} a$, whose individual channel weights depend on the surrounding state), giving quantum dimension $d_\sigma = \sqrt{d}$. Tambara and Yamagami [[12]](#ref-TambaraYamagami1998SelfDual) proved that every consistent fusion category of this form is uniquely parameterized by $\mathrm{TY}(A,\chi,\epsilon)$, with just two concrete physical pieces of data: a symmetric nondegenerate phase matrix $\chi(a,b) \in U(1)$ and a worldline bending sign $\epsilon = \pm 1$. Two concrete examples illustrate all the physics used throughout this work:
- *$d = 2$ Doubled Ising ($\mathbb{Z}_2$, $+1$):* Taking $A = \mathbb{Z}_2 = \{0, \psi\}$ adds a Majorana/Ising twist defect $\sigma$ ($d_\sigma = \sqrt{2}$) obeying $\sigma \otimes \sigma = 0 \oplus \psi$. Its nontrivial $2 \times 2$ recoupling block in Eq. ([S6](#eq-S6)) is literally the real Hadamard matrix $\frac{1}{\sqrt{2}}\bigl(\begin{smallmatrix} 1 & 1 \\ 1 & -1 \end{smallmatrix}\bigr)$, whose single minus sign at $a = b = \psi$ seeds the native QMC sign problem while generating $9$ emergent bulk anyon species.
- *$d = 3$ Parafermion-like phase ($\mathbb{Z}_3$, $+1$):* Taking $A = \mathbb{Z}_3 = \{0, 1, 2\}$ yields oriented $\mathbb{Z}_3$ strings ($1$ and $\bar{1}=2$ differ by arrow reversal) coupled to $\sigma$ with irrational quantum dimension $d_\sigma = \sqrt{3}$, lying outside any finite-group gauge theory and governed by the complex discrete Fourier transform $F$-matrix $\frac{1}{\sqrt{3}}\ee^{-2\pi\ii ab/3}$.
To keep every subsequent section effortless to follow, Table [S1](#tab-S1) translates standard terms from the string-net literature into their plain lattice-physics equivalents.

<a id='tab-S1'></a>

**Table S1.** Plain-language physics dictionary translating standard fusion-category terminology into familiar lattice gauge and angular-momentum concepts.

| Literature term | Familiar physics analogue | Role in Levin–Wen $\mathrm{TY}(A,\chi,\epsilon)$ models |
| --- | --- | --- |
| Unitary fusion category $\mathcal{C}$ | Self-consistent lattice string rulebook | Complete menu $(I, \otimes, F)$ guaranteeing planar diagram consistency and a Hermitian lattice Hamiltonian |
| Simple objects $s \in I$ | Discrete bond spin / flux states | Basis states $\{\|a\rangle\}_{a \in A} \sqcup \{\|\sigma\rangle\}$ on each oriented honeycomb edge ($0$ is the empty vacuum) |
| Fusion rules $a \otimes b = \bigoplus_c N_{ab}^c c$ | Generalized Gauss's law branching | Enforced by $Q_v$; $\sigma \otimes \sigma = \bigoplus_{a \in A} a$ creates multiple internal paths in closed loops |
| Quantum dimension $d_s$ | Asymptotic degeneracy growth per defect | Weights loops in $B_p$; $d_a = 1$ for invertible Abelian strings, $d_\sigma = \sqrt{d}$ for non-Abelian $\sigma$ |
| $F$-symbols (associators) | Generalized Wigner $6j$-symbols | Local $2 \to 2$ recoupling matrices giving Hadamard ($\mathbb{Z}_2$) or Fourier ($\mathbb{Z}_3$) signs and phases |
| Drinfeld center $\mathcal{Z}(\mathcal{C})$ | Emergent bulk doubled anyon phase | Excitations of the 2D Hamiltonian: $4$ Toric Code anyons for $\mathbb{Z}_2$ loops, $9$ anyons for Doubled Ising |

<a id='sec-S1-B'></a>

### I.B Tambara–Yamagami fusion data and $F$-symbols

Let $A$ be any finite Abelian group of order $d = |A|$, written additively with identity (vacuum) element $0$. A Tambara–Yamagami unitary fusion category $\mathrm{TY}(A,\chi,\epsilon)$ [[12]](#ref-TambaraYamagami1998SelfDual), [[13]](#ref-GelakiNaiduNikshych2009Centers) has simple string labels $I = A \sqcup \{\sigma\}$, where each group element $a \in A$ is an invertible Abelian string and $\sigma$ is the single noninvertible string. Their fusion rules are

<a id='eq-S1'></a>

$$
a \otimes b = a + b, \qquad
a \otimes \sigma = \sigma \otimes a = \sigma, \qquad
\sigma \otimes \sigma = \bigoplus_{a \in A} a, \tag{S1}
$$

with duals $\bar{a} = -a$ and $\bar{\sigma} = \sigma$. The quantum dimensions are $d_a = 1$ for every $a \in A$ and $d_\sigma = \sqrt{d}$, yielding the total squared quantum dimension

<a id='eq-S2'></a>

$$
\mathcal{D}^2 = \sum_{s \in I} d_s^2 = d \cdot 1^2 + (\sqrt{d})^2 = 2d. \tag{S2}
$$

The associativity data ($F$-symbols) are completely classified by a symmetric, nondegenerate bicharacter $\chi : A \times A \to U(1)$ and a Frobenius–Schur indicator $\epsilon \in \{+1, -1\}$ [[12]](#ref-TambaraYamagami1998SelfDual). Symmetry and bilinearity mean

<a id='eq-S3'></a>

$$
\chi(a,b) = \chi(b,a), \qquad
\chi(a+b,c) = \chi(a,c)\chi(b,c), \qquad
\chi(a,b+c) = \chi(a,b)\chi(a,c), \tag{S3}
$$

and nondegeneracy means that $\chi(a,b) = 1$ for all $b \in A$ implies $a = 0$. Consequently, $\chi$ satisfies the discrete Fourier orthogonality identity

<a id='eq-S4'></a>

$$
\sum_{b \in A} \chi(a,b)\overline{\chi(a',b)} = d\,\delta_{a,a'}. \tag{S4}
$$

In an orthonormal fusion basis, write $F(a,b,c;t,e,f)$ for the unitary basis-change coefficients transforming the left-associated tree $((ab)_e c)_t$ into the right-associated tree $(a(bc)_f)_t$:

<a id='eq-S5'></a>

$$
|((a\otimes b)_e \otimes c)_t\rangle = \sum_{f \in I} F(a,b,c;t,e,f)\, |(a\otimes (b\otimes c)_f)_t\rangle. \tag{S5}
$$

Thus $F$ vanishes unless all four fusion vertices $(a,b\to e)$, $(e,c\to t)$, $(b,c\to f)$, and $(a,f\to t)$ are allowed by Eq. ([S1](#eq-S1)). On all allowed channels, every $F$-symbol equals $+1$ except for the three families involving $\sigma$:

<a id='eq-S6'></a>

$$
\begin{aligned}
F(a,\sigma,b;\sigma,\sigma,\sigma) &= \chi(a,b), \\
F(\sigma,b,\sigma;a,\sigma,\sigma) &= \chi(b,a), \\
F(\sigma,\sigma,\sigma;\sigma,a,b) &= \frac{\epsilon}{\sqrt{d}}\,\overline{\chi(a,b)},
\end{aligned} \tag{S6}
$$

for $a,b \in A$. By Eq. ([S4](#eq-S4)), the $d \times d$ block $F(\sigma,\sigma,\sigma;\sigma,a,b)$ is unitary. Physically, the Frobenius–Schur indicator $\epsilon = d_\sigma F(\sigma,\sigma,\sigma;\sigma,0,0) \in \{+1,-1\}$ is the sign acquired when straightening an S-bend of the $\sigma$ worldline (distinguishing Doubled Ising at $\epsilon = +1$ from $\mathrm{SU}(2)_2$ at $\epsilon = -1$ when $A = \mathbb{Z}_2$, $\chi(a,b) = (-1)^{ab}$). Moreover, arrow orientations become trivial for $A = \mathbb{Z}_2$ because $\bar{a} = -a = a$, whereas orientation tracking is essential already at $A = \mathbb{Z}_3$, where $\chi(a,b) = \exp(2\pi\ii ab/3)$ and $1$ and $-1 \equiv 2$ label distinct dual strings [[14]](#ref-HahnWolf2020GeneralizedSN).

<a id='sec-S1-C'></a>

### I.C Full edge-space lattice Hamiltonian

Consider a connected periodic honeycomb torus of $N = L_x L_y$ unit cells ($N_p = N$ hexagonal faces, $N_v = 2N$ trivalent vertices, and $E = 3N$ edges). In each cell $(X,Y) \in \mathbb{Z}_{L_x} \times \mathbb{Z}_{L_y}$, index the three edge types $t \in \{0,1,2\}$ by $3(Y L_x + X) + t$. We orient edge types $0$ and $2$ from the first honeycomb sublattice ($A$) to the second ($B$), and edge type $1$ in reverse from $B$ to $A$: specifically, edge $(X,Y,t)$ connects sublattice-$A$ vertex $(X,Y)$ to sublattice-$B$ vertices $(X,Y)$, $(X-1,Y)$, and $(X,Y-1)$ for $t = 0,1,2$, respectively. Thus every vertex on sublattice $A$ has one incoming and two outgoing edges, while every vertex on sublattice $B$ has two incoming and one outgoing edges.
Each oriented edge carries a $(d+1)$-dimensional local Hilbert space $\mathbb{C}[I]$ spanned by $|s\rangle$ ($s \in A \sqcup \{\sigma\}$); reversing an edge arrow replaces $s$ by $\bar{s}$. Define the binary $\sigma$-grade measurement $x_e \in \{0,1\}$ on each edge $e$ by

<a id='eq-S7'></a>

$$
x_e = \begin{cases}
1, & \text{edge } e \text{ carries } \sigma, \\
0, & \text{edge } e \text{ carries } a \in A.
\end{cases} \tag{S7}
$$

At a sublattice-$B$ fusion vertex $v$ with incoming labels $i,j$ and outgoing label $k$, the diagonal vertex projector $Q_v$ equals $1$ if $k$ appears in $i \otimes j$ and $0$ otherwise. At a sublattice-$A$ splitting vertex with incoming label $k$ and outgoing labels $i,j$, $Q_v$ tests the adjoint splitting condition $k \to i \otimes j$, which holds if and only if $k$ appears in $i \otimes j$.
For each hexagonal face $p$ and string type $s \in I$, the loop operator $B_p^s$ inserts a loop of type $s$ inside face $p$ and fuses it into the six boundary edges without altering any edge outside $p$. To lift the Hamiltonian onto the entire $(d+1)^E$-dimensional tensor-product edge space (covering vertex-violating sectors beyond $Q_v = 1$), we extend $B_p^s$ by zero outside the local vertex-admissible subspace of face $p$: $\langle i' | B_p^s | i \rangle$ vanishes unless both the incoming rim labels $i$ and the outgoing rim labels $i'$ satisfy all six vertex tests $Q_v = 1$ around face $p$, even when $s = 0$. Consequently,

<a id='eq-S8'></a>

$$
B_p^0 = D_p \equiv \prod_{v \in \partial p} Q_v. \tag{S8}
$$

The perturbed Hamiltonian on the full edge space is

<a id='eq-S9'></a>

$$
H = -\sum_v K_v Q_v - \sum_p J_p B_p + V(x), \qquad
B_p = \frac{1}{2d}\left(\sum_{a \in A} B_p^a + \sqrt{d}\, B_p^\sigma\right), \tag{S9}
$$

with $\beta \ge 0$, plaquette couplings $J_p \ge 0$, arbitrary finite real vertex couplings $K_v$, and any real potential $V(x)$ that depends only on the binary grades $x = (x_e)_{e=1}^E$, such as the string tension $V(x) = -h \sum_e (-1)^{x_e}$.

<a id='sec-S1-D'></a>

### I.D Explicit six-corner plaquette kernels: Lin–Levin–Burnell and Hahn–Wolf forms

Because $1 \neq -1$ in generic Abelian groups $A$, the six-corner matrix element $\langle i' | B_p^s | i \rangle$ must track arrow orientations consistently. We derive both equivalent microscopic kernels implemented in our numerical checks so every amplitude is transparent.
Around face $p$, label the six input rim edges cyclically as $i_1, \dots, i_6$, the output rim edges as $i'_1, \dots, i'_6$, and the external legs between rim edges $j-1$ and $j$ as $e_1, \dots, e_6$ (with cyclic indices modulo $6$). With the honeycomb edge orientation fixed above, for cell $p = (X,Y)$ the rim indices are $((X,Y,0), (X+1,Y,1), (X+1,Y,2), (X+1,Y-1,0), (X+1,Y-1,1), (X,Y,2))$ and the external legs are $((X,Y,1), (X,Y+1,2), (X+1,Y,0), (X+2,Y-1,1), (X+1,Y-1,2), (X,Y-1,0))$. Corners $1,3,5$ sit on sublattice-$A$ vertices $A(X,Y)$, $A(X+1,Y)$, and $A(X+1,Y-1)$, where $Q_v$ applies the adjoint splitting test ($e_1 \to i_6 i_1$, $i_2 \to i_3 e_3$, $i_5 \to e_5 i_4$), while corners $2,4,6$ sit on sublattice-$B$ fusion vertices $B(X,Y)$, $B(X+1,Y-1)$, and $B(X,Y-1)$. Equivalently, on the dual triangular lattice of face centers, each edge $(a,b,0)$ separates faces $(a,b)$ and $(a-1,b+1)$, each $(a,b,1)$ separates $(a-1,b)$ and $(a-1,b+1)$, and each $(a,b,2)$ separates $(a-1,b)$ and $(a,b)$. Crucially for every kernel step below, the bipartite arrow choice splits the hexagon boundary into two opposite three-edge runs: rim edges $i_1, i_2, i_3$ point *clockwise* around $p$ ($A(X,Y)\to B(X,Y)\to A(X+1,Y)\to B(X+1,Y-1)$), whereas rim edges $i_6, i_5, i_4$ point *counterclockwise* ($A(X,Y)\to B(X,Y-1)\to A(X+1,Y-1)\to B(X+1,Y-1)$), as shown below:

![Plaquette Orientation Kernel](figures/sm_plaquette_orient.svg)

Unifying both sublattice rules via $i\otimes j \ni k$ gives the six admissibility conditions

<a id='eq-S10'></a>

$$
i_6 i_1 \to e_1, \qquad
i_1 e_2 \to i_2, \qquad
i_3 e_3 \to i_2, \qquad
i_4 i_3 \to e_4, \qquad
e_5 i_4 \to i_5, \qquad
e_6 i_6 \to i_5, \tag{S10}
$$

and the same six conditions hold for the primed labels $i'_j$.

#### Lin–Levin–Burnell kernel in positive vertex normalization

In the positive vertex normalization $Y(a,b;c) = \sqrt{d_a d_b / d_c}$ [[26]](#ref-LinLevinBurnell2021GeneralizedSN)—which keeps bubble-splitting and fusion steps isometric so $(B_p^s)^\dagger = B_p^{\bar{s}}$ and the weighted loop sum $B_p = \mathcal{D}^{-2}\sum_{s \in I} d_s B_p^s$ ($\mathcal{D}^2 = \sum_{s \in I} d_s^2$) stays Hermitian in the vertex-admissible space—evaluating $\langle i' | B_p^s | i \rangle$ proceeds in three exact graphical steps:
1. *Bubble opening.* Introduce an $s\bar{s} \to 0$ loop inside face $p$, contributing $Y(s,\bar{s};0) = d_s$. Because $i_6,i_5,i_4$ run counterclockwise while $i_1,i_2,i_3$ run clockwise, the same oriented inner loop passes as $s$ alongside $(i_6, i_5, i_4)$ and as $\bar{s}$ alongside $(i_3, i_2, i_1)$ (joining/detaching via the vacuum bends on edges $6$ and $4$ where the two orientation runs meet). Attaching the inner strand to the six rim edges introduces splitting/fusion normalizations $Y$ that cancel at corners $2,4,6$ against their conjugate factors after loop fusion, leaving only the alternating ratios at corners $1,3,5$ ($i_6 i_1 \to e_1$, $i_3 e_3 \to i_2$, and $e_5 i_4 \to i_5$):
   <a id='eq-S11'></a>
   
   $$
   R = d_s \frac{Y(i_6, i_1; e_1)\, Y(i_3, e_3; i_2)\, Y(e_5, i_4; i_5)}{Y(i'_6, i'_1; e_1)\, Y(i'_3, e_3; i'_2)\, Y(e_5, i'_4; i'_5)}. \tag{S11}
   $$
2. *Six external-leg recouplings.* Move the $s$ (or $\bar{s}$) strand past each external leg $e_j$ by changing the associator bracket of the three incident strings. For instance, at leg $3$, the two fusion trees are $((\bar{s}\, i_3)_{i'_3} e_3)_{i'_2}$ and $(\bar{s}(i_3 e_3)_{i_2})_{i'_2}$, giving $F(\bar{s}, i_3, e_3; i'_2, i'_3, i_2)$. At leg $2$, the same change of association is traversed in reverse, yielding the complex conjugate $\overline{F(\bar{s}, i_1, e_2; i'_2, i'_1, i_2)}$. Collecting all six corners gives:
   | Corner $1$ ($e_1$) | Corner $2$ ($e_2$) | Corner $3$ ($e_3$) | Corner $4$ ($e_4$) | Corner $5$ ($e_5$) | Corner $6$ ($e_6$) |
   | --- | --- | --- | --- | --- | --- |
   | $\overline{F(i'_6, \bar{s}, i_1; e_1, i_6, i'_1)}$ | $\overline{F(\bar{s}, i_1, e_2; i'_2, i'_1, i_2)}$ | $F(\bar{s}, i_3, e_3; i'_2, i'_3, i_2)$ | $F(i'_4, \bar{s}, i_3; e_4, i_4, i'_3)$ | $\overline{F(e_5, i_4, s; i'_5, i_5, i'_4)}$ | $F(e_6, i_6, s; i'_5, i_5, i'_6)$ |
3. *Vacuum bends.* At edges $6$ and $4$, the doubled strand turns back into the vacuum channel $s\bar{s} \to 0$. Recoupling $((i_j s)_{i'_j} \bar{s})_{i_j}$ to $(i_j (s\bar{s})_0)_{i_j}$ contributes one forward factor on edge $6$ and one inverse factor on edge $4$.
Multiplying all factors gives the Lin–Levin–Burnell (LLB) plaquette matrix element [[26]](#ref-LinLevinBurnell2021GeneralizedSN):

<a id='eq-S12'></a>

$$
\langle i' | B_p^s | i \rangle =
R\, F(i_6, s, \bar{s}; i_6, i'_6, 0)\,
\overline{F(i_4, s, \bar{s}; i_4, i'_4, 0)}\,
C_1 C_2 C_3 C_4 C_5 C_6, \tag{S12}
$$

where $C_1 = \overline{F(i'_6, \bar{s}, i_1; e_1, i_6, i'_1)}$, $C_2 = \overline{F(\bar{s}, i_1, e_2; i'_2, i'_1, i_2)}$, $C_3 = F(\bar{s}, i_3, e_3; i'_2, i'_3, i_2)$, $C_4 = F(i'_4, \bar{s}, i_3; e_4, i_4, i'_3)$, $C_5 = \overline{F(e_5, i_4, s; i'_5, i_5, i'_4)}$, and $C_6 = F(e_6, i_6, s; i'_5, i_5, i'_6)$. Notice that for $s = i_j = \sigma$, the vacuum-bend entry $F(\sigma, \sigma, \sigma; \sigma, a, 0) = \epsilon/\sqrt{d}$ explicitly carries the Frobenius–Schur indicator $\epsilon$.

#### Hahn–Wolf kernel in local uniform orientation

In the Hahn–Wolf convention [[14]](#ref-HahnWolf2020GeneralizedSN), identify our stored rim labels with $(g,h,i,j,k,l) \equiv (i_1,\dots,i_6)$ and external legs with $(a,b,c,\ell_4,e,f) \equiv (e_1,\dots,e_6)$ (writing $\ell_4$ for the fourth external leg to avoid colliding with $d = |A|$), orienting all local arrows uniformly counterclockwise around the hexagon to match Hahn–Wolf Fig. 17. Converting stored lattice labels to those local arrows dualizes the clockwise rim positions $(g,h,i)$ on both input and output slices as well as external legs $(c,\ell_4,e)$. In that local orientation, a left bend contributes $\sqrt{d_{\bar{u}} d_w / d_v}\, F(u,\bar{u},w; w,0,v)$ and a right bend contributes $\sqrt{d_{\bar{v}} d_w / d_u}\, \overline{F(w,\bar{v},v; w,u,0)}$; when $u=w=\sigma$ on the left or $v=w=\sigma$ on the right, the square root cancels $1/\sqrt{d}$ and leaves $\epsilon$. Priming the output rim $(g',h',i',j',k',l')$, the six external-leg recouplings read

<a id='eq-S13'></a>

$$
F(\bar{a},\bar{g},\bar{s};\bar{l}',\bar{l},\bar{g}'),\quad
\overline{F(\bar{g}',s,h;\bar{b},\bar{g},h')},\quad
\overline{F(s,h,\bar{c};i',h',i)},\quad
F(s,j,\ell_4;i',j',i),\quad
\overline{F(\bar{k},\bar{s},j';e,\bar{k}',j)},\quad
\overline{F(f,\bar{k},\bar{s};\bar{l}',\bar{l},\bar{k}')}. \tag{S13}
$$

Multiplying their product by the two vacuum factors $F(\bar{g},\bar{s},s;\bar{g},\bar{g}',0)\,F(\bar{s},s,j;j,0,j')$ and combining all local bend square roots—each intermediate external-leg and rim dimension factor pairs off except for $d_l$ from the loop-closing bend and the remaining primed/unprimed rim factors—yields the overall scalar prefactor

<a id='eq-S14'></a>

$$
d_s \sqrt{\frac{d_g d_h d_{i'} d_j d_k d_{l'}}{d_{g'} d_{h'} d_i d_{j'} d_{k'} d_l}}, \tag{S14}
$$

Both Eq. ([S12](#eq-S12)) and Eqs. ([S13](#eq-S13))–([S14](#eq-S14)) agree entrywise on all tested geometries.

<a id='sec-S1-E'></a>

### I.E Full-space operator algebra and numerical verification

On the local support $D_p = 1$, inserting two nested loops $s$ and $t$ inside face $p$ and resolving $s \otimes t$ into allowed fusion channels gives $B_p^s B_p^t = \sum_u N_{st}^u B_p^u$, where $N_{st}^u$ is the fusion multiplicity. Reversing the loop orientation takes the Hermitian adjoint, $(B_p^s)^\dagger = B_p^{\bar{s}}$. For distinct faces $p \neq p'$, two loops drawn simultaneously inside $p$ and $p'$ commute by the pentagon identity, and any nonzero move preserves the six vertex checks around each face while leaving all external edges fixed. Therefore, with our zero extension outside $D_p = 1$, the loop operators satisfy

<a id='eq-S15'></a>

$$
[B_p^s, B_{p'}^t] = 0 \quad (p \neq p'), \qquad [Q_v, H] = 0 \tag{S15}
$$

on the entire $(d+1)^E$-dimensional edge Hilbert space.
*Thin-torus refinement.* On narrow $1\times 1$ and $1\times 2$ periodic strips, folded hexagons meet themselves across periodic identifications—hitting every edge twice on $1\times 1$, and hitting one opposite edge pair twice on $1\times 2$ while sharing four distinct edges once each with its single neighbor (two across each distinct two-edge boundary). Flipping face $p$ toggles any self-overlapping edge twice, making $2k_p \equiv 0 \pmod 2$ an identity, whereas every distinct shared bond still enforces $k_p + k_{p'} \equiv 0 \pmod 2$. Hence the connected-torus parity dichotomy (all $k_p$ even or all $k_p$ odd) still holds on $1\times 2$ (collapsing to one face on $1\times 1$), while self-overlap modifies the single-plaquette walk structure relative to $L_x, L_y \ge 2$. Even on these thin geometries, the microscopic operators are recovered cleanly from the simple $2\times 2$ torus by vacuum-link refinement: define the embedding $I_0$ on the locally vertex-admissible coarse patch by inserting a vacuum link $0$ across the split edge, and project the auxiliary face $r$ with $B_r$. On locally admissible patches around $r$, only the $0$-loop term restores the split link to vacuum, giving $I_0^\dagger B_r I_0 = I/\mathcal{D}^2$ (so $\mathcal{D} B_r I_0$ is an isometry on the locally admissible subspace, while zero-extending $B_r$ annihilates vertex-invalid patches). Compressing a retained fine-face loop via $\mathcal{D}^2 I_0^\dagger B_p^s B_r I_0$ preserves all algebra relations; on the full thin-torus Hilbert space, coarse vertex outcomes $q_{\mathrm{thin}}$ fix the retained coarse vertex projectors while zero-extending around each coarse folded face restores all spectator vertex-defect sectors identically.
*Exact $\mathbb{F}_{1201}$ trace verification.* Tables [S2](#tab-S2) and [S3](#tab-S3) verify the microscopic operator algebra, exact integer fiber dimensions and holonomy traces over the prime field $\mathbb{F}_{1201}$ (in which $d \in \{2,3\}$ has both a fourth root and a $d$-th root of unity; because every torus fiber dimension $m_w$ and signed trace $|\Tr W|$ is bounded above by $d^2 \le 9 < 1201/2$, the modular residue fixes the integer uniquely), and full-space partition functions at $(\beta,h,K_v) = (0.45, 0.14, 0.38)$ for both $\mathrm{TY}(\mathbb{Z}_3,+1)$ and $\mathrm{SU}(2)_2$.
*Microscopic gauge and high-order Taylor checks.* Direct entrywise comparison of the microscopic face-$0$ matrix in the LLB and Hahn–Wolf gauges confirms agreement well below $10^{-15}$ (maximum absolute entry differences of $4.76\times 10^{-16}$ and $7.03\times 10^{-16}$ for $\mathrm{TY}(\mathbb{Z}_3,+1)$ on $1\times 2$ and $2\times 2$, and $1.39\times 10^{-16}$ for $\mathrm{SU}(2)_2$ on $2\times 2$). On the $2\times 2$ $\mathrm{SU}(2)_2$ torus ($3^{12} = 531{,}441$ states), rescaling $H$ by $400$ after a diagonal similarity transformation removing $\sqrt{2}$ makes all matrix entries integers and verifies exact trace agreement of $\Tr(\ee^{-\beta H})$ through $44$th-order $\beta$-series moments, bounding $|Z_{\mathrm{micro}} - Z_{\mathrm{reduced}}| < 5.08 \times 10^{-24}$.

<a id='tab-S2'></a>

**Table S2.** Microscopic verification of the oriented plaquette projectors $B_p$ for $\mathrm{TY}(\mathbb{Z}_3,+1)$ and $\mathrm{SU}(2)_2 = \mathrm{TY}(\mathbb{Z}_2,-1)$ across thin ($1\times 1$, $1\times 2$) and ordinary ($2\times 2$) tori. Residuals report maximum absolute matrix entries of $B_p - B_p^\dagger$, $B_p^2 - B_p$, and $[B_p, B_{p'}]$. Energy multiplicities list $-\sum_p B_p$ levels on the vertex-admissible subspace in increasing energy order from $-N_p$ to $0$.

| Model | Torus | Admissible / Full dim. | Energy multiplicities ($-N_p \dots 0$) | Hermiticity | Idempotency | Commutator |
| --- | --- | --- | --- | --- | --- | --- |
| $\mathrm{TY}(\mathbb{Z}_3,+1)$ | $1\times 1$ | $18 / 64$ | $15,\ 3$ | $2.20\times 10^{-15}$ | $1.18\times 10^{-15}$ | — |
| $\mathrm{TY}(\mathbb{Z}_3,+1)$ | $1\times 2$ | $90 / 4{,}096$ | $15,\ 6,\ 69$ | $4.63\times 10^{-16}$ | $2.65\times 10^{-16}$ | $2.47\times 10^{-16}$ |
| $\mathrm{SU}(2)_2$ | $1\times 2$ | $36 / 729$ | $9,\ 2,\ 25$ | $3.05\times 10^{-16}$ | $1.11\times 10^{-16}$ | $5.55\times 10^{-17}$ |
| $\mathrm{SU}(2)_2$ | $2\times 2$ | $528 / 531{,}441$ | $9,\ 4,\ 150,\ 196,\ 169$ | $1.67\times 10^{-16}$ | $5.55\times 10^{-17}$ | $8.33\times 10^{-17}$ |

<a id='tab-S3'></a>

**Table S3.** Exact integer torus sector dimensions $m_w$, all-faces traces $\Tr_{\mathcal{H}_{x,1,1}}(W)$ certified in $\mathbb{F}_{1201}$, ground-state degeneracies $\mathrm{GSD} = \sum_w (m_w + \Tr W)/2$, and full-space partition-function checks at $(\beta, h, K_v) = (0.45, 0.14, 0.38)$.

| Model | Torus | $(m_{00},\Tr W)$ | $(m_{10},\Tr W)$ | $(m_{01},\Tr W)$ | $(m_{11},\Tr W)$ | $\mathrm{GSD}$ | $\|Z_{\mathrm{ED}} - Z_{\mathrm{SSE}}\|$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $\mathrm{TY}(\mathbb{Z}_3,+1)$ | $1\times 1$ | $(9,3)$ | $(3,3)$ | $(3,3)$ | $(3,3)$ | $15$ | $0$ ($Z = 91.08993584607272$) |
| $\mathrm{TY}(\mathbb{Z}_3,+1)$ | $1\times 2$ | $(9,3)$ | $(3,3)$ | $(3,3)$ | $(3,3)$ | $15$ | $9.1\times 10^{-13}$ ($Z \approx 6149.76861248$) |
| $\mathrm{SU}(2)_2$ | $1\times 2$ | $(4,2)$ | $(2,2)$ | $(2,2)$ | $(2,2)$ | $9$ | $6.8\times 10^{-13}$ ($Z \approx 1115.54666049$) |
| $\mathrm{SU}(2)_2$ | $2\times 2$ | $(4,2)$ | $(2,2)$ | $(2,2)$ | $(2,2)$ | $9$ | $< 5.08\times 10^{-24}$ (44th-order cert.) |

<a id='sec-S2'></a>
## Sec. II. Native Edge-Basis Sign Obstructions and Local Rotation No-Go Theorems

When a quantum Monte Carlo practitioner encounters a minus sign in a lattice Hamiltonian, the most natural first attempt is a simple change of local basis: rephasing basis configurations, rotating single-bond spins, or applying a short-depth local quantum circuit to turn off-diagonal terms negative. This section tests those local strategies systematically from the bottom up. We establish explicit four-step negative loops directly in the microscopic edge basis, prove that single-edge and vertex-preserving product rotations cannot eliminate them, and then walk step by step through what a quantum cellular automaton (QCA) is and why locality-preserving 2D transformations hit fundamental topological barriers, pointing toward the non-local partial-trace and subspace mechanisms developed in later sections.

<a id='sec-S2-A'></a>

### II.A Hen's geometric-phase criterion

Decompose a Hamiltonian as $H = \sum_b h_b$ and shift diagonal entries by real constants $C_b$ so that $K_b = C_b I - h_b$ has non-negative diagonal elements in a fixed computational basis $\{|z\rangle\}$. Form the term-labelled transition multigraph $\mathcal{G}$ on vertices $\{|z\rangle\}$ with a directed edge $z \xrightarrow{b} z'$ for every nonzero off-diagonal matrix element $K_b(z', z) \neq 0$, retaining parallel edges with distinct term labels $b$ (and Hermitian reverse transitions).

<a id='theorem-S1'></a>

> **Theorem S1 (Hen's geometric-phase criterion [[4]](#ref-Hen2021GeometricPhases)).** Every closed walk $\prod_{j=1}^n K_{b_j}(z_j, z_{j-1})$ ($z_n \equiv z_0$) on the term-labelled multigraph $\mathcal{G}$ (the graph of the Hamiltonian terms actually expanded in SSE, distinct from the summed-Hamiltonian graph where distinct terms sharing an off-diagonal entry could interfere) is real and non-negative if and only if there exists a diagonal many-body phase unitary $D = \sum_z d(z) |z\rangle\langle z|$ ($|d(z)| = 1$) such that every transformed operator $D^\dagger K_b D$ is entrywise real and non-negative simultaneously. A negative or complex closed walk in the summed matrix $-H$ yields an even stronger obstruction because no distinct term cancels that transition.

*Proof.* If $D^\dagger K_b D \ge 0$ entrywise, then $K_b(z',z) = d(z') |K_b(z',z)| d(z)^*$, so the telescoping phases along any closed walk cancel identically via $|d(z_j)|^2 = 1$:

<a id='eq-S16'></a>

$$
\prod_{j=1}^n K_{b_j}(z_j, z_{j-1}) = d(z_n)d(z_0)^* \prod_{j=1}^n |K_{b_j}(z_j, z_{j-1})| = \prod_{j=1}^n |K_{b_j}(z_j, z_{j-1})| \ge 0. \tag{S16}
$$

Conversely, assume every closed walk is real and non-negative, so the unit-modulus edge phases $\phi_b(z', z) = K_b(z', z) / |K_b(z', z)|$ multiply to $+1$ around every closed walk (traversing a Hermitian edge in reverse multiplies by $\phi_b(z, z') = \overline{\phi_b(z', z)} = \phi_b(z', z)^{-1}$). On each connected component $C$ of $\mathcal{G}$, pick a root $r_C$ with $d(r_C) = 1$ and define $d(z) = \prod_{j=1}^m \phi_{b_j}(v_j, v_{j-1})$ along any path $r_C = v_0 \xrightarrow{b_1} \dots \xrightarrow{b_m} v_m = z$. Because concatenating one path with the reverse of a second forms a closed walk at $r_C$ of phase $+1$, $d(z)$ is independent of the chosen path. For any transition $z \xrightarrow{b} z'$, extending the path to $z$ by one edge gives $d(z') = \phi_b(z', z) d(z)$, whence $(D^\dagger K_b D)_{z', z} = \overline{d(z')} K_b(z', z) d(z) = |K_b(z', z)| \ge 0$. $\square$

#### Explicit four-step closed walks on a $2\times 2$ torus

To exhibit the native sign problem concretely, consider the ordinary $2\times 2$ periodic honeycomb torus ($E = 12$ edges) with face $0$ having rim edges $(i_1,\dots,i_6) = (0,4,5,9,10,2)$ and six distinct external legs $(1,8,3,7,11,6)$. Notice that even though those six external edges are distinct on the $2\times 2$ torus, opposite sides of the hexagon connect to shared neighboring faces (so the universal six-$\sigma$ witness ([S18](#eq-S18)) also holds on $2\times 2$, whereas Table [S4](#tab-S4) displays an alternative explicit four-step closed walk in $B_0$ for $\epsilon = +1$ using fewer $\sigma$ legs), writing edge states as 12-digit strings in edge-index order ($2 = \sigma$ for Doubled Ising, $3 = \sigma$ for $\mathrm{TY}(\mathbb{Z}_3,+1)$, $\omega = \ee^{2\pi\ii/3}$): across the four transitions in Table [S4](#tab-S4), rim edge $i_4$ (0-based string index $9$) steps through $0 \to \sigma \to 1 \to \sigma \to 0$ in both models, while rim edge $i_5$ (index $10$) steps through $\sigma \to 0 \to \sigma \to 1 \to \sigma$ in Doubled Ising and $\sigma \to 1 \to \sigma \to 0 \to \sigma$ in $\mathrm{TY}(\mathbb{Z}_3,+1)$ as the remaining four rim edges $(0,4,5,2)$ flip between $(0,0,\sigma,0)$ and $(\sigma,\sigma,0,\sigma)$ at each step.

<a id='tab-S4'></a>

**Table S4.** Explicit four-step closed walks of $B_0$ on a single ordinary hexagon of the $2\times 2$ torus for $\epsilon = +1$. Because all four steps change the grades on the six rim edges of face $0$, only $B_0$ connects these states even in the summed Hamiltonian $-H$.

| Model | Four successive edge configurations | Entries of $B_0$ | Closed-walk product |
| --- | --- | --- | --- |
| Doubled Ising | $000202220022 \to 202220220202 \to 000202220122 \to 202220220212$ | $(1, 1, -1, 1)/(4\sqrt{2})$ | $-2^{-10}$ |
| $\mathrm{TY}(\mathbb{Z}_3,+1)$ | $000303330033 \to 303330330313 \to 000303330133 \to 303330330303$ | $(1, \omega, 1, 1)/(6\sqrt{3})$ | $\omega / 11664$ |
Direct substitution into Eq. ([S12](#eq-S12)) forces $s = \sigma$ at every step because all six rim grades flip. Because only face $0$ shares this six-edge boundary on an ordinary $2\times 2$ honeycomb torus, no other plaquette operator connects these pairs, so the summed operator $-H$ carries the exact same off-diagonal matrix elements multiplied by $J_0$ (yielding $-J_0^4/2^{10}$ and $J_0^4 \omega/11664$, provided $J_0 > 0$; at $J_p = 0$ for every face, $H$ is purely diagonal). Vertex terms and $V(x)$ are diagonal. Note that Table [S4](#tab-S4) uses configurations whose transitions have moduli $(4\sqrt{2})^{-1}$ ($d=2$) and $(6\sqrt{3})^{-1}$ ($d=3$), distinct from the universal alternating-rim $2\times 2$ submatrix derived next (which has entry modulus $(2d^2)^{-1}$). By Theorem [S1](#theorem-S1), no diagonal many-body phase unitary can remove either obstruction.

<a id='sec-S2-B'></a>

### II.B Universal alternating-$\sigma$ block obstruction for every $d > 1$

The four-step obstruction extends analytically to every $\mathrm{TY}(A,\chi,\epsilon)$ model with $d = |A| > 1$, for both Frobenius–Schur indicators $\epsilon = \pm 1$, and on the full unconstrained edge space.
Fix one ordinary hexagon $p$ and place $\sigma$ on all six external legs $e_1 = \dots = e_6 = \sigma$. Put Abelian labels $u = (u_1, u_2, u_3) \in A^3$ on rim edges $(1,3,5)$ with $\sigma$ on rim edges $(2,4,6)$, and consider the transition under $B_p^\sigma$ to the opposite alternating grade pattern having Abelian labels $v = (v_1, v_2, v_3) \in A^3$ on rim edges $(2,4,6)$ with $\sigma$ on $(1,3,5)$. All six local vertex checks in Eq. ([S10](#eq-S10)) become $(a,\sigma,\sigma)$ or $(\sigma,a,\sigma)$, which are valid for every $u, v \in A^3$ (spectator vertices outside face $p$ may carry defects at finite $K_v$).
We evaluate Eq. ([S12](#eq-S12)) for $s = \sigma$ directly:
- In Eq. ([S11](#eq-S11)), corner $1$ has $(i_6,i_1,e_1) = (\sigma,u_1,\sigma)$, corner $3$ has $(i_3,e_3,i_2) = (u_2,\sigma,\sigma)$, and corner $5$ has $(e_5,i_4,i_5) = (\sigma,\sigma,u_3)$, so the input normalization triple $(Y_1, Y_3, Y_5)$ evaluates to $(1, 1, \sqrt{d})$. On the output rim $(i'_6, i'_1, e_1) = (v_3, \sigma, \sigma)$, $(i'_3, e_3, i'_2) = (\sigma, \sigma, v_1)$, and $(e_5, i'_4, i'_5) = (\sigma, v_2, \sigma)$, giving $(Y'_1, Y'_3, Y'_5) = (1, \sqrt{d}, 1)$. Their products cancel to $1$, leaving $R = d_\sigma = \sqrt{d}$.
- Substituting $(i_1,i_2,i_3,i_4,i_5,i_6) = (u_1,\sigma,u_2,\sigma,u_3,\sigma)$ and $(i'_1,i'_2,i'_3,i'_4,i'_5,i'_6) = (\sigma,v_1,\sigma,v_2,\sigma,v_3)$ into the six corners $C_1,\dots,C_6$ of Eq. ([S12](#eq-S12)) and applying Eq. ([S6](#eq-S6)) gives
   <a id='eq-S17'></a>
   
   $$
   \begin{aligned}
   C_1 &= \overline{F(v_3, \sigma, u_1; \sigma, \sigma, \sigma)} = \overline{\chi(v_3, u_1)}, \\
   C_2 &= \overline{F(\sigma, u_1, \sigma; v_1, \sigma, \sigma)} = \overline{\chi(u_1, v_1)} = \overline{\chi(v_1, u_1)}, \\
   C_3 &= F(\sigma, u_2, \sigma; v_1, \sigma, \sigma) = \chi(u_2, v_1) = \chi(v_1, u_2), \\
   C_4 &= F(v_2, \sigma, u_2; \sigma, \sigma, \sigma) = \chi(v_2, u_2), \\
   C_5 &= \overline{F(\sigma, \sigma, \sigma; \sigma, u_3, v_2)} = \frac{\epsilon}{\sqrt{d}}\,\chi(u_3, v_2) = \frac{\epsilon}{\sqrt{d}}\,\chi(v_2, u_3), \\
   C_6 &= F(\sigma, \sigma, \sigma; \sigma, u_3, v_3) = \frac{\epsilon}{\sqrt{d}}\,\overline{\chi(u_3, v_3)} = \frac{\epsilon}{\sqrt{d}}\,\overline{\chi(v_3, u_3)}.
   \end{aligned} \tag{S17}
   $$
- The two vacuum bends evaluate to $F(\sigma,\sigma,\sigma;\sigma,v_3,0) = \epsilon/\sqrt{d}$ at edge $6$ and $\overline{F(\sigma,\sigma,\sigma;\sigma,v_2,0)} = \epsilon/\sqrt{d}$ at edge $4$. Since $\epsilon^4 = 1$, the four factors of $\epsilon/\sqrt{d}$ multiply to $1/d^2$.
Multiplying by the Hamiltonian normalization $\sqrt{d}/(2d)$ in Eq. ([S9](#eq-S9)) yields the exact $d^3 \times d^3$ matrix block

<a id='eq-S18'></a>

$$
B_{v,u} \equiv \frac{\sqrt{d}}{2d} \langle v | B_p^\sigma | u \rangle
= \frac{\chi(v_1, u_2 - u_1)\, \chi(v_2, u_2 + u_3)\, \overline{\chi(v_3, u_1 + u_3)}}{2d^2}. \tag{S18}
$$

Because $\chi$ is nondegenerate and $d > 1$, some pair $a, b \in A$ satisfies $\chi(b, a) \neq 1$. Denoting unprimed triples $u \in A^3$ on odd rim edges $(1,3,5)$ (with $\sigma$ on $(2,4,6)$) and primed triples $v' \in A^3$ on even rim edges $(2,4,6)$ (with $\sigma$ on $(1,3,5)$), restricting to $u \in \{(0,0,0), (0,a,0)\}$ and $v' \in \{(0,0,0)', (b,0,0)'\}$ gives the explicit off-diagonal $2\times 2$ submatrix of $B_p$ from $u$-sector to $v'$-sector:

<a id='eq-S19'></a>

$$
\langle v' | B_p | u \rangle_{\text{sub}} = \frac{1}{2d^2}\begin{pmatrix} 1 & 1 \\ 1 & \chi(b,a) \end{pmatrix}. \tag{S19}
$$

Traversing the forward and backward four-step cycle

<a id='eq-S20'></a>

$$
(0,0,0) \longrightarrow (0,0,0)' \longrightarrow (0,a,0) \longrightarrow (b,0,0)' \longrightarrow (0,0,0) \tag{S20}
$$

produces the closed-walk weight $\chi(b,a) / (2d^2)^4 \notin \mathbb{R}_{\ge 0}$ in $B_p$—explicitly $-2^{-12} = -1/4096$ at $d = 2$ and $\omega / 104976$ at $d = 3$ (distinct from Table [S4](#tab-S4)), and multiplied by $J_p^4$ in $-H$ whenever an ordinary face $p$ has $J_p > 0$—establishing an unconditional diagonal sign obstruction on the full edge space for all $d > 1$ and both $\epsilon = \pm 1$.

<a id='sec-S2-C'></a>

### II.C Single-edge rotations, Hadamard mixing, and vertex-preserving product rotations

Can a simple local unitary change of basis on individual edges remove these negative walks? We rule out single-edge rotations, explicit Hadamard rotations on Ising $(0,\psi)$, and all vertex-projector-preserving tensor-product rotations.
First, for Doubled Ising ($A = \mathbb{Z}_2$), Eq. ([S18](#eq-S18)) reads $B_{v,u} = 2^{-3} (-1)^{v^{\mathsf{T}} M u}$ with $M u = (u_1+u_2,\, u_2+u_3,\, u_3+u_1) \pmod 2$. Applying a Hadamard rotation $H = \frac{1}{\sqrt{2}}\left(\begin{smallmatrix}1&1\\1&-1\end{smallmatrix}\right)$ on $(0,\psi)$ on every edge while leaving $\sigma$ fixed keeps all six external legs at $\sigma$ and multiplies the three input and three output Abelian rim slots by $(1/\sqrt{2})^3(1/\sqrt{2})^3 = 2^{-3}$, turning $2^{-3} B_{v,u}$ into the factor $2^{-6}$ in the transformed $u \leftrightarrow v'$ off-diagonal block between bit triples $i, j \in \mathbb{F}_2^3$:

<a id='eq-S21'></a>

$$
\tilde{B}_{j,i} = 2^{-6} \sum_{u,v \in \mathbb{F}_2^3} (-1)^{j\cdot v + v^{\mathsf{T}} M u + i\cdot u}
= 2^{-3} \sum_{u : M u = j} (-1)^{i\cdot u}. \tag{S21}
$$

Restricting rows and columns to $\{000, 011\}$ ($Mu = 000 \implies u \in \{000,111\}$, $Mu = 011 \implies u \in \{001,110\}$) gives the off-diagonal $2\times 2$ minor $\frac{1}{4}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$ connecting the $u$-sector to the $v'$-sector, so closing the walk takes four steps of weight $(1/4)^3 (-1/4) = -4^{-4} < 0$.

<a id='proposition-S1'></a>

> **Proposition S1 (No single-edge local rotation cure).** Fix $J_p > 0$. No unitary rotation $U_e \in U(d+1)$ acting on a single edge $e$ eliminates negative or complex closed walks in Eq. ([S9](#eq-S9)) whenever either (i) the lattice contains a hexagon $p$ with $J_p > 0$ disjoint from edge $e$ (which holds on every ordinary honeycomb torus with $L \ge 3$ and uniform active couplings $J_{p'} > 0$, where $U_e \otimes I_{\neq e}$ commutes directly with $B_p$), or (ii) a negative witness walk on a face $p$ passes through states whose spectator configurations on edges $f \neq e$ uniquely determine the label on edge $e$ within the full support of the plaquette operators (verified exhaustively across every edge of the tested $1\times 1$ and $1\times 2$ Doubled Ising tori and the $2\times 2$ Doubled Fibonacci torus).

*Proof.* In case (i), $[U_e \otimes I_{\neq e}, B_p] = 0$, so the native alternating-$\sigma$ witness on face $p$ survives unchanged with weight $J_p^4 \chi(b,a)/(2d^2)^4$ whenever $J_p > 0$. In case (ii), write any state in the negative closed walk $u_0 \to u_1 \to \dots \to u_\ell = u_0$ as $|a_{u_j}, s_{u_j}\rangle$, where $s_{u_j}$ is the spectator configuration on edges $f \neq e$ and $a_{u_j}$ is the unique label on edge $e$ lying in the plaquette-operator support given $s_{u_j}$. At each step $u_j$, choose an output label $b_{u_j} \in \{0,\dots,d\}$ maximizing $|(U_e)_{a_{u_j}, b_{u_j}}|$ (selected deterministically from $(a_{u_j}, s_{u_j})$ so the rotated cycle closes). Because $B_p$ annihilates $a \neq a_{u_j}$ and $a' \neq a_{u_{j+1}}$ by vertex-admissibility uniqueness, expanding over $(a, a')$ collapses to the single physical transition:

<a id='eq-S22'></a>

$$
\begin{aligned}
\langle b_{u_{j+1}}, s_{u_{j+1}} | (U_e^\dagger \otimes I_{\neq e}) B_p (U_e \otimes I_{\neq e}) | b_{u_j}, s_{u_j} \rangle
&= \sum_{a,a'} (U_e)_{a', b_{u_{j+1}}}^* (U_e)_{a, b_{u_j}} \langle a', s_{u_{j+1}} | B_p | a, s_{u_j} \rangle \\
&= (U_e)_{a_{u_{j+1}}, b_{u_{j+1}}}^*\, \langle a_{u_{j+1}}, s_{u_{j+1}} | B_p | a_{u_j}, s_{u_j} \rangle\, (U_e)_{a_{u_j}, b_{u_j}}.
\end{aligned} \tag{S22}
$$

Multiplying around the closed walk pairs $(U_e)_{a_{u_j}, b_{u_j}}$ with its complex conjugate at every vertex, scaling the original negative or complex closed-walk product by

<a id='eq-S23'></a>

$$
\prod_{j=0}^{\ell-1} \left|(U_e)_{a_{u_j}, b_{u_j}}\right|^2 \ge (d+1)^{-\ell} > 0, \tag{S23}
$$

since unitarity $\sum_b |(U_e)_{a,b}|^2 = 1$ enforces $\max_b |(U_e)_{a,b}|^2 \ge (d+1)^{-1}$. Thus the non-positive closed walk persists for every continuous $U_e \in U(d+1)$. $\square$

<a id='proposition-S2'></a>

> **Proposition S2 (No vertex-projector-preserving product rotation cure for $d > 1$).** For $d > 1$, every tensor-product unitary $\bigotimes_e U_e$ on the full edge Hilbert space that preserves every individual vertex projector $Q_v$ merely permutes and rephases the edge labels $I = A \sqcup \{\sigma\}$, leaving all native closed-walk obstructions intact.

*Proof.* Pick any edge $e$ and a vertex $v$ incident to $e$. Tracing $Q_v$ over the other two edges incident to $v$ yields the one-edge operator $\operatorname{Tr}_{\neq e}(Q_v)$, which is diagonal in the basis $A \sqcup \{\sigma\}$. If edge $e$ carries any Abelian label $a \in A$, the remaining two edges admit $d$ all-Abelian completions $(b, a+b)$ (up to orientation signs) and one $\sigma\sigma$ completion, giving eigenvalue $d+1$. If edge $e$ carries $\sigma$, one of the other two edges must carry $\sigma$ and the other can carry any of the $d$ elements of $A$, giving $2d$ completions. Whenever $d > 1$, $2d \neq d+1$, so commuting with $\operatorname{Tr}_{\neq e}(Q_v)$ forces $U_e$ to block-diagonalize into $\mathbb{C}\sigma \oplus \mathbb{C}[A]$.
Consequently, for any all-Abelian input triple $(a_1, a_2, a_3)$ obeying the fusion law at $v$ (say $a_1 + a_2 = a_3$, adjusting signs analogously at a splitting vertex), each $U_e |a_e\rangle$ lies wholly in $\mathbb{C}[A]$, so the rotated product ket $\bigotimes_{e \ni v} (U_e |a_e\rangle)$ is supported on a Cartesian product $S_1 \times S_2 \times S_3 \subseteq A^3$. Because preserving $Q_v = 1$ forces $S_1 \times S_2 \times S_3 \subseteq \{(x_1,x_2,x_3) : x_1 + x_2 = x_3\}$, fixing any two entries $(x_1, x_2) \in S_1 \times S_2$ uniquely determines $x_3 = x_1 + x_2$, so $|S_3| = 1$. Likewise fixing $(x_1, x_3)$ determines $x_2 = x_3 - x_1$ ($|S_2|=1$) and fixing $(x_2, x_3)$ determines $x_1 = x_3 - x_2$ ($|S_1|=1$). Therefore every $U_e$ maps each basis ket $|a\rangle$ to a single rephased basis ket $\ee^{\ii\phi_e(a)} |\pi_e(a)\rangle$. By Theorem [S1](#theorem-S1), local permutations and rephasings preserve the product of transition phases along every closed walk, leaving the obstructions of Table [S4](#tab-S4) and Eq. ([S18](#eq-S18)) unchanged. $\square$

<a id='sec-S2_qca_nogo'></a>

### II.D What is a QCA, why local 2D diagonalization fails, and how beyond-FDLU schemes work

Having ruled out single-edge and vertex-preserving product rotations, it is natural to step back and ask a foundational question motivated by the structure of exactly solvable lattice models. At the fixed point ($V = 0$, $K_v, J_p > 0$), all vertex and plaquette projectors $\{Q_v, B_p\}$ mutually commute, so there exists a basis change $U$ that diagonalizes the fixed-point Hamiltonian. Under that diagonal basis, the unperturbed Hamiltonian has only diagonal entries and is trivially free of the sign problem. Why, then, can this simple idea not immediately eliminate the sign problem once realistic perturbations such as string tension $V(x)$ are added?
Evaluating a sign-free Hamiltonian by changing basis through a full-space unitary $U$ on $\mathcal{H}_{\mathrm{full}} = \bigotimes_e \mathcal{H}_e$ (possibly enlarged by local ancillary qubits) raises two distinct questions about locality and classical evaluation cost.
1. *Locality preservation (defining a QCA).* A unitary $U$ is called a *quantum cellular automaton (QCA)* when it preserves bounded operator spread: the conjugate $U O U^\dagger$ of every local operator $O$ remains supported within a fixed bounded radius $r = O(1)$ independent of lattice size. Bounded spread is one way to keep local Monte Carlo updates inexpensive, though operators with larger support can still admit efficiently computable matrix elements (and approaches that keep tracked variables unrotated, such as our partial-trace ensemble below, avoid operator conjugation altogether). The simplest subclass of QCAs is a *finite-depth local unitary circuit (FDLU)*, formed by applying finitely many layers of disjoint local unitary gates; a sign problem that cannot be removed by any FDLU is termed an *intrinsic sign problem* [[7]](#ref-SmithGolanRingel2020Intrinsic).
2. *Low classical evaluation cost.* Preserving operator locality alone is not enough for QMC: on a classical computer, each Monte Carlo update must evaluate transition weights and sample updates efficiently. The actual cost depends on how the algorithm evaluates those weights and proposes updates; counting nonzero entries in a fully enumerated operator matrix measures only the cost of explicitly tabulating that operator.
Examining the commuting fixed-point projectors $\{Q_v, B_p\}$ on a torus $T^2$ immediately reveals what is lost by retaining only their eigenvalues and why direct fixed-point diagonalization runs into trouble. First, unlike a trivial atomic insulator, $\{Q_v, B_p\}$ is *not* a complete set of commuting observables on $T^2$. Within the ground-state manifold ($Q_v = B_p = 1$ everywhere), local projectors cannot distinguish topologically degenerate ground states ($\mathrm{GSD} > 1$), which differ only by noncontractible Wilson loops wrapping around the torus. The exact same incompleteness persists in excited sectors: fixing the binary locations $\mathbf{b}$ of $k$ excited plaquettes ($B_p = 0$) within the vertex-admissible subspace $\mathcal{H}_{Q_v=1}$ leaves an internal fusion-tree subspace $\mathcal{H}_{\mathbf{b}}(k)$ whose dimension grows exponentially with $k$—scaling as $2\cdot 3^k + 1 + 6(-1)^k$ in Doubled Ising and as squared Lucas numbers $L_k^2 \sim \varphi^{2k}$ in Doubled Fibonacci (derived via the punctured-torus Verlinde formula in Sec. [VI](#sec-S6); $Q_v=0$ defect configurations such as the $2\times 2$ all-$\sigma$ state sit in separate defect sectors outside those counts). Second, if one relinquishes strict bounded-spread locality and applies a sequential $F$-move circuit $U_{\mathrm{diag}}$ that diagonalizes $\{Q_v, B_p\}$ along a fusion tree, generic local perturbations fail to commute with $B_p$ and couple states across these exponentially large blocks. On the $2\times 2$ Doubled Fibonacci torus, conjugating a single-edge string tension $P_e = |1\rangle_e\langle 1|_e$ directly mixes distinct excitation sectors ($k=0 \leftrightarrow k=2$, Sec. [VI](#sec-S6)). In a separate one-dimensional fusion-tree sweep, the conjugated vacuum bond projector $P_0 = |0\rangle\langle 0|_{b_0}$ has $\nnz(\tilde{P}_0) = O((1+\sqrt{2})^L)$ nonzero entries, with $48.78\%$ of the counted entries negative at $L = 16$ (Sec. [VI](#sec-S6) and Table [S14](#tab-S14)). Contracting a single entry $(\tilde{P}_0)_{cc'}$ along that chain costs $O(L)$ operations; the total nonzero count measures only the size of an explicit operator table (even a single-site Pauli $X$ tensored with identities across $L$ qubits carries $2^L$ nonzero entries).
On the other hand, if we insist strictly on bounded-spread 2D locality on $\mathcal{H}_{\mathrm{full}}$, topological order creates an exact structural barrier. Intuitively, if a bounded-spread QCA mapped two degenerate topological ground states on a torus onto two distinct classical computational product states $|s\rangle \neq |t\rangle$, those two product configurations would have to differ on at least one lattice site $i$. Pulling the single-site projector $D_i = |s_i\rangle\langle s_i|_i \otimes I_{\neq i}$ back through $U^\dagger$ would then produce a strictly local operator $O = U^\dagger D_i U$ supported inside a small disk of diameter $2r$ capable of distinguishing the two topological ground states—directly violating topological local indistinguishability [[5]](#ref-BravyiHastingsMichalakis2010TQO)! Making this physical intuition completely precise yields an unconditional no-go theorem on the full Hilbert space:

<a id='proposition-S3'></a>

> **Proposition S3 (No bounded-spread full-space diagonalizer on $T^2$).** Let $H$ on $\mathcal{H}_{\mathrm{full}} = \bigotimes_x \mathcal{H}_x$ have ground-space projector $P$ with $\operatorname{rank}(P) > 1$ obeying topological local indistinguishability [[5]](#ref-BravyiHastingsMichalakis2010TQO), $P O P = c(O) P$, for every operator $O$ supported on a disk of diameter $< d_{\mathrm{code}}$. Then no unitary $U$ on $\mathcal{H}_{\mathrm{full}}$ whose inverse $U^\dagger$ has uniform spread $r < d_{\mathrm{code}}/2$ can make $U H U^\dagger$ diagonal in a computational product basis $\{|s\rangle\}$.

*Proof.* Suppose $U H U^\dagger$ is diagonal in $\{|s\rangle\}$. Then $P' = U P U^\dagger$ is diagonal in $\{|s\rangle\}$ and has rank $> 1$, so at least two diagonal entries equal $1$, giving two distinct product states $|s\rangle \neq |t\rangle$ in the support of $P'$ differing at some site $i$ ($s_i \neq t_i$). Let $D_i = |s_i\rangle\langle s_i|_i \otimes I_{\neq i}$ and define $|\psi_s\rangle = U^\dagger |s\rangle$, $|\psi_t\rangle = U^\dagger |t\rangle$ (so $P|\psi_s\rangle = |\psi_s\rangle$ and $P|\psi_t\rangle = |\psi_t\rangle$). Because $U^\dagger$ has spread $r$, $O \equiv U^\dagger D_i U$ is supported inside a disk of diameter $\le 2r < d_{\mathrm{code}}$ centered at $i$. Applying $P O P = c(O) P$ gives $1 = \langle s | D_i | s \rangle = \langle \psi_s | P O P | \psi_s \rangle = c(O)$ and $0 = \langle t | D_i | t \rangle = \langle \psi_t | P O P | \psi_t \rangle = c(O)$, a contradiction. $\square$
The same contradiction extends directly to any degenerate low-energy band obeying $\|P O P - c(O) P\| = o(1)$ as $L \to \infty$, and Proposition [S3](#proposition-S3) is machine-checked in Lean 4 (`TY.diagonalization_no_go`, Table [S15](#tab-S15)). Relaxing full diagonalization to merely asking for a *locally stoquastic* Hamiltonian (whose off-diagonal elements are non-positive, such as the untwisted Toric Code) still does not escape the 2D QCA wall. First, Freedman and Hastings [[6]](#ref-FreedmanHastings2020QCA) proved that under bounded-geometry assumptions (allowing stabilization by local product ancillas), every strictly locality-preserving bosonic QCA on $\mathcal{H}_{\mathrm{full}}$ in two spatial dimensions stably decomposes into an FDLU followed by a lattice coordinate shift, $U \simeq V_{\mathrm{FDLU}} \circ \Pi$. Since a site permutation $\Pi$ merely relabels classical product states and leaves closed-walk weights invariant, any 2D full-space QCA offers no extra power beyond an FDLU. Second, Smith, Golan, and Ringel [[7]](#ref-SmithGolanRingel2020Intrinsic) proved under local-basis and symmetry-preserving assumptions that making a 2D topological Hamiltonian locally stoquastic via an FDLU forces the topological spin multiset $\{\theta_a\}$ (the $2\pi$ self-rotation phases of the emergent anyons) to form a union of complete sets of roots of unity (proven rigorously for Abelian nonchiral orders, and extended to non-Abelian orders such as Doubled Fibonacci in Sec. VII.B of Ref. [[7]](#ref-SmithGolanRingel2020Intrinsic) under their universal wave-function-overlap conjecture), while Seo, You, Kim, and Cho [[8]](#ref-SeoYouKimCho2025GaussSum) derived Gauss-sum criteria on the modular braiding and twist matrices $(S,T)$ (noting explicitly that Doubled Ising and Doubled Fibonacci lie outside the proven scope of their Gauss-sum theorem [[8]](#ref-SeoYouKimCho2025GaussSum)). Thus, wherever these FDLU hypotheses hold and the topological order violates the corresponding necessary spin-set or Gauss-sum conditions, local stoquastic QCA cures fail within that framework; independently, $\sqrt{d}\notin\mathbb{Z}$ places non-Abelian $\mathrm{TY}(\mathbb{Z}_d,\chi,\epsilon)$ outside finite-group twisted quantum doubles $\mathcal{D}^\omega(G)$ (finite-group gauge theories obtained by gauging a $(2+1)$D symmetry-protected topological phase with response $\omega$, Sec. [V](#sec-S5)), while Proposition [S3](#proposition-S3) unconditionally excludes bounded-spread diagonalizers.
Understanding why both fixed-point diagonalization and FDLUs fail immediately points to the ways forward. Escaping this two-dimensional QCA barrier while keeping classical Monte Carlo evaluation cheap requires relaxing at least one assumption of the full-space theorem (summarized across five structural regimes in Table [S5](#tab-S5)):
1. *Subspace-restricted nonlocal phase unitaries ($\tilde{U}$ and Morita circuits).* Working in the gauge Hilbert space of a twisted quantum double $\mathcal{D}^\omega(G)$ (allowing conserved static magnetic-flux sectors with locally frozen plaquette flips, and adding a finite-energy Gauss-law term in its Double Semion benchmark [[10, Sec. V–VI, App. D]](#ref-Shackleton2026TQD)) without maintaining full-space locality on $\mathcal{H}_{\mathrm{full}}$, Shackleton [[10]](#ref-Shackleton2026TQD) constructs a *globally nonlocal* diagonal gauge-phase unitary $\tilde{U}$ (Sec. [V](#sec-S5) examines a possible extension using the depth-3 Morita circuit of Lootens *et al.* [[27]](#ref-LootensVancraeynestSchuchVerstraete2022Morita)). This concrete example demonstrates how transformations beyond FDLUs can still keep classical QMC evaluation cheap: inside the flat gauge subalgebra, diagonal electric operators commute trivially with $\tilde{U}$ (zero mapping cost), while the topological phase factors dressing local vertex moves $A_v^g$ cancel along contractible paths by 3D spacetime path-independence (cobordism invariance, $O(1)$ per step). On a closed torus, however, this construction encounters nontrivial 3D torus Berry-like phases (holonomy invariants $\Phi_\omega(a,b,c)$) at $E_0 + 1$ for anomalous three-cycle $\mathbb{Z}_2^3$ Type-III twists (Sec. [V](#sec-S5)), keeps magnetic fluxes static on plaquette-flip updates, and remains confined to finite-group doubles carrying integer anyon dimensions [[11]](#ref-Ostrik2003ModuleCategories).
2. *Conserved-sector partial-trace QMC (this work).* Without constructing any explicit local basis rotation $U O U^\dagger$ on $\mathcal{H}_{\mathrm{full}}$, Sec. [III](#sec-S3) tracks only the coarse binary grade $x_e \in \{0,1\}$ and traces out unseen internal $A$-labels analytically within conserved vertex-defect and Abelian-flux symmetry sectors $(q,\eta)$ across the full $(d+1)^E$ edge space. Because local (bounded-range) binary-grade potentials $V(x)$ and local grade observables depend solely on the tracked variables $x_e$, each Monte Carlo update incurs $O(1)$ local energy evaluation directly in the worldline ensemble without any operator conjugation, while each sector trace reduces deterministically to a fiber dimension evaluated in $O(d^2 N)$ operations. Even though Sec. [III.D](#sec-S3_fdlu) proves via non-decaying loop correlators that no FDLU or 2D QCA on $\mathcal{H}_{\mathrm{full}}$ can realize the underlying permutation basis, this strategy solves the entire infinite $\mathrm{TY}(A,\chi,\epsilon)$ family with arbitrary real $A$-symmetric potentials $V(x)$ at arbitrary $T$ and finite $K_v$. Perturbations that explicitly break $A$-charge conservation or dynamically proliferate $\sigma$-vortices in non-TY theories such as Doubled Fibonacci lie outside this symmetry reduction (Sec. [VI](#sec-S6)).
3. *Higher spatial dimension (3D).* Because the Freedman–Hastings $\mathrm{FDLU}\times\text{shift}$ collapse holds strictly in two spatial dimensions, three dimensions permit genuine unconstrained non-FDLU Clifford QCAs with $O(1)$ local operator maps on $\mathcal{H}_{\mathrm{full}}$, opening another distinct beyond-FDLU mechanism beyond the scope of the 2D no-go barrier.

<a id='tab-S5'></a>

**Table S5.** Comparison of the five structural regimes for QMC simulation of two- and three-dimensional topological phases across Hilbert-space scope, classical per-step evaluation cost, cured perturbation families, and exact obstructions.

| Regime & class | Hilbert-space / algebra scope | Classical cost | Cured perturbations | Exact obstruction / boundary |
| --- | --- | --- | --- | --- |
| FDLU $\times$ shift / unconstrained 2D QCA [[6]](#ref-FreedmanHastings2020QCA), [[7]](#ref-SmithGolanRingel2020Intrinsic), [[8]](#ref-SeoYouKimCho2025GaussSum) | Full local space $\mathcal{H}_{\mathrm{full}}$ with $O(1)$ spread | $O(1)$ local map | Abelian toric/quantum-double fixed points and stoquastic group-basis electric perturbations in untwisted $\mathcal{D}(G)$ | Prop. [S3](#proposition-S3) unconditionally forbids $T^2$ diagonalizers; FDLU spin/Gauss-sum criteria exclude many stoquastic cures under local-basis hypotheses (Ising/Fibonacci unproved in Ref. [[8]](#ref-SeoYouKimCho2025GaussSum)), and $\sqrt{d}\notin\mathbb{Z}$ lies outside $\mathcal{D}(G)$ |
| Gauge SSE and proposed Morita extension [[10]](#ref-Shackleton2026TQD), [[27]](#ref-LootensVancraeynestSchuchVerstraete2022Morita) | Static magnetic-flux sectors, including nonflat sectors in Double Semion | $0$ map / $O(1)$ local | Diagonal electric condensation ($\delta_{g\in H}$) on $\Phi_\omega \equiv +1$ classes | Type-III $\mathbb{Z}_2^3$ has negative flat-sector vertex walks on $T^2$ (Sec. [V](#sec-S5)); Double Semion allows finite-energy Gauss defects; all finite-group doubles have integer anyon dimensions [[11]](#ref-Ostrik2003ModuleCategories) |
| Partial-trace QMC (all TY, this work) | Full $(d+1)^E$ edge space across all $(q,\eta)$ sectors | $O(1)$ local $V(x)$ / $O(d^2 N)$ fiber | Arbitrary local real grade-only $V(x)$, finite $K_v$, and finite $T$ for all $\mathrm{TY}(A,\chi,\epsilon)$ | Requires conserved $A$-charge and $A$-symmetric (grade-only) $V(x)$; excludes $A$-mixing perturbations and non-TY defects |
| Sequential $F$-circuits / MERA (Fibonacci) [[23]](#ref-ChenDuaHermeleStephenTantivasadakarnVanhoveZhao2024SQC), [[24]](#ref-KoenigReichardtVidal2009ER) | Fusion trees in $\mathcal{H}_{Q_v=1}$; exact MERA removal requires $B_p = 1$ on each removed face | $O(L)$ single-entry contraction; $O((1+\sqrt{2})^L)$ to $\exp(\sqrt{N})$ matrix support | Fixed-syndrome zero-perturbation / small-cluster checks | Non-Clifford branching couples $P_e$ across $k=0\leftrightarrow 2$ ($2\times 2$) and gives $\tilde{P}_0$ $O((1+\sqrt{2})^L)$ nonzeros ($48.78\%$ negative among nonzeros at $L=16$; $L_k^2 \sim \varphi^{2k}$, Sec. [VI](#sec-S6)) |
| Unconstrained 3D Clifford QCAs | Full 3D spin space $\mathcal{H}_{\mathrm{full}}$ (beyond 2D Freedman–Hastings) | $O(1)$ Pauli word map | Coupled gauge-Higgs and perturbed 3D Walker–Wang interactions | Outside 2D Freedman–Hastings regime (outside 2D scope; reported separately) |

<a id='sec-S3'></a>
## Sec. III. Non-Negative Finite-$T$, Finite-$K_v$ SSE, Fiber Counting, Torus Trace, and FDLU Obstruction

This section presents the analytical core of our partial-trace QMC method in self-contained detail. The guiding physical idea mirrors determinant QMC for interacting fermions: we keep only the binary variable $x_e \in \{0,1\}$ recording whether each bond carries an Abelian string or a $\sigma$ defect, and analytically sum out all internal Abelian labels inside conserved symmetry blocks. We first prove that every closed imaginary-time history falls into just two global branches—either a nonnegative block dimension $m(x_0,\eta,q) \ge 0$ or the universal all-odd torus trace $\Tr(W) = +d$ fixed by topological ground-state degeneracy. We then show how Fourier expanding the vertex and flux projectors reduces $m(x_0,\eta,q)$ on arbitrary defect-containing lattices to a spanning-tree propagation computable in $O(d^2 N)$ steps, and verify via non-decaying loop correlators that no 2D FDLU can realize this exact representation locally.

<a id='sec-S3-A'></a>

### III.A Conserved character sectors and the continuous-time partition function

We now show step by step how measuring only the binary grade $x = (x_e)_{e=1}^E \in \mathbb{F}_2^E$ and tracing out the unobserved Abelian degrees of freedom yields a strictly non-negative stochastic series expansion on the full $(d+1)^E$-dimensional edge Hilbert space of an ordinary connected honeycomb torus for arbitrary finite real $K_v$, $J_p \ge 0$, both indicators $\epsilon = \pm 1$, and any real grade-only potential $V(x)$ (with $B_p^s$ zero-extended outside local vertex-valid support $D_p = 1$, including $B_p^0 = D_p$). Notice the sharp separation between positivity and computational complexity: positivity of the worldline measure holds for every real $V(x)$, whereas efficient simulation additionally requires a fast way to evaluate the weight contribution of $V(x)$ along the history. Bounded-range locality provides one mechanism, and certain collective potentials provide another: for example, the infinite-range coupling $V(x) = (\sum_e x_e)^2$ still lets a six-edge flip update the energy in $O(1)$ arithmetic operations simply by maintaining the running total $\sum_e x_e$. Meanwhile, the rank bound below gives no general bound on autocorrelation times.
First, collect the exact commuting symmetries of the Hamiltonian ([S9](#eq-S9)). Fix a binary assignment $q = (q_v) \in \{0,1\}^{N_v}$ of the vertex projectors $\{Q_v\}$, and define the set of *good faces* whose six boundary vertices all pass:

<a id='eq-S24'></a>

$$
G = \{p : q_v = 1 \text{ for every } v \in \partial p\}. \tag{S24}
$$

On any good face $p \in G$, the Abelian loop operators satisfy $B_p^a B_p^b = B_p^{a+b}$ and $(B_p^a)^\dagger = B_p^{-a}$, forming a unitary representation of $A$. Because all $B_p^a$ commute with one another across distinct faces, with $Q_v$, and with $x_e$ (Abelian loops never change $\sigma$-grades), we simultaneously diagonalize them using the orthogonal character projectors

<a id='eq-S25'></a>

$$
\Pi_{p,\eta_p} = \frac{1}{d} \sum_{a \in A} \overline{\eta_p(a)}\, B_p^a \qquad (p \in G), \tag{S25}
$$

indexed by group characters $\eta_p \in \widehat{A} \equiv \Hom(A, U(1))$ (for a cyclic group $A = \mathbb{Z}_d$, these are simply the discrete Fourier modes $\eta_p(a) = \ee^{2\pi\ii k_p a / d}$ with $k_p \in \{0,\dots,d-1\}$, where the trivial character $\eta_p = 1$ means zero Abelian flux). On a state carrying character $\lambda_p$, $\Pi_{p,\eta_p}$ evaluates to $d^{-1}\sum_{a\in A}\overline{\eta_p(a)}\lambda_p(a) = \delta_{\eta_p,\lambda_p}$. On a bad face ($p \notin G$), $B_p^s = 0$ for every $s \in I$, so no character needs to be specified. Thus the full edge Hilbert space decomposes orthogonally into *grade fibers*

<a id='eq-S26'></a>

$$
\mathcal{H}_{\mathrm{full}} = \bigoplus_{q \in \{0,1\}^{N_v}} \bigoplus_{\eta \in \widehat{A}^G} \bigoplus_{x \in \mathbb{F}_2^E} \mathcal{H}_{x,\eta,q}, \qquad
m(x,\eta,q) \equiv \dim \mathcal{H}_{x,\eta,q} \in \mathbb{Z}_{\ge 0}. \tag{S26}
$$

Next, split each plaquette operator $B_p$ in Eq. ([S9](#eq-S9)) into its Abelian and noninvertible parts:

<a id='eq-S27'></a>

$$
B_p = \frac{P_p + T_p}{2}, \qquad
P_p \equiv \frac{1}{d}\sum_{a \in A} B_p^a, \qquad
T_p \equiv \frac{B_p^\sigma}{\sqrt{d}}. \tag{S27}
$$

By the fusion rule $\sigma \otimes \sigma = \bigoplus_{a \in A} a$ and self-duality $\bar{\sigma} = \sigma$, we have

<a id='eq-S28'></a>

$$
T_p^2 = \frac{1}{d}(B_p^\sigma)^2 = \frac{1}{d}\sum_{a \in A} B_p^a = P_p, \qquad
T_p^\dagger = T_p. \tag{S28}
$$

On a bad face ($p \notin G$), both $P_p$ and $T_p$ vanish. On a good face ($p \in G$), $P_p = \Pi_{p,1}$ projects onto the trivial character $\eta_p \equiv 1$. For any vector $|u\rangle$ with $\eta_p \neq 1$, $\| T_p |u\rangle \|^2 = \langle u | T_p^2 | u \rangle = \langle u | P_p | u \rangle = 0$, so $T_p |u\rangle = 0$. Define the set of *active faces* for sector $(q,\eta)$:

<a id='eq-S29'></a>

$$
D = \{p \in G : \eta_p = 1\}. \tag{S29}
$$

On the sector subspace $\bigoplus_x \mathcal{H}_{x,\eta,q}$, every active operator $T_p$ ($p \in D$) satisfies $T_p^2 = P_p = \Pi_{p,1} = I$ and $T_p^\dagger = T_p$, and all active $T_p$ commute mutually. Moreover, because $a \otimes \sigma = \sigma$ and $\sigma \otimes \sigma = \bigoplus_a a$, applying $T_p$ toggles all six rim grades around face $p$:

<a id='eq-S30'></a>

$$
T_p : \mathcal{H}_{x,\eta,q} \xrightarrow{\;\sim\;} \mathcal{H}_{x + \partial p,\, \eta,\, q}, \tag{S30}
$$

where $\partial p \in \mathbb{F}_2^E$ is the binary indicator of the six rim edges of $p$ and addition is modulo $2$. Being unitary between fibers, $T_p$ proves that $m(x,\eta,q)$ is constant along each orbit of active face flips, even though distinct orbits may carry different fiber dimensions.
Setting $\Gamma_p = J_p / 2 \ge 0$ and $C(q,\eta) = \sum_v K_v q_v + \sum_{p \in D} \Gamma_p$, the negative Hamiltonian restricted to block $(q,\eta)$ takes the form

<a id='eq-S31'></a>

$$
-H|_{q,\eta} = C(q,\eta) - V(x) + \sum_{p \in D} \Gamma_p T_p. \tag{S31}
$$

To form the discrete SSE [[2]](#ref-Sandvik1999SSE), write $V(x) = \sum_b v_b(x)$ and choose shifts $c_b \ge \max_x v_b(x)$ (a single global shift suffices in finite volume). Expanding $\Tr(\ee^{-\beta H}) = \sum_{q,\eta} \ee^{\beta(C - \sum_b c_b)} \sum_{M=0}^\infty \frac{\beta^M}{M!} \Tr((-H - C + \sum_b c_b)^M)$ and inserting a resolution of identity over grades $x_0, \dots, x_{M-1}$ gives the discrete SSE weight of an $M$-step operator string containing $n$ active flips and $M - n$ diagonal insertions:

<a id='eq-S32'></a>

$$
\rho_{\mathrm{disc}} = \ee^{\beta(C - \sum_b c_b)} \frac{\beta^M}{M!}
\prod_{j\text{ diag.}} \bigl[c_{b_j} - v_{b_j}(x_{j-1})\bigr]
\prod_{j\text{ flip}} \Gamma_{p_j}\; \mathcal{M}, \qquad
\mathcal{M} = \Tr_{\mathcal{H}_{x_0,\eta,q}}\!\left(\prod_{j\text{ flip}} T_{p_j}\right). \tag{S32}
$$

To pass to continuous imaginary time, rewrite $\frac{\beta^M}{M!} = \int_{0 < \tau_1 < \dots < \tau_M < \beta} \dd^M\tau$. Fixing the $n$ ordered flip times $0 < t_1 < \dots < t_n < \beta$ leaves $n+1$ constant-grade intervals of duration $\Delta t_r = t_{r+1} - t_r$ ($t_0 \equiv 0$, $t_{n+1} \equiv \beta$). Summing independently over the number $m_r \ge 0$ of diagonal insertions within each interval $\Delta t_r$ exponentiates the constant diagonal factor,

<a id='eq-S33'></a>

$$
\sum_{m_r = 0}^{\infty} \frac{(\Delta t_r)^{m_r}}{m_r!} \left(\sum_b c_b - V(x_r)\right)^{m_r}
= \exp\!\left[\Delta t_r \left(\sum_b c_b - V(x_r)\right)\right], \tag{S33}
$$

whose product over $r = 0, \dots, n$ cancels $\ee^{-\beta \sum_b c_b}$ and yields the continuous-time path-integral weight (with respect to $\prod_{j=1}^n \dd t_j$, where $n$ now counts flips only):

<a id='eq-S34'></a>

$$
\rho_{\mathrm{cont}} = \ee^{\beta C - \int_0^\beta V(x(t))\,\dd t}\, \mathcal{M} \prod_{j=1}^n \Gamma_{p_j}. \tag{S34}
$$

At $\beta = 0$, only $n = 0$ survives and $\sum_{x,\eta,q} m(x,\eta,q) = (d+1)^E$. Notice that Eq. ([S34](#eq-S34)) depends only on $V(x(t))$ evaluated along the sampled trajectory and needs no global upper bound $\max_x v_b(x)$.
Now examine the internal trace factor $\mathcal{M}$. If the final grade $x(\beta) = x_0 + \sum_{p \in D} k_p \partial p \pmod 2$ differs from $x_0$, $\mathcal{M} = 0$ by orthogonality of distinct grade fibers. Otherwise, let $k_p \in \{0,1\}$ denote the parity of the number of times face $p$ flips (setting $k_p = 0$ for $p \notin D$). Grade closure requires

<a id='eq-S35'></a>

$$
\sum_{p} k_p \partial p \equiv 0 \pmod{2}. \tag{S35}
$$

On a connected honeycomb torus without folded faces (every edge belongs to two distinct faces $p$ and $p'$), the edge coefficient of $\sum_p k_p \partial p$ is $k_p + k_{p'} \pmod 2$, forcing $k_p = k_{p'}$ across every edge. Connectivity of the dual lattice therefore forces $k_p$ to be spatially constant: either $k_p = 0$ for every face, or $k_p = 1$ for every face. Because active operators $T_p$ are commuting involutions ($T_p^2 = I$), pair cancellation yields exactly two trace sectors:

<a id='eq-S36'></a>

$$
\mathcal{M} = \begin{cases}
m(x_0,\eta,q), & k_p = 0 \text{ for every } p, \\
\Tr_{\mathcal{H}_{x_0,1,1}}(W), \quad W \equiv \prod_{p} T_p, & k_p = 1 \text{ for every } p.
\end{cases} \tag{S36}
$$

Notice that the second branch can only occur when *every* face on the torus is active, meaning $q_v = 1$ at every vertex and $\eta_p = 1$ on every face.

<a id='sec-S3_counting'></a>

### III.B Polynomial $O(d^2 N)$ fiber counting with unresolved vertex defects

A crucial practical requirement for full Hilbert-space simulation at finite $K_v$ is evaluating the fiber dimension $m(x,\eta,q)$ deterministically in polynomial time for any grade $x$, good-face characters $\eta$, and vertex outcomes $q$. Fix $x \in \mathbb{F}_2^E$ and let $E_0$ be the set of even edges ($x_e = 0$), which carry group labels $z = (z_e)_{e \in E_0} \in A^{E_0}$. Inspecting the fusion rules ([S1](#eq-S1)) at each vertex:
- Any vertex incident to one or three $\sigma$ edges automatically fails ($Q_v = 0$). If $q_v = 1$ at such a vertex, then $m(x,\eta,q) = 0$ immediately.
- Any vertex incident to two $\sigma$ edges automatically passes ($Q_v = 1$) for every label on its lone even edge. If $q_v = 0$ there, $m(x,\eta,q) = 0$.
- Let $V_0$ denote the set of all-even vertices (three even incident edges). Writing $\delta_v(z) \in A$ for the oriented group divergence at $v$ (sum of outgoing labels minus incoming labels), the test is $\delta_v(z) = 0$ when $q_v = 1$ and $\delta_v(z) \neq 0$ when $q_v = 0$. Notice that for $d > 2$, a single binary defect $q_v = 0$ sums all $d - 1$ nonzero charges $\delta_v(z) \in A \setminus \{0\}$.

#### Abelian plaquette loops as finite-group shift-times-clock operators

For each good face $p \in G$ and $a \in A$, substitute $s = a$ into the LLB kernel ([S12](#eq-S12)). Since $d_a = 1$ and shifting by $a \in A$ preserves Abelian versus $\sigma$ type ($d_{i'_j} = d_{i_j}$ on every rim edge), Eq. ([S11](#eq-S11)) reduces immediately to $R = 1$. Likewise, both vacuum bends $F(i_6, a, -a; i_6, i'_6, 0)$ and $\overline{F(i_4, a, -a; i_4, i'_4, 0)}$ equal $1$ even when $i_6 = \sigma$ or $i_4 = \sigma$ because the ordered inputs $(i, a, -a)$ carry Abelian labels in slots $2$ and $3$: all-Abelian inputs give unity, and $(\sigma, a, -a)$ also has unit amplitude in the gauge of Eq. ([S6](#eq-S6)) (whereas the ordering $(a, \sigma, -a)$ can carry the phase $\chi(a, -a)$). Around the rim edges $(i_1,\dots,i_6)$ with branchings ([S10](#eq-S10)), clockwise orientation on $(1,2,3)$ versus counterclockwise orientation on $(4,5,6)$ forces $i'_j = i_j - a$ on even rim edges $j \in \{1,2,3\}$, $i'_j = i_j + a$ on even rim edges $j \in \{4,5,6\}$, and leaves $\sigma$ rim edges unchanged. At each corner $C_j$ for $s = a \in A$, the Abelian loop label $a$ or $\bar{a}$ sits in slot $1$ ($C_2, C_3$), slot $2$ ($C_1, C_4$), or slot $3$ ($C_5, C_6$), while the two adjoining rim edges $(i_{j-1}, i_j)$ and their shifted partners $(i'_{j-1}, i'_j)$ preserve their $\sigma$-grades. Matching slot-by-slot against the three non-unit families in Eq. ([S6](#eq-S6)) eliminates the third family ($F(\sigma,\sigma,\sigma;\sigma,u,v)$) completely and leaves only $F(u,\sigma,v;\sigma,\sigma,\sigma) = \chi(u,v)$ (for slots $1$ and $3$) and $F(\sigma,v,\sigma;u,\sigma,\sigma) = \chi(v,u)$ (for slot $2$), both of which require every remaining non-external slot of the corner to carry $\sigma$. Therefore, whenever one adjoining rim edge carries $\sigma$ and the other carries $b \in A$, the external leg is forced to be $\sigma$ and the resulting $F$-symbol equals $+1$ (for instance, at $C_2$ with $i_1 = \sigma$ and $i_2 = b \in A$, we have $i'_1 = \sigma$, $i'_2 \in A$, and $e_2 = \sigma$, yielding $F(\bar{a}, \sigma, \sigma; i'_2, \sigma, b)$, which lies outside all three families of Eq. ([S6](#eq-S6))). Consequently, $C_j$ can differ from $+1$ only when both adjoining rim edges carry $\sigma$, in which case the external leg $e_j$ must be an even edge ($x_{e_j} = 0$) and $C_j = \chi(a, e_j)^{\pm 1}$ (which still equals $+1$ when $a = 0$ or $e_j = 0$). Evaluating the six rows of $C_1,\dots,C_6$ directly from Eq. ([S6](#eq-S6)) gives:

<a id='eq-S37'></a>

$$
\overline{\chi(-a,e_1)},\quad
\overline{\chi(-a,e_2)},\quad
\chi(-a,e_3),\quad
\chi(-a,e_4),\quad
\overline{\chi(e_5,a)},\quad
\chi(e_6,a), \tag{S37}
$$

so the external-leg characters enter with exact exponents $(+1,+1,-1,-1,-1,+1)$ on $\chi(a,e_j)$ whenever corner $j$ has two $\sigma$ rim edges. Thus, on the all-even-edge space $\mathbb{C}[A^{E_0}]$, we define the bare shift-times-clock operator

<a id='eq-S38'></a>

$$
U_p(a) |z\rangle = L_p(a; z)\, |z + t_p(a)\rangle, \tag{S38}
$$

where $t_p(a) \in A^{E_0}$ applies the signed shift above on even rim edges and $L_p(a; z) \in U(1)$ is the product of external-leg characters at corners bordered by two $\sigma$ rim edges.
Extend $U_p(a)$ from good admissible states to the entire unconstrained space $\mathbb{C}[A^{E_0}]$. Notice that $t_p(a)$ has zero divergence at every all-even vertex $v \in V_0$, and $U_p(a) U_p(b) = U_p(a+b)$ because the clock $L_p$ sits only on external legs disjoint from the shifted rim. For two distinct faces $p, p' \in G$, shifting the argument of a character multiplies it by a constant phase, so the group commutator $U_p(a) U_{p'}(b) U_p(-a) U_{p'}(-b)$ is a scalar phase times the identity on $\mathbb{C}[A^{E_0}]$. Restricting to the subspace where every $v \in V_0$ has $\delta_v(z) = 0$—which is nonempty since it contains the all-zero assignment $z = 0$—places us inside the physical support where $U_p(a)$ and $U_{p'}(b)$ represent $B_p^a$ and $B_{p'}^b$, which commute. Hence that scalar commutator phase equals $1$, proving that all bare operators $\{U_p(a)\}_{p \in G}$ commute on the entire unconstrained space $\mathbb{C}[A^{E_0}]$ even in the presence of arbitrary all-even vertex defects.

#### Fourier expansion of binary vertex tests and the kernel sum

Because $\chi$ is nondegenerate, $u \mapsto \chi(u,\cdot)$ identifies $A$ with $\widehat{A}$, so the spectral projector onto $\delta_v(z) = 0$ is $\mathbf{1}_{Q_v = 1} = \frac{1}{d}\sum_{u \in A} \chi(u, \delta_v(z))$. Subtracting this from the identity gives $\mathbf{1}_{Q_v = 0}$, unifying the binary spectral projector $\mathbf{1}_{Q_v = q_v}$ for both outcomes $q_v \in \{0,1\}$ at every all-even vertex $v \in V_0$ as

<a id='eq-S39'></a>

$$
\mathbf{1}_{Q_v = q_v} = \frac{1}{d} \sum_{u \in A} \kappa_v(u)\, \chi(u, \delta_v(z)), \qquad
\kappa_v(u) = \begin{cases}
1, & q_v = 1, \\
d\,\mathbf{1}_{u=0} - 1, & q_v = 0,
\end{cases} \tag{S39}
$$

where $E_0$ denotes the set of even edges ($|E_0|$ is the number of even edges). Assuming the deterministic compatibility conditions at non-$V_0$ vertices (odd-$\sigma$ failure and two-$\sigma$ automatic passage) have already been verified for $(x, q)$, let $Z(u) |z\rangle = \prod_{v \in V_0} \chi(u_v, \delta_v(z)) |z\rangle$ denote the total vertex clock for $u = (u_v)_{v \in V_0} \in A^{V_0}$. Fix an ordering of the faces in $G$, and for each parameter tuple $(a,u) \in A^G \times A^{V_0}$ form the product operator

<a id='eq-S40'></a>

$$
K(a,u) = Z(u) \prod_{p \in G} U_p(a_p). \tag{S40}
$$

Its total shift is $\sum_{p \in G} t_p(a_p) \in A^{E_0}$ and its total clock (after shifting $z$ and collecting the $z$-independent offset phase) is the character $z \mapsto \prod_{v \in V_0} \chi(u_v, \delta_v(z)) \prod_{p \in G} L_p(a_p; z)$ on $A^{E_0}$. Let $R_0 \le A^G \times A^{V_0}$ be the simultaneous kernel of both homomorphisms (the subgroup where total shift vanishes and total clock is identically $+1$). If the total shift is nonzero, $K(a,u)$ has zero diagonal entries and $\Tr K(a,u) = 0$. If the total shift vanishes while the total clock is nontrivial ($\not\equiv 1$), $\Tr K(a,u) = 0$ by character orthogonality on $A^{E_0}$. On $R_0$, $K(a,u)$ acts as a single scalar phase $c(a,u) \in U(1)$ times the identity on $\mathbb{C}[A^{E_0}]$, giving $\Tr K(a,u) = d^{|E_0|} c(a,u)$. Expanding all projectors $\prod_{p \in G} \Pi_{p,\eta_p} \prod_{v \in V_0} \mathbf{1}_{Q_v = q_v}$ in Eqs. ([S25](#eq-S25)) and ([S39](#eq-S39)) yields the exact fiber-dimension trace formula

<a id='eq-S41'></a>

$$
m(x,\eta,q) = d^{|E_0| - |G| - |V_0|} \sum_{(a,u) \in R_0} c(a,u) \prod_{p \in G} \overline{\eta_p(a_p)} \prod_{v \in V_0} \kappa_v(u_v). \tag{S41}
$$

To evaluate $c(a,u)$ on $R_0$, start at $|z = 0\rangle$ and apply $K(a,u)$ from right to left: because every $t_p(a_p)$ preserves every divergence $\delta_v$, each shift leaves $\delta_v(z) = 0$ invariant (so $Z(u)$ acts trivially as $1$ at every step along the path from $|0\rangle$ back to $|0\rangle$), and one simply multiplies each face clock $L_p(a_p; z)$ at the intermediate label $z$ *before* applying $t_p(a_p)$. Equivalently, acting with $(t,L,c) \circ (t',L',c')$ on $|z\rangle$ (primed map first) yields $(t,L,c)\bigl(c' L'(z)|z+t'\rangle\bigr) = c c' L(z+t')L'(z)|z+t+t'\rangle = c c' L(t') L(z)L'(z)|z+t+t'\rangle$ since $L$ is a multiplicative character ($L(z+t')=L(z)L(t')$), giving the composition rule $(t, L, c) \circ (t', L', c') = (t+t',\, L L',\, c c' L(t'))$. Because all $U_p(a_p)$ commute and $[Z(u), U_p(a_p)] = 0$, the map $(a,u) \mapsto K(a,u)$ is a group representation of $A^G \times A^{V_0}$ that restricts to scalar multiplication $c(a,u) I$ on $R_0$; hence $c : R_0 \to U(1)$ is a 1D character.

#### Spanning-tree proof of $|R_0| \le d^2$ and $O(d^2 N)$ algorithm

Why does the kernel $R_0$ have size bounded independently of lattice volume $N$? Set $a_p = 0$ for every bad face $p \notin G$. At every vertex $v$, summarize the local variables using a unified two-component vertex state $(t_v, \tilde{u}_v) \in A^2$:
1. At an all-even vertex $v \in V_0$, its three incident faces share one parameter $t_v$ (by zero shift on adjacent even edges), and its vertex Fourier parameter supplies $\tilde{u}_v = u_v$, contributing clock $\pm u_v$ on each incident leg with signs fixed by $\delta_v$.
2. At a two-$\sigma$ vertex, the two faces touching the lone even edge share a parameter $t_v$, while the third face nestled between the two $\sigma$ edges supplies the second parameter $\tilde{u}_v = r_v$ and contributes the opposite-corner clock $\pm r_v$ on the lone even edge via Eq. ([S38](#eq-S38)) (explicitly, in Eq. ([S38](#eq-S38)), face $p$ places a corner phase $\chi(a_p, z_{e_j})^{\pm 1}$ on an external even leg $e_j$ precisely when its two incident rim edges both carry $\sigma$, which happens uniquely at the third face opposite the lone even edge of a two-$\sigma$ vertex).
3. At an odd-$\sigma$-degree vertex, all three incident faces are bad, so $t_v = \tilde{u}_v = 0$.
Now examine any even edge $e \in E_0$ separating faces $p_1, p_2$ and connecting vertices $v_1, v_2$:
- Because every shared edge sits at position $j \in \{1,2,3\}$ on one face and $j' \in \{4,5,6\}$ on its neighbor, the alternating shift signs $(-,-,-,+,+,+)$ in Eq. ([S38](#eq-S38)) make zero total shift on edge $e$ equate $a_{p_1} = a_{p_2}$ (so $t_{v_1} = t_{v_2}$).
- In $K(a,u)$, the edge variable $z_e$ appears *only* inside $\delta_{v_1}(z)$, $\delta_{v_2}(z)$, and any opposite-corner clocks $L_{p_{\mathrm{opp}}(v_1,e)}$, $L_{p_{\mathrm{opp}}(v_2,e)}$ where edge $e$ exits a two-$\sigma$ vertex. By nondegeneracy of $\chi$, vanishing of the net exponent of $z_e$ in the total clock yields the simple two-term linear equation $\pm \tilde{u}_{v_1} \pm \tilde{u}_{v_2} = 0$ in $A$, uniquely fixing $\tilde{u}_{v_2} = \pm \tilde{u}_{v_1}$.
Now travel across the connected honeycomb lattice along a spanning tree rooted at one initial vertex $v_{\mathrm{root}}$:
- Crossing an even edge copies the shared face parameter $t_{v_2} = t_{v_1}$ and uniquely determines $\tilde{u}_{v_2} = \pm \tilde{u}_{v_1}$ via the zero-clock equation.
- Crossing a $\sigma$ edge keeps both incident face parameters $\{a_{p_+}, a_{p_-}\}$ shared unchanged across the edge. At a far two-$\sigma$ vertex $v_2$, one of these two faces touches $v_2$'s lone even edge (fixing $t_{v_2}$) while the other sits between $v_2$'s two $\sigma$ edges (fixing $r_{v_2} = \tilde{u}_{v_2}$); at a far odd-degree vertex, both are forced to $0$.
Consequently, choosing the at most $d^2$ seed pairs $(s_1, s_2) = (t_{v_{\mathrm{root}}}, \tilde{u}_{v_{\mathrm{root}}}) \in A^2$ deterministically propagates every parameter $(a_p, u_v)$ across the entire connected honeycomb in $O(N)$ operations, after which all remaining non-tree edge equations and face identifications are checked in $O(N)$ time. Each surviving seed yields at most one kernel element, proving $|R_0| \le d^2$ and giving deterministic $O(d^2 N)$ evaluation of Eq. ([S41](#eq-S41)) using exact rational multiples of $2\pi$ for character phases.
*Worked defect example ($x = 0$ with two invalid vertices).* Let $x = 0$ and set $q_v = 0$ on exactly two vertices $v_1, v_2$, with $q_v = 1$ everywhere else. Total divergence vanishes around the torus, forcing $\delta_{v_1} = a$ and $\delta_{v_2} = -a$ for one of the $d - 1$ nonzero charges $a \in A \setminus \{0\}$. For each choice, labels on the $E - N_v + 1$ edges outside a spanning tree are free, while the tree edge divergences determine the remaining labels leaf by leaf (the final vertex equation holds automatically by charge neutrality), yielding $(d-1)d^{E - N_v + 1}$ valid configurations. Since $x = 0$, all clocks equal $+1$ and $U_p(a_p)$ acts as pure translations. Because $G$ is a proper subset of faces (as $v_1, v_2$ fail), any face parameter chain supported on $G$ with zero boundary must be constant across every edge and vanish off $G$, hence it vanishes everywhere. Therefore all $d^{|G|}$ Abelian translations act freely (partitioning each charge sector into orbits of size $d^{|G|}$), and $\prod_{p\in G} \Pi_{p,\eta_p}$ projects onto one vector per orbit for every $\eta \in \widehat{A}^G$, dividing by $d^{|G|}$ to give $m(0,\eta,q) = (d-1) d^{E - N_v + 1 - |G|}$. Notice how for $\mathbb{Z}_3$ ($d = 3$), the trace over this single binary $q$-sector sums directly over both charge assignments $(1,2)$ and $(2,1)$.

#### Binary-input polynomial Smith-normal-form algorithm

While every fixed small group order such as $d = 2, 3$ runs directly in $O(d^2 N)$ steps via the $d^2$-seed spanning-tree propagation above, the Smith-normal-form construction below handles the asymptotic complexity-theory regime where $d$ grows exponentially with the binary bit length of the input group. When the group $A \cong \bigoplus_{i=1}^r \mathbb{Z}_{d_i}$ is supplied by cyclic orders $d_i$ in binary (with elements represented as integer vectors modulo $d_i$, so $d$ itself could be exponential in $\sum_i \log d_i$), and the bicharacter $\chi$ and good-face characters $\eta_p$ are given explicitly via integer bilinear pairings and phase vectors modulo $\operatorname{lcm}_i(d_i)$ (rational multiples of $2\pi$), decomposing into the $d^2$ seeds above is avoided via Smith normal form. Because even-edge spanning-tree steps only copy $t$ and $\pm\tilde{u}$ while $\sigma$-edge steps only permute $\{t, r\}$, every parameter $(a_p, u_v)$ along the tree is $0$ or a signed copy of one of the two root parameters $(s_1, s_2)$ (never $s_1 \pm s_2$). Partition the sum ([S41](#eq-S41)) into the four zero/nonzero support patterns of $(s_1, s_2)$: $(s_1=0, s_2=0)$, $(s_1\neq 0, s_2=0)$, $(s_1=0, s_2\neq 0)$, and $(s_1\neq 0, s_2\neq 0)$. On each pattern, $\prod_{v \in V_0} \kappa_v(u_v)$ is a single constant integer (since $\kappa_v(0) = d-1$ and $\kappa_v(u\neq 0) = -1$ at $q_v = 0$). Enforcing $s_\alpha \neq 0$ by inclusion-exclusion (subtracting the subgroup where $s_\alpha = 0$) expresses Eq. ([S41](#eq-S41)) as a constant number of sums over subgroups $K \le R_0$ defined by integer congruences. Computing the integer Smith normal form of the congruence matrix yields the order $|K|$ and generators of $K$ in polynomial bit complexity; because $c(a,u)\prod_p \overline{\eta_p(a_p)}$ is a 1D rational-phase character of $K$, testing triviality on the generators (modulo $2\pi$) returns $|K|$ if trivial and $0$ otherwise. Notice that this bounds the arithmetic complexity of computing a single fiber dimension $m(x,\eta,q)$, while full histories also include flips and evaluations of $V$.

<a id='sec-S3_traceW'></a>

### III.C Exact proof of $\Tr_{\mathcal{H}_{x_0,1,1}}(W) = +d$ across all four torus winding sectors

We now evaluate the second branch of Eq. ([S36](#eq-S36)), where $q_v = 1$ at every vertex, $\eta_p = 1$ on every face, and every face flips an odd number of times, producing $W = \prod_p T_p$.
In this vertex-valid sector, the $\sigma$ edges ($x_e = 1$) form closed loops around the torus, and each face flip $T_p$ adds $\partial p \pmod 2$. Modulo face boundaries, closed grade configurations fall into four spatial homology classes $w \in H_1(T^2, \mathbb{Z}_2)$, measured by the parity of $\sigma$ edges crossing two independent closed dual cycles. By Euler's formula on $T^2$ ($N_v - E + N_p = 0$), removing a spanning tree of $N_v - 1$ edges leaves $E - (N_v - 1) = N_p + 1$ independent $\mathbb{Z}_2$ cycle variables across the four winding sectors, giving $2^{N_p - 1}$ grades per class (matching the unique boundary relation $\sum_p \partial p \equiv 0 \pmod 2$). Because active flips $T_p$ intertwine $W$ ($T_p W T_p^\dagger = W$) and map fibers unitarily, both the fiber dimension $m_w \equiv \dim \mathcal{H}_{x_0,1,1}$ and the trace $\Tr_{\mathcal{H}_{x_0,1,1}}(W)$ depend only on $w$. Writing $g_w$ for the number of $+1$ eigenvalues of the Hermitian involution $W$ on $\mathcal{H}_{x_0,1,1}$, we have

<a id='eq-S42'></a>

$$
\Tr_{\mathcal{H}_{x_0,1,1}}(W) = g_w - (m_w - g_w) = 2g_w - m_w. \tag{S42}
$$


#### Step 1: Bounding the fiber dimension $m_w$

For the trivial winding class $w = 0$, take the representative grade $x_0 = 0$. Valid Abelian labelings are divergence-free $A$-valued 1-cycles ($Z_1(T^2, A)$, since $Q_v = 1$ everywhere). Since $x_0 = 0$, all multiplicative clock factors $L_p$ in Eq. ([S38](#eq-S38)) equal $+1$ and $U_p(a)$ simply shifts $z$ by oriented face boundaries $B_1(T^2, A)$. A wavefunction invariant under all $U_p(a)$ is constant on each coset of $Z_1(T^2, A) / B_1(T^2, A) = H_1(T^2, A) \cong A^2$, so the independent invariant vectors are indexed by the two torus $A$-fluxes:

<a id='eq-S43'></a>

$$
m_0 = |H_1(T^2, A)| = d^2. \tag{S43}
$$

For each of the three nontrivial winding classes $w = (w_x, w_y) \in \{0,1\}^2 \setminus \{(0,0)\}$, decompose any valid trivalent grade $x_0$ into disjoint simple closed loops; because every nonzero binary pair $(w_x, w_y)$ already has $\gcd(w_x, w_y) = 1$ and face flips merge parallel pairs or remove contractible loops (e.g. leaving one straight zig-zag cycle around the honeycomb torus), we may choose a representative grade $x_0$ consisting of a single essential simple $\sigma$-loop of length $\ell$ and primitive integral slope $(r,s)$ ($\gcd(r,s) = 1$). Now count the surviving invariant vectors:
- There are $E - \ell$ Abelian edges and $N_v - \ell$ off-loop vertices where group divergence must vanish (the $\ell$ vertices on the loop each have two $\sigma$ edges and automatically pass $Q_v = 1$). Because every connected component of the off-loop even-edge graph reaches the $\sigma$-loop, taking a spanning forest rooted on the $\ell$ loop vertices requires exactly $N_v - \ell$ tree edges; solving divergences inward from leaves to roots (coefficient $\pm 1$, invertible over any $A$) leaves $(E - \ell) - (N_v - \ell) = E - N_v = N_p$ free edges, giving $d^{N_p}$ valid $A$-labelings (using $N_v - E + N_p = 0$ on $T^2$).
- Consider the homomorphism sending a face parameter chain $(a_p)_{p} \in A^{N_p}$ to its oriented translation restricted to the $E - \ell$ even edges. Any chain $\sum_p t_p(a_p)$ in its kernel has full boundary supported solely on the $\ell$-edge simple loop. Because every face boundary is divergence-free at every vertex and all off-loop edges carry zero in the kernel, incoming equals outgoing at each loop vertex forces a constant oriented coefficient $a \in A$ along the loop, giving homology class $(r a, s a) \in H_1(T^2, A) \cong A^2$. Since every boundary has zero homology and Bezout's identity provides integers $k,l$ with $kr + ls = 1$, $a = (kr + ls)a = 0$. Thus the full boundary vanishes, forcing $a_p$ to be uniform across all $N_p$ faces. The kernel therefore has order $d$, and the translation subgroup acting on the $d^{N_p}$ valid assignments has order $d^{N_p - 1}$. Because a nonzero translation fixes no assignment, it partitions the $d^{N_p}$ assignments into $d$ free orbits. Within each orbit, invariance under Eq. ([S38](#eq-S38)) uniquely propagates every amplitude from one starting assignment via
   <a id='eq-S44'></a>
   
   $$
   \psi\bigl(z + t_p(a_p)|_{E-\ell}\bigr) = L_p(a_p; z)\,\psi(z), \tag{S44}
   $$
   leaving at most one invariant vector per orbit:
   <a id='eq-S45'></a>
   
   $$
   m_w \le d \qquad (w \neq 0). \tag{S45}
   $$

#### Step 2: Identifying $g_w$ with fixed-point torus ground states

Because $W = \prod_p T_p$ is independent of $V(x)$ and all couplings, we evaluate $g_w$ at the exactly solvable Levin–Wen fixed point ($V = 0$, $K_v > 0$, $J_p > 0$). Ground states satisfy $Q_v = B_p = 1$ everywhere. Since $B_p = (P_p + T_p)/2$ and $T_p$ is an involution on $P_p = 1$, $B_p = 1$ is equivalent to $T_p = +1$ for every $p$. Fix one reference grade $x_0$ in class $w$. Any other grade $x \in [w]$ is reached from $x_0$ by flipping a face subset $S_x$ unique up to complement $S_x^c$ (with $T_{S_x^c} = W T_{S_x}$). Expanding a state in class $w$ over grade fibers as $|\Psi\rangle = \sum_{x \in [w]} |\psi_x\rangle$ with $|\psi_x\rangle \in \mathcal{H}_{x,1,1}$, invariance $T_p |\Psi\rangle = |\Psi\rangle$ is equivalent to requiring $|\psi_x\rangle = T_{S_x} |\psi_{x_0}\rangle$ along every flip path and $W |\psi_{x_0}\rangle = |\psi_{x_0}\rangle$ between complementary paths $S_x$ and $S_x^c$. Conversely, transporting any $+1$ eigenvector of $W$ in $\mathcal{H}_{x_0,1,1}$ across $[w]$ via $|\psi_x\rangle = T_{S_x} |\psi_{x_0}\rangle$ yields a fixed-point ground state in sector $w$. Thus $g_w$ equals the exact fixed-point torus ground-state degeneracy of $\mathrm{TY}(A,\chi,\epsilon)$ in spatial $\mathbb{Z}_2$ winding sector $w$.

#### Step 3: Drinfeld center $\mathcal{Z}(\mathrm{TY})$ counting via the grading boson $b$

By the fixed-point identification of Levin–Wen torus ground states with the torus Hilbert space of the bulk Drinfeld center $\mathcal{Z}(\mathrm{TY}(A,\chi,\epsilon))$, we count $g_w$ using the classification of Gelaki, Naidu, and Nikshych [[13]](#ref-GelakiNaiduNikshych2009Centers). In standard 2D condensed-matter terms, gluing a finite annulus into a torus gives one orthonormal ground-state basis vector per emergent bulk anyon species, visualized as threading that anyon's flux-charge worldline along one noncontractible hole of the torus (the “core” cycle of a thickened torus). Acting with a second topological loop along that same hole fuses with the trapped anyon, while wrapping a test loop perpendicularly around the handle (the “meridian” cycle) measures the full $2\pi$ mutual braiding phase around it.
On any $\mathrm{TY}(A,\chi,\epsilon)$ string-net, the $\mathbb{Z}_2$ parity separating Abelian strings from $\sigma$ defines a canonical order-two bulk boson $b$ whose microscopic edge string is purely the vacuum $0$, yet whose bulk braiding phase (half-braiding) equals $+1$ when passing any $a \in A$ and $-1$ when passing $\sigma$ [[13]](#ref-GelakiNaiduNikshych2009Centers). Hence closed $b$-loops wrapping the two spatial cycles of $T^2$—denoted $b_{\mathrm{core}}$ and $b_{\mathrm{mer}}$—measure precisely the two spatial $\mathbb{Z}_2$ winding signs $(s_1, s_2) \in \{\pm 1\}^2$ of the $\sigma$-loops without altering bond labels, commute with each other, and satisfy $b_{\mathrm{core}}^2 = b_{\mathrm{mer}}^2 = 1$. Identifying $\widehat{A} \cong A$ via $\chi$, the simple bulk anyons of $\mathcal{Z}(\mathrm{TY}(A,\chi,\epsilon))$ fall into three physical families [[13]](#ref-GelakiNaiduNikshych2009Centers) (Table [S6](#tab-S6)): $2d$ Abelian excitations $X$ carrying $A$-charges (split into two $\mathbb{Z}_2$ copies swapped by $b_{\mathrm{core}}$), $c = d(d-1)/2$ dimension-$2$ excitations $Y$ formed from unordered distinct pairs $\{a_1, a_2\} \subset A$ that remain invariant under fusion with $b_{\mathrm{core}}$, and $2d$ odd excitations $Z$ carrying $\sigma$-flux (dimension $\sqrt{d}$), which braid with sign $-1$ around $b_{\mathrm{mer}}$.
For a concrete condensed-matter picture, set $d = 2$ (Doubled Ising, $\mathrm{Ising}\boxtimes\overline{\mathrm{Ising}}$), whose $9$ bulk anyons are pairs $(\alpha, \bar{\beta})$ drawn from $\{1,\psi,\sigma\} \times \{1,\bar{\psi},\bar{\sigma}\}$. Here the grading boson is $b = \psi\bar{\psi}$, which braids trivially ($+1$) with integer-charge particles and picks up $-1$ around single $\sigma$ or $\bar{\sigma}$ twists: the $2d = 4$ excitations in $X = \{1, \psi\bar{\psi}, \psi, \bar{\psi}\}$ satisfy $b_{\mathrm{core}} : 1 \leftrightarrow \psi\bar{\psi}$ and $\psi \leftrightarrow \bar{\psi}$ with meridian $+1$; the $c = 1$ excitation in $Y = \{\sigma\bar{\sigma}\}$ is fixed by $b_{\mathrm{core}}$ with meridian $+1$ (since $-1 \times -1 = +1$); and the $2d = 4$ excitations in $Z = \{\sigma, \bar{\sigma}, \sigma\bar{\psi}, \psi\bar{\sigma}\}$ are swapped in pairs by $b_{\mathrm{core}}$ with meridian $-1$.

<a id='tab-S6'></a>

**Table S6.** Simple bulk anyons of the Drinfeld center $\mathcal{Z}(\mathrm{TY}(A,\chi,\epsilon))$ for $|A| = d$, valid for both indicators $\epsilon = \pm 1$ [[13]](#ref-GelakiNaiduNikshych2009Centers).

| Anyon family | Count | Quantum dimension | Core $b_{\mathrm{core}}$ fusion action | Meridian $b_{\mathrm{mer}}$ eigenvalue |
| --- | --- | --- | --- | --- |
| $X$ | $2d$ | $1$ | swaps the two $\mathbb{Z}_2$ copies | $+1$ |
| $Y$ | $c = d(d-1)/2$ | $2$ | fixes each paired label | $+1$ |
| $Z$ | $2d$ | $\sqrt{d}$ | swaps the two $\mathbb{Z}_2$ copies | $-1$ |
The total torus ground-space dimension is $\sum_{\text{anyons}} 1 = 4d + c$. In the solid-torus core basis, $\Tr(b_{\mathrm{core}})$ counts simple objects fixed under fusion with $b$, which are precisely the $c$ objects $Y$, giving $\Tr(b_{\mathrm{core}}) = c$. The meridian trace is $\Tr(b_{\mathrm{mer}}) = 2d + c - 2d = c$. Because every fixed object $Y$ carries meridian sign $+1$, $\Tr(b_{\mathrm{core}} b_{\mathrm{mer}}) = c$. Projecting onto the spatial winding eigenvalue pair $(s_1, s_2) \in \{\pm 1\}^2$ via $\frac{1}{4}(1 + s_1 b_{\mathrm{core}})(1 + s_2 b_{\mathrm{mer}})$ and taking the trace yields

<a id='eq-S46'></a>

$$
g_w = \frac{4d + c + c(s_1 + s_2 + s_1 s_2)}{4} = \begin{cases}
\dfrac{d(d+1)}{2}, & (s_1,s_2) = (+,+)\ (w = 0), \\[6pt]
d, & \text{each of the three } w \neq 0.
\end{cases} \tag{S46}
$$

In every nontrivial winding sector $w \neq 0$, combining Eq. ([S46](#eq-S46)) with $g_w \le m_w$ and Eq. ([S45](#eq-S45)) pins $d = g_w \le m_w \le d$, forcing $m_w = d$ identically. Substituting into Eq. ([S42](#eq-S42)) completes the proof:

<a id='eq-S47'></a>

$$
\Tr_{\mathcal{H}_{x_0,1,1}}(W) = \begin{cases}
2\cdot\dfrac{d(d+1)}{2} - d^2 = +d, & w = 0, \\[6pt]
2d - d = +d, & w \neq 0.
\end{cases} \tag{S47}
$$

At $w = 0$, $W$ indeed carries $c = d(d-1)/2$ negative ($-1$) eigenvalues alongside $d(d+1)/2$ positive ($+1$) eigenvalues, yet tracing over Abelian fibers leaves the net global trace $+d > 0$ in every winding sector, for every $A$, $\chi$, and $\epsilon = \pm 1$. Note that this global all-faces flip operator $W$ belongs solely to the $k_p = 1$ branch of Eq. ([S36](#eq-S36)); the local four-step obstructions of Sec. [II](#sec-S2) occur at even flip parity ($k_p = 0$ everywhere) on a single face $p$ and do not probe $\operatorname{spec}(W)$. Furthermore, Table [S6](#tab-S6) shows why $\mathcal{Z}(\mathrm{TY})$ lies strictly outside finite-group twisted quantum doubles $\mathcal{D}^\omega(G_{\!f})$ whenever $d$ is nonsquare ($d = 2, 3, 5, 6, \dots$): every simple anyon $([g], \pi)$ in $\mathcal{D}^\omega(G_{\!f})$ (labeled by a magnetic flux conjugacy class $[g]$ and an electric irreducible projective representation $\pi$ of its centralizer) has integer quantum dimension $|[g]|\dim\pi \in \mathbb{Z}$ [[11]](#ref-Ostrik2003ModuleCategories), whereas the $2d$ bulk excitations $Z$ have irrational quantum dimension $\sqrt{d} \notin \mathbb{Z}$.

<a id='sec-S3_fdlu'></a>

### III.D Explicit permutation basis and loop-correlator proof of FDLU impossibility

To construct the orthonormal fiber basis explicitly at a reference grade $x_0$ in a flip orbit, partition the allowed $A$-labelings at $x_0$ into orbits under the bare translations $\{U_p(a_p)\}_{p \in G}$. Apply $\prod_{p \in G} \Pi_{p,\eta_p}$ to one ket from each orbit. If the translation stabilizer acts with a character differing from $\eta$, the character sum annihilates it; otherwise, the projected ket is nonzero at the starting labeling and fixed across the orbit by Eq. ([S38](#eq-S38)). Normalizing one survivor per orbit produces an orthonormal basis of $\mathcal{H}_{x_0,\eta,q}$ because distinct orbits have disjoint supports.
For any proper active set $D \subsetneq \{p\}$, each grade $x$ in the orbit is reached from $x_0$ by a unique subset of face flips, and transporting the reference basis by that product of $T_p$'s makes every active $T_p$ act purely by flipping grades with amplitude $+1$ and preserving the internal fiber index. When $D$ covers all $N_p$ faces, omit one exceptional face $p_*$ from transport. Flipping $p_*$ produces the same grade as flipping all $N_p - 1$ other faces while acting on the reference fiber by $W$. At $w \neq 0$, $W = I$ because $g_w = m_w = d$. At $w = 0$, pair each of the $c = d(d-1)/2$ eigenvectors $u_-$ ($W u_- = -u_-$) with one eigenvector $u_+$ ($W u_+ = +u_+$) and form $(u_+ \pm u_-)/\sqrt{2}$, leaving $g_0 - c = d(d+1)/2 - d(d-1)/2 = d$ surplus $+1$ eigenvectors untouched. Then $W$ acts purely as a permutation with $d$ fixed points and $d(d-1)/2$ transpositions, recovering $\Tr(W) = +d$ directly.
Finally, why cannot an FDLU circuit on the microscopic edge space (even enlarged by local product ancillas) realize this permutation basis when $d > 1$? Inspect a reference basis ket $|\psi\rangle \in \mathcal{H}_{x=0, 1, 1}$, which is a coherent superposition of divergence-free $A$-currents invariant under every Abelian plaquette shift $B_p^a$. Pick any nonzero $a \in A$ and character $\lambda \in \widehat{A}$ with $\lambda(a) \neq 1$. On the $x = 0$ fiber, define two unitary loop operators: $U_{\mathrm{shift}}$, which adds $a$ along one essential primal lattice cycle, and $U_{\mathrm{flux}}$, which multiplies by $\lambda$ raised to the total oriented $A$-current crossing an essential dual cycle that intersects the primal cycle once. Because $U_{\mathrm{shift}}$ shifts the single intersection edge by $\pm a$, the two operators obey $U_{\mathrm{shift}} U_{\mathrm{flux}} = \lambda(a)^{\pm 1} U_{\mathrm{flux}} U_{\mathrm{shift}}$ with $\lambda(a) \neq 1$, so $|\psi\rangle$ cannot be an eigenstate of both; hence at least one of them (call it $U$) satisfies $|\langle \psi | U | \psi \rangle| < 1$. Now take two homologous parallel copies $U_1, U_2$ separated by spatial distance $\Theta(L)$. Their ratio $U_1^\dagger U_2$ acts as the identity on $|\psi\rangle$: for shifts it is a product of contractible face shifts across the intervening strip, and for flux measurements the enclosed divergence vanishes identically. Therefore the connected two-loop correlator on $|\psi\rangle$ satisfies

<a id='eq-S48'></a>

$$
\langle \psi | U_1^\dagger U_2 | \psi \rangle - \langle \psi | U_1^\dagger | \psi \rangle \langle \psi | U_2 | \psi \rangle
= 1 - |\langle \psi | U | \psi \rangle|^2 > 0 \tag{S48}
$$

independent of separation $L$. Both $U_1$ and $U_2$ extend to operators supported strictly on their respective loops in the full product edge space. Any bounded-depth, bounded-range FDLU circuit $V$ applied to a product state $|p\rangle$ (even with local product ancillas) factorizes Heisenberg-evolved correlators as

<a id='eq-S49'></a>

$$
\langle p | (V^\dagger U_1^\dagger V)(V^\dagger U_2 V) | p \rangle
= \langle p | V^\dagger U_1^\dagger V | p \rangle \langle p | V^\dagger U_2 V | p \rangle \tag{S49}
$$

once the backward light-cones of $U_1$ and $U_2$ become disjoint at sufficiently large $L$, directly contradicting Eq. ([S48](#eq-S48)). Thus our fiber-trace reduction fundamentally transcends FDLU equivalence on the microscopic edge registers, and by the Freedman–Hastings classification [[6]](#ref-FreedmanHastings2020QCA) (Sec. [II.D](#sec-S2_qca_nogo)) likewise cannot be prepared by any unconstrained two-dimensional QCA with local product ancillas.

<a id='sec-S4'></a>
## Sec. IV. Unbiased QMC Algorithms and Numerical Benchmarks

Having established an exact, positive worldline measure in Sec. [III](#sec-S3), we now translate those weights into two complementary continuous-time QMC algorithms. For the full $(d+1)^E$ Hilbert space at finite temperature and finite vertex energy $K_v$, a parallel-tempered worm/defect-flip sampler dynamically creates and moves vertex defects $q_v$ and Abelian fluxes $\eta_p$ while checking every observable against exact diagonalization on small tori. Inside the projected low-temperature sector ($q_v = \eta_p = 1$), mapping binary bond grades to dual triangular Ising spins permits nonlocal cluster updates that bypass critical slowing down across both frustrated XY transitions and ferromagnetic condensation, directly exposing the exact $+d$-driven topological winding reweighting law.

<a id='sec-S4-A'></a>

### IV.A Continuous-time SSE observable estimators

A sampled trajectory from Eq. ([S34](#eq-S34)) records $(q, \eta, x_0)$ and the ordered flip sequence $\{p_j, t_j\}_{j=1}^n$. Define the imaginary-time average $\overline{f} = \beta^{-1}\int_0^\beta f(x(t))\,\dd t$ and let $n_p$ count flips on face $p$. Rescaling times $t_j = \beta u_j$ pulls out $\prod_{j=1}^n \dd t_j = \beta^n \prod_{j=1}^n \dd u_j$ and exponentiates $\beta(C - \overline{V})$. Differentiating $-\partial_\beta \ln Z$ and (for $\beta > 0$, $J_p > 0$) $\beta^{-1}\partial_{J_p}\ln Z$ yields the estimators

<a id='eq-S50'></a>

$$
\langle H \rangle = \langle E_{\mathrm{inst}} \rangle, \qquad E_{\mathrm{inst}} \equiv -C + \overline{V} - \frac{n}{\beta}, \qquad
\langle B_p \rangle = \left\langle \frac{\mathbf{1}_{p \in D}}{2} + \frac{n_p}{\beta J_p} \right\rangle, \tag{S50}
$$

(at $J_p = 0$, $\langle B_p \rangle$ is evaluated via a zero-coupling probe insertion or right derivative at $J_p \to 0^+$). Differentiating $\langle H \rangle$ once more using $\partial_\beta E_{\mathrm{inst}} = +n/\beta^2$ immediately produces $-\langle \partial_\beta E_{\mathrm{inst}}\rangle + \Var(E_{\mathrm{inst}})$ in the total heat capacity ($k_B = 1$):

<a id='eq-S51'></a>

$$
C_V = -\beta^2 \partial_\beta \langle H \rangle = \beta^2 \Var\!\left(-C + \overline{V} - \frac{n}{\beta}\right) - \langle n \rangle. \tag{S51}
$$

Other diagonal and sector observables follow directly from the same positive measure: $Q_v = q_v$, Abelian loops $B_p^a$ measure $\eta_p(a)$ on $p \in G$ and $0$ off $G$ (taking real/imaginary parts for Hermitian combinations), the Abelian plaquette projector $P_p = d^{-1}\sum_{a\in A} B_p^a$ measures $\mathbf{1}_{p \in D}$ (so $1 - \langle P_p\rangle = P(p \notin G) + P(p \in G, \eta_p \neq 1)$ combines vertex-defect faces and nontrivial Abelian fluxes), edge-grade polarization measures $\langle (-1)^{x_e} \rangle = 1 - 2\langle \overline{x_e} \rangle$ (not to be confused with the Monte Carlo sampling sign, which is identically $+1$), and the intersection parity $(-1)^{\sum_{e \pitchfork \gamma} x_e}$ across a specified closed dual cut $\gamma$ is always conserved under face flips (since every flip adds a mod-$2$ boundary). A grade configuration carries a cut-independent homology winding class precisely when $\partial x = 0 \pmod 2$—which covers all vertex-valid configurations ($q_v = 1$) as well as certain $q_v = 0$ defect patterns such as a single $\psi$ edge in a vacuum background—whereas for $\partial x \neq 0 \pmod 2$ the conserved parity can depend on the chosen representative of the cut $\gamma$.

<a id='sec-S4_cluster'></a>

### IV.B Continuous-time FM bond-cluster and frustrated AFM up-triangle interval-cluster algorithms

On the fully active block ($q_v = 1$, $\eta_p = 1$ everywhere) with string tension $V(x) = -\sum_e h_e (-1)^{x_e}$, we formulate unbiased continuous-time cluster algorithms for both signs of $h_e$ across all eight spacetime twists.

#### Spin representation, eight spacetime twists, and exact $\prod_{e\in\triangle}\xi_e(w) = +1$ lemma

In each of the four spatial homology classes $w = (w_x, w_y) \in H_1(T^2, \mathbb{Z}_2)$, fix a closed reference grade $x^*(w)$ in that class ($\partial x^*(w) = 0 \pmod 2$) and set $\xi_e(w) = (-1)^{x_e^*(w)} \in \{+1, -1\}$. Assign a dual Ising spin $s_p = \pm 1$ to every hexagonal face $p$. Each active flip $T_p$ reverses $s_p$. Any grade configuration $x$ in class $w$ differs from $x^*(w)$ by the boundary $\sum_{p \in S} \partial p \pmod 2$ of a face subset $S$ determined up to its complement $S \leftrightarrow S^c$; taking $s_p = -1$ on $S$ and $s_p = +1$ elsewhere yields the two opposite spin lifts $s$ and $-s$, so $2^{N_p}$ spin configurations cover $2^{N_p - 1}$ grade configurations at fixed $w$ through

<a id='eq-S52'></a>

$$
(-1)^{x_e} = \xi_e(w)\, s_p s_{p'}, \tag{S52}
$$

on the edge $e$ separating faces $p$ and $p'$. Because only bond products $s_p s_{p'}$ enter $x_e$, an individual spin history may close either periodically ($t = 0$) or antiperiodically ($t = 1$) across imaginary time $\tau \in [0,\beta)$:

<a id='eq-S53'></a>

$$
s_p(\beta) = (-1)^t s_p(0), \qquad t \in \{0, 1\}. \tag{S53}
$$

Notice that $t = 0$ corresponds to even flips on every face (so $W$ does not appear, internal trace $m_w$), while $t = 1$ flips every face an odd number of times (so $\mathcal{M} = \Tr(W) = d$ by Eq. ([S47](#eq-S47))). Dividing by $2$ to remove global spin-reversal redundancy assigns each of the eight spacetime twist sectors $\tau = (w_x, w_y, t) \in \mathbb{Z}_2^3$ the exact weight

<a id='eq-S54'></a>

$$
\mu(w, t) = \frac{1}{2} \begin{cases}
m_w, & t = 0, \\
d, & t = 1,
\end{cases} \tag{S54}
$$

which equals $(2, 1, 1, 1, 1, 1, 1, 1)$ for Doubled Ising ($d = 2$) and $(9/2, 3/2, \dots, 3/2)$ for $\mathrm{TY}(\mathbb{Z}_3)$ ($d = 3$). Missing this $m_0/d = d$ weight bias on the untwisted sector $(0,0,0)$ alters finite-size thermal averages.
Equally importantly, at fixed $(w, t)$ the projected spin Hamiltonian on the dual triangular lattice has exchange coupling $h_e$ and transverse field $J_p / 2$ completely independent of $d$ (its two spin lifts account for the factor $1/2$). Factoring out the common constant $d/2$ from Eq. ([S54](#eq-S54)) leaves relative sector weight $d$ on $(0,0,0)$ and $1$ on the other seven spacetime twists. Thus $\tilde{Z}_d \equiv \frac{2}{d} Z_{\mathrm{proj}, d} = d Z_{(0,0,0)} + \sum_{(w,t) \neq (0,0,0)} Z_{(w,t)}$ obeys $\tilde{Z}_3 = \tilde{Z}_2 + Z_{(0,0,0)}$. Since $P_2(0,0,0) = 2 Z_{(0,0,0)} / \tilde{Z}_2$, changing $d = 2 \to 3$ gives $\tilde{Z}_3 = \tilde{Z}_2 \bigl[1 + \frac{1}{2}P_2(0,0,0)\bigr]$ while leaving the numerator $\sum_{w\neq 0,\, t} Z_{(w,t)} = \tilde{Z}_2 P_2(w \neq 0)$ unchanged. Across every finite volume, $1 \le \tilde{Z}_3 / \tilde{Z}_2 \le 3/2$; consequently, the projected bulk free-energy density and bulk critical couplings $h_{c,\pm}$ are *strictly identical* across all $d \ge 2$, while finite-size Binder crossings, winding probabilities, and full-ensemble spin moments can depend on $d$. Conditioning on a fixed spacetime twist $(w,t)$ cancels $\mu(w,t)$ in every normalized spin moment; at fixed $w \neq 0$, both temporal twists $t = 0, 1$ carry the same factor $d/2$, so $d$ also cancels after summing over $t$, leaving $w = 0$ as the sole fixed-spatial sector whose relative temporal-twist weighting depends on $d$. In particular, at the same $(L, \beta, h, J)$,

<a id='eq-S55'></a>

$$
P_3(w \neq 0) = \frac{P_2(w \neq 0)}{1 + \frac{1}{2} P_2(0,0,0)}. \tag{S55}
$$

In particular, deep inside the topological $\mathcal{Z}(\mathrm{TY})$ phase where all eight spin partition sums equalize ($Z_{(w,t)} \to Z_{(0,0,0)}$), the total relative weight is $d + 7$, of which six sectors carry $w \neq 0$ and four carry $t = 1$, saturating at

<a id='eq-S56'></a>

$$
P_d(w \neq 0) = \frac{6}{d + 7}, \qquad P_d(t = 1) = \frac{4}{d + 7} \tag{S56}
$$

(yielding $2/3$ and $4/9$ for Doubled Ising $d = 2$, versus $3/5$ and $2/5$ for $\mathrm{TY}(\mathbb{Z}_3)$ $d = 3$).

<a id='lemma-S1'></a>

> **Lemma S1 (Universal triangle seam parity across all four winding sectors).** For every valid reference grade $x^*(w)$ in a winding sector $w \in H_1(T^2, \mathbb{Z}_2)$, each elementary triangle $\triangle$ of the dual triangular lattice (both up-triangles and down-triangles) satisfies
> <a id='eq-S57'></a>
> 
> $$
> \prod_{e \in \triangle} \xi_e(w) = +1. \tag{S57}
> $$

*Proof.* On the dual triangular lattice formed by face centers $(X,Y) \in \mathbb{Z}_{L_x} \times \mathbb{Z}_{L_y}$ (with bonds along directions $(1,0)$, $(0,1)$, and $(1,-1)$), the face-adjacency dictionary of Sec. [I](#sec-S1) identifies every elementary up-triangle $\triangle_{\mathrm{up}} = \{(X,Y), (X+1,Y), (X,Y+1)\}$ as having three bonds dual to the three edges $(X+1,Y,2)$, $(X+1,Y,1)$, and $(X+1,Y,0)$ meeting at the single sublattice-$A$ honeycomb vertex $A(X+1,Y)$, and every elementary down-triangle $\triangle_{\mathrm{down}} = \{(X,Y), (X+1,Y), (X+1,Y-1)\}$ as having three bonds dual to the three edges $(X+1,Y-1,0)$, $(X+2,Y-1,1)$, and $(X+1,Y,2)$ meeting at the single sublattice-$B$ honeycomb vertex $B(X+1,Y-1)$. Because the reference grade $x^*(w)$ satisfies $q_v = 1$ at every vertex $v$, fusion rules ([S1](#eq-S1)) force the number of $\sigma$ edges ($x_e^* = 1$) meeting at $v$ to be even ($0$ or $2$). Hence $\prod_{e \in \triangle} \xi_e(w) = \prod_{e \ni v} (-1)^{x_e^*(w)} = +1$ identically in all four winding sectors $w$. Equivalently, in the explicit periodic seam convention where a bond $(X,Y) \to (X+dx, Y+dy)$ carries wrap flags $m_x = \mathbf{1}_{X+dx \ge L_x}$ and $m_y = \mathbf{1}_{Y+dy < 0 \text{ or } \ge L_y}$ (so $\xi_e(w) = (-1)^{w_x m_x + w_y m_y}$), every up- and down-triangle traverses each coordinate boundary either $0$ or $2$ times for any $L_x, L_y \ge 2$, again giving $\sum_{e \in \triangle} m_x \equiv \sum_{e \in \triangle} m_y \equiv 0 \pmod 2$. $\square$

#### Ferromagnetic bond-cluster update ($h_e > 0$)

In the all-active sector, rewrite the transverse plaquette term as $\Gamma_p(I + X_p)$ (keeping the diagonal piece $\Gamma_p I$ inside the cut process at Poisson rate $\Gamma_p = J_p/2$—adding $\langle n_{\mathrm{diag},p}\rangle = \beta J_p / 2$ to $\langle n_p \rangle$ in Eq. ([S50](#eq-S50)), so that $\langle B_p \rangle = \langle n_{\mathrm{cuts}, p} \rangle / (\beta J_p)$ for any individual face with $J_p > 0$ and $\langle B_p \rangle = \langle n_{\mathrm{cuts}} \rangle / (\beta J N_p)$ at uniform $J_p = J > 0$), and decompose the ferromagnetic bond weight as $h_e \xi_e(w) s_p s_{p'} = -|h_e| + 2|h_e|\mathbf{1}_{\xi_e(w) s_p s_{p'} = +1}$ [[16]](#ref-BloteDeng2002TFIM). Given the current spin history $(s, w, t)$:
1. Keep a cut at every existing spin flip, and sprinkle additional diagonal cuts independently on each worldline at Poisson rate $\Gamma_p$; these cuts partition each worldline into constant-spin segments.
2. On every edge $e = (p, p')$, sprinkle bond bridges as a Poisson process of rate $2|h_e|$ across all imaginary times where $\xi_e(w) s_p(\tau) s_{p'}(\tau) = +1$. Each bridge joins the incident segments of $p$ and $p'$ with spatial seam mask $(m_x(e), m_y(e), 0)$. Also join the final segment of each site $p$ at $\tau = \beta$ to its initial segment at $\tau = 0$ with temporal mask $(0,0,1)$.
3. Using union-find with 3-bit XOR masks, track the parity masks of all fundamental cycles formed in the segment graph. Sample a spacetime twist $\tau = (w_x, w_y, t) \in \mathbb{Z}_2^3$ consistent with every cycle mask, weighted by $\mu(w,t)$ from Eq. ([S54](#eq-S54)) (the number of connected components $N_{\mathrm{comp}}$ is twist-independent).
4. Flip a fair coin for each connected component's root segment sign, propagate segment signs using $s(i) = s(\mathrm{root}) (-1)^{\langle \tau, \mathrm{mask}(i)\rangle}$ (with $\mathbb{F}_2$ inner product $\langle \tau, m\rangle \equiv w_x m_x + w_y m_y + t m_t \pmod 2$), discard all bridges, and retain only cuts across which $s_p$ reverses as the updated spin flips.
Because both conditional steps sample exact conditional marginals of the same joint Edwards–Sokal measure over $(s, \tau, \text{cuts}, \text{bridges})$, detailed balance holds identically across all eight spacetime twists.

#### Frustrated antiferromagnetic up-triangle interval-cluster update ($h < 0$), clock observable, and finite-$K_v$ ground-state boundary

For uniform antiferromagnetic string tension $h_e = -|h| < 0$, independent single-bond bridges [[16]](#ref-BloteDeng2002TFIM) remain a valid signed-bond representation at finite coupling, but typically place bridges on both satisfied bonds of a low-energy triangle when $\beta |h| \gg 1$. Following Kandel–Ben-Av–Domany [[17]](#ref-KandelBenAvDomany1990Cluster), [[28]](#ref-KandelDomany1991General) and Biswas–Rakala–Damle [[18]](#ref-BiswasRakalaDamle2016Cluster), the implemented uniform AFM solver instead groups the $3N$ bonds into $N$ edge-disjoint up-triangles $\triangle \in \mathcal{T}_{\mathrm{up}}$ (one up-triangle $\{(X,Y),(X+1,Y),(X,Y+1)\}$ per unit cell) and samples a single auxiliary variable per cut-free triangle time interval.
Fix the spin history $(s, \tau)$ and the full set of cuts $C$ (existing spin flips plus Poisson diagonal cuts at rate $\Gamma_p$). On each up-triangle $\triangle = \{p_1, p_2, p_3\}$, the union of cuts on $p_1, p_2, p_3$ partitions $[0,\beta)$ into maximal sub-intervals $I = [\tau_a, \tau_b)$ of length $\Delta\tau_I = \tau_b - \tau_a$ on which all three corner spins $(s_{p_1}, s_{p_2}, s_{p_3})$ are constant. Crucially, this interval partition depends only on $C$ and not on $s$ or $\tau$.
By Lemma [S1](#lemma-S1), $\prod_{e \in \triangle} (\xi_e(w) s_p s_{p'}) = \prod_{e \in \triangle} \xi_e(w) = +1$ in every winding sector $w$. Therefore, setting $\gamma_I \equiv |h| \Delta\tau_I$, the eight spin states of $(s_{p_1}, s_{p_2}, s_{p_3})$ on interval $I$ split into exactly two classes:
- *Two excited (all-frustrated) configurations*, where $\xi_e(w) s_p s_{p'} = +1$ on all three edges of $\triangle$, giving Boltzmann weight $\rho_{\mathrm{exc}}(\gamma_I) = \ee^{-3\gamma_I}$;
- *Six minimum-energy (ground) configurations*, where exactly two edges $e_1, e_2 \in \triangle$ are satisfied ($\xi_e(w) s_p s_{p'} = -1$) and one is frustrated ($+1$), giving Boltzmann weight $\rho_{\mathrm{gnd}}(\gamma_I) = \ee^{+\gamma_I}$.
Introduce one discrete auxiliary variable $b_I \in \{\varnothing\} \cup \triangle$ per interval $I$ on each up-triangle $\triangle$, with non-negative interval weights

<a id='eq-S58'></a>

$$
\rho_{\triangle,I}(\varnothing) = \ee^{-3\gamma_I}, \qquad
\rho_{\triangle,I}(e) = \frac{1}{2}\left(\ee^{+\gamma_I} - \ee^{-3\gamma_I}\right) \ge 0 \quad (e \in \triangle), \tag{S58}
$$

and require compatibility: $b_I = \varnothing$ is compatible with all eight states, whereas $b_I = e = (p,p')$ enforces the antiferromagnetic constraint

<a id='eq-S59'></a>

$$
s_p(I) s_{p'}(I) = -\xi_e(w). \tag{S59}
$$

Summing $\rho_{\triangle,I}(b_I)$ over compatible choices reproduces the physical Boltzmann weight identically on every configuration:

<a id='eq-S60'></a>

$$
\sum_{b_I \in \{\varnothing\}\cup\triangle} \rho_{\triangle,I}(b_I)\, \mathbf{1}_{\mathrm{compat}(b_I, s|_I, w)} =
\begin{cases}
\ee^{-3\gamma_I} = \rho_{\mathrm{exc}}(\gamma_I), & \text{excited } s|_I, \\
\ee^{-3\gamma_I} + 2 \cdot \frac{1}{2}(\ee^{+\gamma_I} - \ee^{-3\gamma_I}) = \ee^{+\gamma_I} = \rho_{\mathrm{gnd}}(\gamma_I), & \text{ground } s|_I.
\end{cases} \tag{S60}
$$

This yields a three-step continuous-time update preserving detailed balance across all eight spacetime twists:
1. *Sample cuts $C \mid (s, \tau)$:* Retain existing spin flips and sprinkle diagonal cuts on each worldline at Poisson rate $\Gamma_p$.
2. *Sample interval bridges $B \mid (s, \tau, C)$:* Independently on every up-triangle $\triangle$ and every maximal cut-free interval $I$, set $b_I = \varnothing$ with probability $1$ if $s|_I$ is excited; if $s|_I$ is a ground configuration with two satisfied edges $e_1, e_2$, choose $b_I = \varnothing$ with probability $\ee^{-4\gamma_I}$, and place $b_I = e_1$ or $b_I = e_2$ with probability $\frac{1}{2}(1 - \ee^{-4\gamma_I})$ each. Thus at most one bond of $\triangle$ is bridged inside a single interval $I$ (though two corners of $\triangle$ can still become connected indirectly through neighboring triangles or other imaginary-time intervals; this triangle identity establishes exact detailed balance without bounding autocorrelation time).
3. *Sample $(s, \tau) \mid (C, B)$:* Construct the segment graph $G(C,B)$ whose vertices are constant-spin segments and whose edges are temporal boundary joins (with sign parity $\tau_0 = 0$ and 3-bit twist mask $m = (0,0,1)$) together with every placed bridge $b_I = e$ (with sign parity $\tau_0 = 1$ encoding the minus sign in Eq. ([S59](#eq-S59)) and spatial seam mask $m = (m_x(e), m_y(e), 0)$). Because the old configuration $(s, \tau_{\mathrm{old}})$ satisfies every constraint in $G(C,B)$, the old twist $\tau_{\mathrm{old}}$ satisfies $\tau_0(\mathcal{C}) \oplus \langle \tau_{\mathrm{old}}, m(\mathcal{C}) \rangle = 0 \pmod 2$ on every cycle $\mathcal{C}$, so the set of consistent twists $\tau \in \mathbb{Z}_2^3$ is nonempty. Each consistent twist $\tau$ admits exactly $2^{N_{\mathrm{comp}}}$ valid Ising colorings (one independent sign choice $s_{\mathrm{root}} = \pm 1$ per connected component of $G(C,B)$), so that common factor cancels identically in the heat-bath draw over consistent $\tau$ weighted by $\mu(w, t)$. Choosing an independent random sign $s_{\mathrm{root}} \in \{+1,-1\}$ on each connected component, coloring every segment via $s(i) = s_{\mathrm{root}} (-1)^{\tau_0(i) \oplus \langle \tau, m(i)\rangle}$, and discarding $B$ and non-flipping cuts preserves exact detailed balance.
To probe the frustrated $\sqrt{3}\times\sqrt{3}$ ordering on commensurate $L \times L$ periodic lattices ($3 \mid L$, distinct from the $L = 6, 8, 12, 16$ FM size list), define the complex three-sublattice clock order parameter and Binder cumulant

<a id='eq-S61'></a>

$$
m_K = \frac{1}{N_p}\sum_{x,y} s_{x,y} \exp\!\left[\frac{2\pi\ii (x - y)}{3}\right], \qquad
U_K = 1 - \frac{\langle |m_K|^4 \rangle}{2 \langle |m_K|^2 \rangle^2}, \tag{S61}
$$

with reference gauge $x^*(0) = 0$ in the zero spatial winding sector ($w = 0$). The three neighboring sites $(0,0)$, $(1,0)$, and $(0,1)$ carry distinct sublattice phases $0, 1, 2 \pmod 3$, giving $2\pi/3$ phase steps along every bond $(1,0)$, $(0,1)$, and $(1,-1)$ on periodic lattices with $3 \mid L$. In the ideal $\sqrt{3}\times\sqrt{3}$ clock ground configuration (one sublattice fluctuating freely while the other two lock opposite, giving six dual spin angles paired under global reversal $s_p \mapsto -s_p$), $m_K = \frac{1}{3}(1 - \ee^{2\pi\ii/3})$ up to $60^\circ$ rotation, yielding $|m_K|^2 = |1 - \ee^{2\pi\ii/3}|^2/9 = 1/3$ (explaining the normalized curve $3\langle |m_K|^2 \rangle \to 1$ in Fig. [1](#fig-1)(c)). While the C++ solver can either sum $t \in \{0,1\}$ or restrict $t$, all $251$ frustrated scaling production runs ($191$ runs on $L = 6\text{--}24$ plus $60$ runs on $L = 27, 30$) and all $24$ $L = 15$ clock-histogram runs reported below used the fixed $d = 2, w = t = 0$ ensemble (`fixed_space = 0`, `fixed_time = 0`, $\beta J = 2L$), which leaves the bulk critical point $h_{c,-}$ invariant while fixing the finite-volume boundary condition; the separate winding runs in Table [S11](#tab-S11) sample all eight spacetime twists explicitly. In JSON outputs, `–slice average` integrates $|m_K(\tau)|^2$, $|m_K(\tau)|^4$, and $\cos(6\arg m_K(\tau))$ along imaginary time, whereas `–dump-clock` always writes the initial-slice ($\tau = 0$) complex magnetization; global spin reversal $s_{x,y} \mapsto -s_{x,y}$ sends $m_K \mapsto -m_K$, leaving $U_K$ and $\cos(6\arg m_K)$ invariant.
Physically, for $d = 2$, Schulz and Burnell [[15]](#ref-SchulzBurnell2016Frustrated) (Sec. III and Appendix E) already identified the $Q_v = B_p^\psi = 1$ projected spin mapping on the triangular lattice, while our full-space trace includes vertex defects, and the spin mapping with its exact torus multipliers applies to the all-active sector for every Abelian group order $d \ge 2$. While $h > 0$ drives $(2+1)$D Ising condensation $\mathcal{Z}(\mathrm{TY}) \to \mathcal{D}(A)$ [[29]](#ref-BurnellSimonSlingerland2011Condensation), [[30]](#ref-SchulzDusuelMisguichSchmidtVidal2014Ising), [[22]](#ref-Hasenbusch2010Ising3D)—where on a periodic torus with $K_v, J_p > 0$ the global ground state is proven to lie inside the $w = 0$ all-active ferromagnetic sector—frustrated $h < 0$ maps the *projected* all-active sector to a triangular antiferromagnet in a transverse field [[31]](#ref-MoessnerSondhi2001Frustration), [[32]](#ref-IsakovMoessner2003Interplay), driving a $(2+1)$D XY / $\sqrt{3}\times\sqrt{3}$ clock transition [[20]](#ref-CampostriniHasenbuschPelissettoVicari2006XY), [[19]](#ref-Hasenbusch2019XY) coexisting with the $\mathcal{D}(A)$ symmetry-enriched topological sector [[21]](#ref-HeinrichBurnellFidkowskiLevin2016SET). Notice an essential finite-$K_v$ scope bound on the frustrated side: for uniform $K_v = K > 0, J_p = J > 0$ and $h = -|h| < 0$, each vertex-valid state has at most two $\sigma$ edges per vertex, so summing over $N_v = 2N$ vertices with endpoint double-counting gives $2 N_\sigma \le 2 N_v = 4N \implies N_\sigma \le 2N$ (out of $3N$ edges), and $0 \le B_p \le 1$, bounding its energy below by $-N(2K + J + |h|)$. By contrast, the all-$\sigma$ product state ($Q_v = 0$, $B_p = 0$ everywhere) has energy $-3N|h| = +3Nh$ for $h < 0$, falling strictly below the entire vertex-valid subspace whenever $h < -(K + J/2)$. For $h > 0$, the admissible minimum is negative: the all-vacuum trial state has energy at most $-2NK - 3Nh < 0$ because $B_p \ge 0$. Conversely, for $h < 0$, $K \ge |h| - J/2$ is only a necessary condition against that single defect state and is *not* sufficient to keep the unprojected ground state in the vertex-valid sector: for example, at $d = 2, \epsilon = +1, h = -0.60J, K = 0.101J$ (where $0.101 > 0.100$), exact diagonalization over all $528$ vertex-valid states on $2\times 2$ gives $E_{\mathrm{adm}}^{\min}/J = -6.13594289$, well above the all-$\sigma$ energy $-7.2J$, and Gershgorin lower bounds confirm that the same preemption persists on large tori. Accordingly, the projected $h < 0$ phase diagram describes the all-active sector, which requires both $q_v = 1$ and $\eta_p = 1$ everywhere; for $h < -(K + J/2)$, the full-space ground state must contain vertex defects.

<a id='sec-S4_fullsse'></a>

### IV.C Full Hilbert-space finite-$K_v$ SSE updates and irreducibility

To simulate the full $(d+1)^E$-dimensional edge space at finite $K_v$ and arbitrary temperature without projecting out vertex defects or nontrivial face characters, combine four elementary Markov updates on the positive measure ([S34](#eq-S34)):
1. *Local kink-pair insertion and deletion.* Pick an active face $p \in D$ and attempt with equal probability to insert two flips on $p$ at independent uniform times in $[0,\beta)$ or delete a randomly chosen pair among the $n_p$ existing flips on $p$ (choosing either arc between the two times with probability $1/2$, flipping the initial grade across the time origin). Since the fiber dimension $m$ is invariant under active flips, two uniform insertion times carry density $2/\beta^2$ on the ordered simplex against uniform pair deletion probability $2/[(n_p+1)(n_p+2)]$, giving Metropolis insertion ratio
   <a id='eq-S62'></a>
   
   $$
   A_{\mathrm{ins}} = \min\!\left(1,\, \frac{(\beta \Gamma_p)^2}{(n_p+1)(n_p+2)} \exp\!\left[-\int_0^\beta \bigl(V(x'(t)) - V(x(t))\bigr)\,\dd t\right]\right), \tag{S62}
   $$
   and the reverse deletion uses the reciprocal ratio.
2. *Zero-kink face-character updates.* Choose a good face $p \in G$ carrying $n_p = 0$ flips and propose another character $\eta'_p \in \widehat{A}$ symmetrically (for example, multiplying $\eta_p$ by a uniformly sampled nontrivial character, or toggling the character index for Ising). Proposing a state with $m' = 0$ is rejected; otherwise the acceptance ratio is $\min(1, \ee^{\beta(C'-C)} m'/m)$. Because group relations can prevent a single character change when all other characters are held fixed, also propose simultaneous flips on pairs or small loops of zero-kink good faces. When updates change the good-face set $G$, maintain symmetry cleanly by attaching dummy uniform characters $\eta_p \in \widehat{A}$ to the $N_p - |G|$ bad faces $p \notin G$ and dividing the weight ([S34](#eq-S34)) by $d^{N_p - |G|}$ so the sum over dummy characters cancels to $1$.
3. *All-odd $\leftrightarrow$ all-even global flip.* In the fully active block ($q = 1, \eta = 1$), propose inserting one independently timed flip on every face against uniformly deleting one existing flip on every face (when $n_p \ge 1$ everywhere), contributing proposal-to-weight ratio $\frac{1/(n_p+1)}{1/\beta} \Gamma_p = \frac{\beta \Gamma_p}{n_p+1}$ on each face:
   <a id='eq-S63'></a>
   
   $$
   A_{\mathrm{all\text{-}ins}} = \min\!\left(1,\, \ee^{-\Delta \int V}\, \frac{\mathcal{M}'}{\mathcal{M}} \prod_{p} \frac{\beta \Gamma_p}{n_p + 1}\right), \qquad
   A_{\mathrm{all\text{-}del}} = \min\!\left(1,\, \ee^{-\Delta \int V}\, \frac{\mathcal{M}'}{\mathcal{M}} \prod_{p} \frac{n_p}{\beta \Gamma_p}\right). \tag{S63}
   $$
4. *Zero-order exact sector refresh.* At $n = 0$, sample a microscopic edge configuration $(x_0, z)$ uniformly from all $(d+1)^E$ product states and recompute the exact vertex outcome $q$ deterministically from $(x_0, z)$. Summing $\langle z | \prod_{p\in G} \Pi_{p,\eta_p} | z\rangle$ over valid $z \in (x_0,q)$ recovers $\Tr_{\mathcal{H}_{x_0,q}}(\prod_{p\in G} \Pi_{p,\eta_p}) = m(x_0,\eta,q)$. Using Eq. ([S25](#eq-S25)), the diagonal element of $\prod_{p \in G}\Pi_{p,\eta_p}$ at $|z\rangle$ equals $d^{-|G|} \sum_{a : t(a)=0} \overline{\eta(a)} L_a(z)$, where $L_a(z)$ is the accumulated phase of the kernel shifts in Eq. ([S38](#eq-S38)) that return to $z$. Because all $U_p(a_p)$ commute and preserve $z$ on the translation kernel $\ker(t)$, $a \mapsto L_a(z)$ is a 1D character on $\ker(t)$, so character orthogonality makes all compatible extensions $\eta \in \widehat{A}^G$ equiprobable; one compatible $\eta$ is found via linear congruences (Smith normal form) and shifted by a uniformly sampled element of the annihilator $\ker(t)^\perp \le \widehat{A}^G$. Averaging over $z$ gives exact proposal probability $m(x_0,\eta,q)/(d+1)^E$, simplifying the Metropolis acceptance to $\min(1, \ee^{\beta\Delta(C - V(x_0))})$.
To verify irreducibility across the entire positive support at finite couplings, observe that any all-odd history can transition to an all-even history via Move 3, successive kink-pair deletions in Move 1 empty every worldline to $n = 0$ without traversing zero-weight states, Move 4 reaches any nonempty zero-order fiber $(x_0, \eta, q)$, and reversing the pair insertions reaches an open neighborhood of any target flip-time configuration. When production runs rely primarily on local kink updates (Moves 1–3) plus local joint edge/vertex-bit and plaquette-grade updates (`ty_fullspace_sse.cpp`) alongside parallel tempering across $\beta$, omitting zero-order global refreshes in production, sector consistency is checked empirically via the opposite-start two-seed audits below (which compare independent initializations without claiming a formal proof of ergodicity or directly measuring the autocorrelation time, leaving the $L = 4$ ceiling for $d=3$ and $L = 6$ for $d=2$ as practical limitations of our current local updates). Note also the scope of our companion C++17 implementations: while the analytical proof holds for every finite Abelian $A$ and $\epsilon = \pm 1$, the continuous-time full-space solver covers cyclic groups $d = 2, 3$ with $\epsilon = +1$ (tested against $3^{12}$ Ising and $4^{12}$ $\mathbb{Z}_3$ ED for both signs of $h$ across $T/J \in [0.4, 2.5]$, and scaled to $3^{48}, 3^{108}$ and $4^{48}$ tori), the projected cluster solver supports arbitrary integer $d \ge 2$ via Eq. ([S54](#eq-S54)) for both signs of $h$, and $\epsilon = -1$ $\mathrm{SU}(2)_2$ is independently verified via the microscopic ED and 44th-order moment checks in Sec. [I](#sec-S1).

<a id='sec-S4-D'></a>

### IV.D Full-space ED benchmarks, $L = 4, 6$ crossovers, and critical scaling for both signs of $h$

We now assemble the complete numerical verification and scaling datasets corresponding to Figs. [2](#fig-2)–[3](#fig-3) and Fig. [S1](#fig-S1). Every simulation records $\langle\mathrm{sign}\rangle \equiv 1$ exactly, and all units are normalized to $J = 1$.

#### Full-space $L = 2$ ED checks and $L = 4, 6$ finite-$K_v$ defect crossovers

Table [S7](#tab-S7) reports the high-statistics $2\times 2$ Doubled Ising ($3^{12} = 531{,}441$ states) full-space ED-versus-SSE benchmark points ($4{,}718{,}592$ accepted histories per point), confirming quantitative agreement within $1.76\sigma$ across all three parameter sets—including $(\beta, h, K_v) = (0.7, 0.21, 0.75)$ where $p_{\mathrm{adm}} \equiv \langle \prod_v Q_v\rangle = 0.018549(62)$ matches the exact ED vertex-valid fraction $0.01848937$ (so vertex-defect configurations contribute $98.15\%$ of the partition function). To extend full-space verification across temperature and non-TQD group order, parallel-tempered full-space SSE runs ($4$ replicas, $131{,}072$ sweeps over $64$ bins after $8{,}192$ thermalization sweeps) were compared against ED across eight temperatures $T/J \in \{0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.5\}$ and six correlated observables sharing samples at each temperature ($\langle H\rangle/N_p$, $C_V/N_p$, $\langle B_p\rangle$, $\langle P_p\rangle$, $\langle Q_v\rangle$, and $\langle (-1)^{x_e}\rangle$, yielding $48$ observable comparisons per model, $96$ total):
- For $d = 2$ Doubled Ising ($3^{12}$ states) at $K_v = 0.75J$, $h = +0.12J$, all $48$ observable checks match ED within $\max|z| = 2.854$ (attained at $T = 0.6J$, where $C_V/N_p = 4.355(36)$ versus ED $4.253$, and $\langle Q_v\rangle = 0.8654(37)$ versus ED $0.8700$).
- For $d = 3$ $\mathrm{TY}(\mathbb{Z}_3,+1)$ ($4^{12} = 16{,}777{,}216$ states) at $K_v = 1.40J$, $h = -0.21J$, all $48$ observable checks match ED within $\max|z| = 2.587$ (attained at $T = 1.6J$, where $\langle B_p\rangle = 0.0125(6)$ versus ED $0.0140$, while at $T = 0.8J$ the specific heat peak $C_V/N_p = 3.389(36)$ matches ED $3.371$).
Beyond ED, Table [S8](#tab-S8) summarizes the full-space $L = 4, 6$ finite-$K_v$ thermodynamics across $116$ archived runs ($60$ random-start $d = 2$ and $12$ valid-start $d = 2$ on $3^{48} \approx 7.98\times 10^{22}$ states, $31$ random-start $d = 3$ and $5$ valid-start $d = 3$ on $4^{48} \approx 7.92\times 10^{28}$ states at $L=4$, plus $6$ random-start and $2$ valid-start $d = 2$ runs on $3^{108} \approx 3.38\times 10^{51}$ states at $L=6$), obtained with $24$ parallel-tempering replicas ($65{,}536$ measurement sweeps in $64$ bins after $16{,}384$ thermalization sweeps). Linearly interpolating the global vertex-valid fraction $p_{\mathrm{adm}}(T_{\mathrm{def}}(L)) = 0.5$ across adjacent grid temperatures yields $T_{\mathrm{def}}/J = 0.463, 0.547, 0.697, 1.047$ at $K_v/J = 0.6, 1.0, 1.6, 3.0$ ($L=4, d = 2, h = 0.12J > h_{c,+}/J$). At large vertex stiffness ($K_v = 3.0J$), thermal fluctuations separate an infrared plaquette scale from an ultraviolet vertex-defect Schottky crossover for both $d=2$ ($C_V/N_p = 0.931(13)$ at $T = 0.40J$ and peak $1.992(21)$ at $1.15J$) and $d=3$ ($1.215(35)$ at the lowest sampled $T = 0.30J$, dipping to $0.991(15)$ at $0.55J$, below the UV peak $2.341(42)$ at $1.15J$, with $T_{\mathrm{def}}/J = 0.896$). Decreasing $K_v$ lowers $T_{\mathrm{def}}$ until the peaks merge at $K_v = 0.6J, T = 0.55J$ ($C_V/N_p = 4.386(192)$, $d=2$). Enhancing $d=2 \to 3$ at $K_v = 1.0J, h = 0.12J$ depresses $T_{\mathrm{def}}/J$ to $0.454$ with a sharp peak $C_V/N_p = 6.731(112)$ at $T = 0.50J$ ($p_{\mathrm{adm}} = 0.2289$), while enlarging $d=2, K_v=1.0J$ from $L=4$ to $L=6$ ($3^{108}$ states) lowers $T_{\mathrm{def}}/J$ from $0.547$ to $0.477$ ($C_V/N_p = 3.623(98)$ at $T = 0.55J$). Across all $17$ low-temperature $L = 4$ paired points ($12$ at $d = 2$ and $5$ at $d = 3$) and $2$ $L = 6$ paired points ($T/J = 0.40, 0.55$), independent random-start and valid-start chains maintain minimum replica-swap acceptance $0.4597$ (all $108$ $L=4$ runs; $\ge 0.5404$ on $d=3$ paired checks and $0.4923$ at $L=6$) and agree within $\max|z| = 2.972$ ($L=4$ $d=2$), $2.089$ ($L=4$ $d=3$), and $1.724$ ($L=6$).

<a id='tab-S7'></a>

**Table S7.** High-statistics $2\times 2$ full-space Doubled Ising ($3^{12} = 531{,}441$ states) benchmarks comparing exact diagonalization (ED) against positive SSE ($4{,}718{,}592$ accepted histories per point, $\langle\mathrm{sign}\rangle \equiv 1$, $J = 1$). Here $\langle H \rangle$ and $C_V$ are lattice totals while $\langle (-1)^{x_e} \rangle$ and $\langle B_p \rangle$ are per-edge / per-face averages. Across these three points, the maximum absolute pulls against ED are $1.7532$, $0.4600$, and $0.7858$; at $(0.7, 0.21, 0.75)$, $p_{\mathrm{adm}} = 0.018549(62)$ matches the exact vertex-valid fraction $0.01848937$, and $p_{\mathrm{all\text{-}odd}}$ is the all-odd history fraction.

| $(\beta, h, K_v)$ | Method | $\langle H \rangle$ | $\langle (-1)^{x_e} \rangle$ | $\langle B_p \rangle$ | $C_V$ | $p_{\mathrm{adm}}$ | $p_{\mathrm{all\text{-}odd}}$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $(0.7, 0.21, 0.75)$ | ED | $-4.059248$ | $0.426191$ | $0.0106773$ | $0.885055$ | $0.01848937$ | — |
|  | SSE | $-4.05814(63)$ | $0.42602(14)$ | $0.010724(36)$ | $0.88528(87)$ | $0.018549(62)$ | $4.56(30)\times 10^{-5}$ |
| $(1.4, 0.11, 1.4)$ | ED | $-13.236174$ | $0.253133$ | $0.540919$ | $9.753534$ | — | — |
|  | SSE | $-13.2357(10)$ | $0.25314(17)$ | $0.54091(18)$ | $9.7561(84)$ | $0.84400(16)$ | $0.040765(92)$ |
| $(2.1, 0.12, 1.4)$ | ED | $-14.817490$ | $0.306323$ | $0.797153$ | $3.903909$ | — | — |
|  | SSE | $-14.81703(58)$ | $0.30626(18)$ | $0.79708(16)$ | $3.9049(57)$ | $0.994449(34)$ | $0.14970(16)$ |

<a id='tab-S8'></a>

**Table S8.** Full-space $L = 4, 6$ finite-$K_v$ defect-crossover observables ($3^{48}$ and $3^{108}$ states for $d = 2$, $4^{48}$ states for $d = 3$, $J = 1$). Heat-capacity values $C_V/N_p$ across the sampled temperature grid contrast the two separated thermal scales at $K_v = 3.0J$ (both peaks resolved at $d=2$; low-$T$ enhancement at $T=0.30J$ separated by the $0.55J$ valley from the $1.15J$ UV peak at $d=3$) with the merged single peak at smaller $K_v$. Linearly interpolating $p_{\mathrm{adm}}(T_{\mathrm{def}}(L)) = 0.5$ gives the quoted crossover temperatures $T_{\mathrm{def}}/J$.

| $(L; d, K_v, h)$ | $T_{\mathrm{def}}/J$ | $T/J$ (selected) | $\langle H\rangle/N_p$ | $C_V/N_p$ | $\langle Q_v\rangle$ | $\langle B_p\rangle$ | $p_{\mathrm{adm}}$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $(4; 2, 0.6, +0.12)$ | $0.463$ | $0.40$ / $0.55$ | $-2.0245(38)$ / $-1.2392(74)$ | $2.412(88)$ / $4.386(192)$ | $0.9892(6)$ / $0.7536(27)$ | $0.7094$ / $0.1850$ | $0.8400$ / $0.0358$ |
| $(4; 2, 1.0, +0.12)$ | $0.547$ | $0.40$ / $0.55$ | $-2.8581(20)$ / $-2.5389(57)$ | $1.177(20)$ / $3.677(51)$ | $0.9984(1)$ / $0.9562(12)$ | $0.7359$ / $0.5176$ | $0.9617$ / $0.4903$ |
| $(4; 2, 1.6, +0.12)$ | $0.697$ | $0.70$ / $0.90$ | $-3.6260(66)$ / $-3.0518(61)$ | $2.702(47)$ / $2.548(49)$ | $0.9610(12)$ / $0.8560(13)$ | $0.4626$ / $0.2224$ | $0.4913$ / $0.0450$ |
| $(4; 2, 3.0, +0.12)$ | $1.047$ | $0.40$ (IR) / $1.15$ (UV) | $-6.8687(13)$ / $-6.033(10)$ | $0.931(13)$ / $1.992(21)$ | $0.9999938(18)$ / $0.9428(12)$ | $0.7426$ / $0.3175$ | $0.9998$ / $0.3024$ |
| $(4; 2, 0.6, -0.30)$ | $0.500$ | $0.40$ / $0.55$ | $-2.0942(25)$ / $-1.6861(87)$ | $1.414(34)$ / $4.111(67)$ | $0.9952(3)$ / $0.9101(23)$ | $0.7045$ / $0.3990$ | $0.9266$ / $0.2847$ |
| $(4; 2, 1.2, -0.30)$ | $0.655$ | $0.70$ / $0.90$ | $-2.8298(77)$ / $-2.3093(51)$ | $2.708(37)$ / $2.220(43)$ | $0.9401(14)$ / $0.8328(12)$ | $0.3995$ / $0.1848$ | $0.3460$ / $0.0253$ |
| $(4; 3, 1.0, +0.12)$ | $0.454$ | $0.40$ / $0.50$ | $-2.7401(45)$ / $-2.2879(104)$ | $2.705(92)$ / $6.731(112)$ | $0.9894(6)$ / $0.8975(26)$ | $0.6066$ / $0.3395$ | $0.8177$ / $0.2289$ |
| $(4; 3, 3.0, +0.12)$ | $0.896$ | $0.30$ (IR) / $1.15$ (UV) | $-6.9086(30)$ / $-5.5914(80)$ | $1.215(35)$ / $2.341(42)$ | $1.0000(0)$ / $0.8904(11)$ | $0.7409$ / $0.1675$ | $1.0000$ / $0.0691$ |
| $(4; 3, 1.2, -0.30)$ | $0.583$ | $0.30$ / $0.55$ | $-3.3557(40)$ / $-2.9556(73)$ | $1.453(43)$ / $2.584(54)$ | $1.0000(0)$ / $0.9724(13)$ | $0.7596$ / $0.4303$ | $0.9995$ / $0.6106$ |
| $(6; 2, 1.0, +0.12)$ | $0.477$ | $0.40$ / $0.55$ | $-2.8455(17)$ / $-2.4924(66)$ | $1.227(32)$ / $3.623(98)$ | $0.9978(1)$ / $0.9474(14)$ | $0.7316$ / $0.4892$ | $0.8899$ / $0.1275$ |

<a id='tab-S9'></a>

**Table S9.** Cluster-algorithm verification against exact diagonalization of the projected eight-twist dual triangular Ising Hamiltonian at $L = 2$ ($J = 1$, transverse field $J/2 = 0.5$), reporting pulls $(\langle O \rangle_{\mathrm{SSE}} - \langle O \rangle_{\mathrm{ED}})/\sigma_{\mathrm{SSE}}$ across all ten observables ($\langle\mathrm{sign}\rangle \equiv 1$).

| $(\beta, h)$ | $\Delta E/\sigma$ | $\Delta C_V/\sigma$ | $\Delta \langle(-1)^{x_e}\rangle/\sigma$ | $\Delta B/\sigma$ | $\Delta m^2/\sigma$ | $\Delta U_{\mathrm{FM}}/\sigma$ | $\Delta \chi/\sigma$ | $\Delta P_{w\neq 0}/\sigma$ | $\Delta P_{t=1}/\sigma$ | $\Delta m^2_{w=0}/\sigma$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $(4.0, 0.105)$ | $-0.62$ | $-1.69$ | $-0.68$ | $+0.98$ | $-0.99$ | $-0.73$ | $-0.93$ | $-0.27$ | $+0.25$ | $-1.38$ |
| $(8.0, 0.120)$ | $-0.99$ | $-0.91$ | $-0.43$ | $+1.19$ | $-1.10$ | $-1.11$ | $-1.11$ | $+0.06$ | $-1.23$ | $-0.99$ |

#### Projected $h > 0$ $(2+1)$D Ising condensation ($d = 2$ vs. $d = 3$) and frustrated $h < 0$ $(2+1)$D XY scaling

Following the $L = 2$ eight-twist cluster ED validation (Table [S9](#tab-S9)), Table [S10](#tab-S10) gathers all finite-size critical scaling fits across both signs of $h$ and both group orders $d = 2, 3$ (Fig. [3](#fig-3)), reproduced directly by our deterministic analysis script `code/ty_hpc/\allowbreak analyze_results.py`. To avoid biased chain weights when independent chains exhibit slow Markov-chain dispersion near criticality, we pool replicate chains at each $(L,h)$ using the equal-chain mean $\bar{y}$ and the Birge-inflated standard error $\mathrm{SE} = \max\bigl(\mathrm{SE}_{\mathrm{chain}},\, \mathrm{SE}_{\mathrm{within}}\sqrt{\max(1, \chi^2_{\mathrm{chain}}/(n_{\mathrm{ch}}-1))},\, \mathrm{SE}_{\mathrm{within}}\bigr)$, where $\mathrm{SE}_{\mathrm{within}} = (\sum_i s_i^2)^{1/2}/n_{\mathrm{ch}}$ propagates the independent chain standard errors for the equal-weight average (illustrated by $L = 24, h = -0.305$, where $8$ chains span $U_K \in [0.256, 0.380]$ with between-chain $\chi^2 = 55.88$ for $7$ degrees of freedom, inflating $\mathrm{SE}_{\mathrm{within}} = 0.00561$ to $0.01597$).
Critical fits proceed in two separated stages, avoiding a joint combined-$\chi^2$ fit.
1. *Binder-only collapse:* We fit the pooled Binder cumulant $U \in \{U_{\mathrm{FM}}, U_K\}$ alone to $U(L,h) = U^* + a X + b X^2 + c (L/12)^{-\omega}$ with $X = 100(h - h_c)(L/12)^{1/\nu}$ (using rescaling prefactor $s = 100$ on both wings), yielding $h_c$, $\nu$, $U^*$, and the Binder-only goodness of fit $\chi^2_U/\mathrm{dof}_U$ ($\mathrm{dof}_U = N_{\mathrm{pts}} - 6$ with $L^{-\omega}$, $N_{\mathrm{pts}} - 5$ without).
2. *Order-parameter exponent $\beta_{\mathrm{ord}}/\nu$:* At the fitted $h_c$, we quadratically interpolate the *raw moment* $\mathcal{O}(L,h)$ across adjacent critical field grid points at each $L$ ($\mathcal{O} = M^2$ on $h > 0$, $|m_K|^2$ or $|m_K|$ on $h < 0$, with $p = 2$ for quadratic moments and $p = 1$ for $|m_K|$) and fit by weighted nonlinear regression $\mathcal{O}(L, h_c) = A (L/12)^{-p\beta/\nu}[1 + c_{\mathrm{corr}} (L/12)^{-\omega}]$. Table [S10](#tab-S10) reports both the fixed-$h_c$ regression error ($\mathrm{fit\_se}$) and a $500$-draw parametric bootstrap error ($\mathrm{boot\_se}$, `seed = 20261207`) that draws $h_c$ and $\mathcal{O}(L,h)$ independently across shared trajectories as an explicit covariance approximation, together with the independent order-parameter goodness of fit $\chi^2_M/\mathrm{dof}_M$.
On the $h > 0$ Abelian-condensation side $\mathcal{Z}(\mathrm{TY}) \to \mathcal{D}(A)$, three datasets quantify $(2+1)$D Ising criticality and exact bulk $d$-independence:
1. The $L = 6, 8, 12, 16$ ($\beta J = 2L$) Doubled Ising ($d = 2$) scan gives adjacent Binder crossings drifting systematically from $0.10569(9)$ at $(6,8)$ through $0.10520(6)$ at $(8,12)$ to $0.10499(5)$ at $(12,16)$, yielding $h_{c,+}/J = 0.10482(5)$ and $\nu = 0.651(14)$; separate $M^2(w=0)$ scaling at $h_{c,+}$ gives $\beta_{\mathrm{mag}}/\nu = 0.516(6)$ uncorrected ($0.520(6)$ for $L \ge 8$; $0.544(18)$ with an $L^{-0.83}$ term).
2. A dedicated $204$-run comparative dataset across $L \in \{6, 9, 12, 15, 18, 21, 24\}$ ($\beta J = 2L$, $131{,}072$ to $32{,}768$ sweeps per size) fitted over the narrow critical window $h/J \in [0.1040, 0.1060]$ with $\omega = 0.83$ [[22]](#ref-Hasenbusch2010Ising3D) yields $h_{c,+}/J = 0.104843(17)$, $\nu = 0.631(12)$, $U_{\mathrm{FM}}^* = 0.3238(40)$ ($\chi^2_U/\mathrm{dof}_U = 39.63/29$, $p_U = 0.090$) for $d = 2$, and $h_{c,+}/J = 0.104842(16)$, $\nu = 0.614(10)$, $U_{\mathrm{FM}}^* = 0.3354(36)$ ($\chi^2_U/\mathrm{dof}_U = 27.50/29$, $p_U = 0.545$) for $d = 3$. Crucially, the two bulk critical couplings $h_{c,+}(d=2)$ and $h_{c,+}(d=3)$ differ by $0.05$ combined standard errors using the unrounded fits ($0.104843(17)$ vs. $0.104842(16)$, both consistent with $0.10482(5)$), providing stringent numerical verification of the analytical $d$-independence proved in Sec. [IV.B](#sec-S4_cluster) while $U_{\mathrm{FM}}^*(d=3)$ shifts visibly relative to $d=2$ because of Eq. ([S54](#eq-S54)). Separate $M^2$ fits give $\beta_{\mathrm{mag}}/\nu = 0.5125(19)_{\mathrm{fit}}(36)_{\mathrm{boot}}$ ($\chi^2_M/\mathrm{dof}_M = 20.56/5$, $p_M = 0.001$) at $d=2$ and $0.5125(17)_{\mathrm{fit}}(34)_{\mathrm{boot}}$ ($\chi^2_M/\mathrm{dof}_M = 12.29/5$, $p_M = 0.031$) at $d=3$ uncorrected (versus $0.553(14)_{\mathrm{boot}}$ with $p_M=0.058$ and $0.551(14)_{\mathrm{boot}}$ with $p_M=0.866$ when including $L^{-0.83}$; reference $(2+1)$D Ising values [[22]](#ref-Hasenbusch2010Ising3D) are $\nu = 0.63002(10)$ and $\beta/\nu = (1+\eta)/2 = 0.51814(5)$).
On the frustrated $h < 0$ wing, a $251$-run continuous-time KBD/BRD up-triangle interval-cluster dataset ($191$ runs across $L = 6\text{--}24$ plus $60$ runs across $L = 27, 30$) strictly at $d = 2, w = t = 0$ across commensurate lattices $L \in \{6, 9, 12, 15, 18, 24, 27, 30\}$ ($\beta J = 2L$, $82$ pooled points, up to $131{,}072$ sweeps at $L=6$ and $8{,}192$–$16{,}384$ sweeps at $L=24\text{--}30$; no independent $d = 3$ negative-field exponent fit is claimed) resolves the $\sqrt{3}\times\sqrt{3}$ ordering inside $\mathcal{D}(A)$. Including the leading $(2+1)$D XY irrelevant scaling correction $\omega = 0.789$ [[19]](#ref-Hasenbusch2019XY) across our widest clean window $h/J \in [-0.312, -0.296]$ ($L = 6\text{--}30$) yields

<a id='eq-S64'></a>

$$
h_{c,-}/J = -0.30312(30), \qquad \nu_{\mathrm{XY}} = 0.691(22), \qquad U_K^* = 0.2600(63) \tag{S64}
$$

with $\chi^2_U/\mathrm{dof}_U = 46.63/40$ ($p_U = 0.218$), agreeing within $0.90\sigma$ with $(2+1)$D XY universality $\nu_{\mathrm{XY}} = 0.67169(7)$ [[19]](#ref-Hasenbusch2019XY) (cf. $\nu = 0.6717(1)$ [[20]](#ref-CampostriniHasenbuschPelissettoVicari2006XY)). Separate quadratic-interpolated order-parameter fits at $h_{c,-}$ give $\beta_{\mathrm{clock}}/\nu = 0.5213(32)_{\mathrm{fit}}(65)_{\mathrm{boot}}$ ($\chi^2_M/\mathrm{dof}_M = 9.44/6$, $p_M = 0.151$) from uncorrected $\langle |m_K|^2\rangle$, $0.564(18)_{\mathrm{fit}}(25)_{\mathrm{boot}}$ ($\chi^2_M/\mathrm{dof}_M = 4.43/5$, $p_M = 0.489$) with $L^{-0.789}$, and $0.5311(39)_{\mathrm{fit}}(75)_{\mathrm{boot}}$ ($\chi^2_M/\mathrm{dof}_M = 6.29/6$, $p_M = 0.392$) from $\langle |m_K|\rangle$, all consistent with $\beta_{\mathrm{XY}}/\nu_{\mathrm{XY}} = (1+\eta)/2 = 0.51905(4)$ [[19]](#ref-Hasenbusch2019XY). Window and $L_{\min}$ systematics remain consistent within errors (Table [S10](#tab-S10)): dropping $L = 6$ ($L = 9\text{--}30$) gives $h_{c,-}/J = -0.30311(51)$, $\nu = 0.723(32)$ ($p_U = 0.256$), narrowing to $[-0.308, -0.296]$ on $L = 6\text{--}30$ gives $-0.30332(33)$, $\nu = 0.686(27)$ ($p_U = 0.209$), whereas widening the upper limit to $[-0.312, -0.292]$ breaks the quadratic ansatz ($\nu = 0.761(20)$, $\chi^2_U/\mathrm{dof}_U = 98.26/46$, $p_U = 1.2\times 10^{-5}$), diagnosing the range of validity of the scaling form.
Finally, to inspect the azimuthal behavior at fixed size, we examine $24$ initial-slice clock-histogram CSV datasets at $L = 15, \beta J = 30, w = t = 0$ ($12$ independent chains per field $\times 32{,}768$ initial-slice rows $= 393{,}216$ rows per point, assigning $\theta_K = 0$ via `atan2(0,0)`—hence $\cos(6\theta_K) = +1$—at exact zero-amplitude vectors where the angle is undefined): at $h = -0.3025J \approx h_{c,-}$ ($52$ zero vectors), the empirical distribution is nearly isotropic with $12$-chain mean $\langle \cos(6\theta_K)\rangle_{\mathrm{CSV}} = -0.0062(57)$ ($-0.00630(568)$ excluding zeros; $25.16\%$ within $30^\circ \pm 7.5^\circ$ versus $24.41\%$ within $0^\circ \pm 7.5^\circ \pmod{60^\circ}$; corresponding $12$-chain JSON summary combining $6$ trajectory-average chains and $6$ initial-slice chains yields $-0.0033(51)$). Deep inside the ordered phase at $h = -0.50J$ ($0$ zero vectors), the pooled CSV empirical density exhibits peaks near $30^\circ \bmod 60^\circ$ ($28.70\%$ inside $30^\circ \pm 7.5^\circ$ versus $21.14\%$ inside $0^\circ \pm 7.5^\circ$; Fig. [3](#fig-3)(b)), with $12$ individual chain means spanning $[-0.347, +0.201]$ and pooled $12$-chain uncertainty $\langle\cos(6\theta_K)\rangle_{\mathrm{CSV}} = -0.083(52)$ ($\sim 1.6\sigma$ from zero; mixed JSON trajectory/initial-slice $12$-chain mean $-0.0899(439)$; naive row-independence SE $0.0011$ strongly understates the uncertainty across independent chains). Supplementary $L = 21, \beta J = 42$ trajectories give $+0.132(83)$ at $h = -0.45J$ ($5$ chains) and $+0.023(120)$ at $h = -0.55J$ ($6$ chains). These chain means measure sixfold anisotropy; since $\cos[6(\theta_K + \pi/3)] = \cos(6\theta_K)$, the six symmetry-related well centers give the same value, whereas resolving switching among individual wells requires a time series of well occupations.

<a id='tab-S10'></a>

**Table S10.** Projected critical-scaling fits ($\beta J = 2L$, transverse field $J/2 = 0.5$, equal-chain Birge pooling via `code/ty_hpc/\allowbreak analyze_results.py`). Binder fits use only $U \in \{U_{\mathrm{FM}}, U_K\}$ (reporting $\chi^2_U/\mathrm{dof}_U$ and $p_U$), while $\beta_{\mathrm{ord}}/\nu$ is fitted separately from quadratic-interpolated order-parameter moments at $h_c$, reported as $\beta_{\mathrm{ord}}/\nu(\mathrm{fit})(\mathrm{boot})\,(\chi^2_M/\mathrm{dof}_M)$ (asymptotic regression SE, $500$-draw bootstrap SE, and order-parameter $\chi^2_M/\mathrm{dof}_M$). For $L = 6\text{--}16$ FM, the primary $\beta_{\mathrm{mag}}/\nu = 0.516(6)$ is uncorrected ($0.544(18)$ with $L^{-0.83}$; $0.520(6)$ for $L \ge 8$).

| Model & Regime | Fit / Window | $L$ | $\omega$ | $h_c / J$ | $\nu$ ($\chi^2_U/\mathrm{dof}_U,\, p_U$) | $\beta_{\mathrm{ord}}/\nu$ uncorr. ($\chi^2_M$) | $\beta_{\mathrm{ord}}/\nu$ corr. ($\chi^2_M$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}(w=0)$ (old) | $6,8,12,16$ | $0.83$ | $+0.10482(5)$ | $0.651(14)$ ($18.5/14$) | $0.516(6)$ | $0.544(18)$ |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}(w=0)$ | $8,12,16$ | $0.83$ | $+0.10482(8)$ | $0.645(18)$ ($12.1/9$) | $0.520(6)$ | — |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}(w=0)$ | $6,8,12,16$ | No | $+0.10518(2)$ | $0.641(13)$ ($92.1/15$) | — | — |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}(\text{all }w)$ | $6,8,12,16$ | $0.83$ | $+0.10474(5)$ | $0.651(18)$ ($15.7/14$) | — | — |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $6\text{--}24$ ($3\mid L$) | $0.83$ | $+0.104843(17)$ | $0.631(12)$ ($39.63/29,\,0.090$) | $0.5125(19)(36)$ ($20.56/5$) | $0.553(11)(14)$ ($9.12/4$) |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $9\text{--}24$ ($3\mid L$) | $0.83$ | $+0.104854(33)$ | $0.645(15)$ ($33.77/24,\,0.089$) | $0.5189(36)(88)$ ($11.34/4$) | $0.566(25)(33)$ ($8.49/3$) |
| $d=2$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $6\text{--}24$ ($3\mid L$) | No | $+0.105027(8)$ | $0.658(13)$ ($168.40/30,\,<10^{-5}$) | $0.4778(18)(24)$ ($11.15/5$) | $0.455(14)(16)$ ($8.23/4$) |
| $d=3$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $6\text{--}24$ ($3\mid L$) | $0.83$ | $+0.104842(16)$ | $0.614(10)$ ($27.50/29,\,0.545$) | $0.5125(17)(34)$ ($12.29/5$) | $0.551(11)(14)$ ($1.27/4$) |
| $d=3$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $9\text{--}24$ ($3\mid L$) | $0.83$ | $+0.104850(29)$ | $0.619(13)$ ($23.42/24,\,0.495$) | $0.5188(32)(79)$ ($2.33/4$) | $0.549(26)(33)$ ($1.16/3$) |
| $d=3$ FM ($h > 0$) | $U_{\mathrm{FM}}$ $[0.1040,0.1060]$ | $6\text{--}24$ ($3\mid L$) | No | $+0.105008(7)$ | $0.643(11)$ ($153.13/30,\,<10^{-5}$) | $0.4796(16)(21)$ ($5.64/5$) | $0.454(14)(15)$ ($1.65/4$) |
| $d=2$ AFM ($w=t=0$) | $U_K$ $[-0.312,-0.296]$ | $6\text{--}30$ ($3\mid L$) | $0.789$ | $-0.30312(30)$ | $0.691(22)$ ($46.63/40,\,0.218$) | $0.5213(32)(65)$ ($9.44/6$) | $0.564(18)(25)$ ($4.43/5$) |
| $d=2$ AFM ($w=t=0$) | $U_K$ $[-0.312,-0.296]$ | $9\text{--}30$ ($3\mid L$) | $0.789$ | $-0.30311(51)$ | $0.723(32)$ ($38.97/34,\,0.256$) | $0.5334(62)(166)$ ($4.32/5$) | $0.548(42)(63)$ ($4.21/4$) |
| $d=2$ AFM ($w=t=0$) | $U_K$ $[-0.308,-0.296]$ | $6\text{--}30$ ($3\mid L$) | $0.789$ | $-0.30332(33)$ | $0.686(27)$ ($40.39/34,\,0.209$) | $0.5189(34)(81)$ ($5.52/6$) | $0.548(20)(29)$ ($3.51/5$) |
| $d=2$ AFM ($w=t=0$) | $U_K$ $[-0.308,-0.296]$ | $9\text{--}30$ ($3\mid L$) | $0.789$ | $-0.30329(55)$ | $0.739(40)$ ($32.00/29,\,0.320$) | $0.5276(65)(179)$ ($3.35/5$) | $0.534(46)(72)$ ($3.33/4$) |
| $d=2$ AFM ($w=t=0$) | $U_K$ $[-0.312,-0.292]$ | $6\text{--}30$ ($3\mid L$) | $0.789$ | $-0.30300(34)$ | $0.761(20)$ ($98.26/46,\,<10^{-4}$) | $0.5261(29)(75)$ ($9.41/6$) | $0.572(17)(26)$ ($2.55/5$) |

#### Eight spacetime twist weights and $d = 2 \to d = 3$ winding reweighting

Table [S11](#tab-S11) records the eight-twist sector weights at criticality ($h/J = 0.105$, $d = 2$) alongside rare winding measurements at $h/J = 0.12$ obtained via free-energy stepping ($P_2(w \neq 0) = 1.29(10)\times 10^{-6}$ at $L = 12$ and $1.41(17)\times 10^{-11}$ at $L = 16$). To test the exact $d = 2 \to d = 3$ reweighting identity ([S55](#eq-S55)) directly across both phases, note that the solver exports the total zero-spatial-winding probability $P_{w=(0,0)}$ together with the conditional temporal-antiperiodic probability $P_{t=1 \mid w=0}$; hence the joint untwisted sector probability entering the denominator of Eq. ([S55](#eq-S55)) is reconstructed directly as

<a id='eq-S65'></a>

$$
P_2(0,0,0) = P_{w=(0,0)}\bigl(1 - P_{t=1 \mid w=0}\bigr). \tag{S65}
$$

In `analyze_results.py`, we report three uncertainty prescriptions for Eq. ([S55](#eq-S55)): uncorrelated quadrature (`uncorr_quad`), correlated propagation enforcing $P_2(w=0) = 1 - P_2(w\neq 0)$ (`corr_pw0`), and fixed denominator (`fixed_denom`). On the $h > 0$ branch ($L \in \{6, 9, 12, 15, 18, 21, 24\}$), across all $72$ matched $(L, h)$ pairs we obtain $\max|z_w| = 2.822$ ($\mathrm{rms}\,z_w = 0.959$) under `uncorr_quad`, $\max|z_w| = 2.607$ ($\mathrm{rms}\,z_w = 0.906$) under `corr_pw0`, and $\max|z_w| = 2.854$ ($\mathrm{rms}\,z_w = 0.966$) under `fixed_denom`; restricting to the $61$ pairs with resolved signal $P_3(w\neq 0) > 0.01$ gives $\max|z_w| = 2.854$ and $\mathrm{rms}\,z_w = 0.982$ under `fixed_denom` ($2.822 / 0.974$ under `uncorr_quad`, while the separate temporal-twist pull $z_{t=1}$ reaches $3.680$ [$3.704$ fixed denominator] due to rare antiperiodic events deep in the gapped phase). On the frustrated $h < 0$ branch, size-graded parallel tempering across $24$ matched $(L, h)$ pairs ($19$ with resolved signal $P_3(w\neq 0) > 0.01$, yielding $80$ resolved pairs out of $96$ total across both wings) with schedules $(L, R, \beta_{\min}) = (6, 32, 1.0)$, $(9, 48, 1.0)$, and $(12, 64, 1.2)$ up to $\beta J = 2L$ ($h/J \in [-0.45, -0.05]$) yields $\max|z_w| = 2.810$ ($\mathrm{rms}\,z_w = 1.245$) under `uncorr_quad`, $\max|z_w| = 2.593$ ($\mathrm{rms}\,z_w = 1.179$) under `corr_pw0`, and $\max|z_{t=1\mid w=0}| = 2.134$ ($\mathrm{rms} = 1.064$; note slow temporal-parity exchange at $L=12$ inside the ordered phase) between independent $d = 3$ simulations and the reweighted $d = 2$ prediction (Fig. [3](#fig-3)(d)). Deep inside the $\mathcal{Z}(\mathrm{TY})$ topological phase at $L = 6, h = -0.05J$, the measured fractions $P_2(w \neq 0) = 0.6674(19)$ and $P_3(w \neq 0) = 0.6017(17)$ match the exact saturation limits $6/(d+7) = 2/3$ and $3/5$ within statistical errors ($z_w = +0.36$).

<a id='tab-S11'></a>

**Table S11.** Sampled projected probabilities across the eight spacetime twist sectors $(w_x, w_y, t)$ at $h/J = 0.105$, $\beta J = 2L$ for Doubled Ising ($d = 2$), together with rare non-Abelian winding probabilities $P_2(w \neq 0)$ at $h/J = 0.12$ (via free-energy stepping anchored at $h/J = 0.106$; a direct run saw zero events in $24{,}576$ samples) and summary metrics of the exact $d = 2 \to d = 3$ reweighting tests of Eq. ([S55](#eq-S55)) via Eq. ([S65](#eq-S65)).

| $L$ | $P(0,0,0)$ | $P(1,0,0),\ P(0,1,0),\ P(1,1,0)$ | $P(0,0,1)$ | $P(w, t=1)$ ($w \neq 0$) | $P_2(w \neq 0)$ ($h/J = 0.12$) |
| --- | --- | --- | --- | --- | --- |
| $6$ | $0.3750(46)$ | $0.0907(18),\ 0.0891(19),\ 0.0886(22)$ | $0.1167(22)$ | $0.0792\text{--}0.0803$ | — |
| $8$ | $0.3818(54)$ | $0.0866(19),\ 0.0906(19),\ 0.0874(20)$ | $0.1158(22)$ | $0.0781\text{--}0.0806$ | — |
| $12$ | $0.3819(59)$ | $0.0842(19),\ 0.0886(20),\ 0.0849(20)$ | $0.1190(24)$ | $0.0782\text{--}0.0833$ | $1.29(10)\times 10^{-6}$ |
| $16$ | $0.3870(58)$ | $0.0874(21),\ 0.0896(21),\ 0.0894(22)$ | $0.1145(23)$ | $0.0760\text{--}0.0785$ | $1.41(17)\times 10^{-11}$ |
| $d = 2 \to d = 3$ reweighting ($h > 0$, $61$ $P_3>0.01$ / $72$ all pairs, $L = 6\text{--}24$): $\max\|z_w\| = 2.854$ (`fixed_denom`), $2.822$ (`uncorr_quad`), $2.607$ (`corr_pw0`); $\mathrm{rms}\,z_w \le 0.982$. |  |  |  |  |  |
| $d = 2 \to d = 3$ reweighting ($h < 0$, $24$ pairs via PT $(6,32,1.0),(9,48,1.0),(12,64,1.2)$): $\max\|z_w\| = 2.810$ (`uncorr_quad`), $2.593$ (`corr_pw0`); $\mathrm{rms}\,z_w \approx 1.245$. |  |  |  |  |  |
| Deep $\mathcal{Z}(\mathrm{TY})$ saturation ($L = 6, h = -0.05J$): $P_2(w\neq 0) = 0.6674(19) \approx 2/3$, $P_3(w\neq 0) = 0.6017(17) \approx 3/5$. |  |  |  |  |  |

<a id='sec-S5'></a>
## Sec. V. Global Torus Holonomy Theorem, 167-Class Audit, and Morita Extensions

In Secs. [II](#sec-S2)–[IV](#sec-S4), we saw how Tambara–Yamagami models achieve full-space positivity by tracing out an internal Abelian subgroup. How does that compare with recent duality cures for finite-group lattice gauge theories, known as twisted quantum doubles $\mathcal{D}^\omega(G)$ [[9]](#ref-HuWanWu2013TQD), [[10]](#ref-Shackleton2026TQD)? Physically, a twisted quantum double is a discrete finite-group gauge theory decorated by a topological phase twist $\omega$ (the $(2+1)$D bosonic SPT phase twist whose Dijkgraaf–Witten action lives on 3D Euclidean spacetime $T^2\times S^1$). Shackleton's gauge construction [[10]](#ref-Shackleton2026TQD) treats conserved magnetic flux and includes a Double Semion test with finite-energy Gauss-law defects [[10, App. D]](#ref-Shackleton2026TQD). On a periodic torus, a closed vertex history can carry a spacetime phase $\Phi_\omega(a,b,c)$ even in a locally flat sector, and the trace over spatial holonomies retains this obstruction as $T \to 0$ for the Type-III example. Below we prove a general torus obstruction theorem governed by $\Phi_\omega$, audit all $167$ cohomology classes across our seven benchmark finite groups up to order $8$ ($\mathbb{Z}_2,\mathbb{Z}_3,\mathbb{Z}_4,S_3,D_4,Q_8,\mathbb{Z}_2^3$), and examine the conditions for transferring a gauge thermal trace through a local Morita circuit.

<a id='sec-S5-A'></a>

### V.A Hu–Wan–Wu lattice construction and the cobordism invariant $\Phi_\omega(a,b,c)$

To see physically why Shackleton's $\tilde{U}$ [[10]](#ref-Shackleton2026TQD) succeeds locally yet encounters a closed-torus obstruction, recall that $\tilde{U}$ is a globally nonlocal diagonal gauged-SPT phase unitary whose action we examine here on locally flat gauge configurations, and is therefore distinct from a locality-preserving full-space QCA. In this flat sector, any diagonal electric observable or diagonal electric-condensation term commutes directly with $\tilde{U}$ (zero mapping cost), while the nontrivial phase factors decorating local vertex operators $A_v^g$ cancel along contractible gauge patches by three-dimensional Dijkgraaf–Witten cobordism invariance ($O(1)$ local cost). However, a finite-temperature worldline trace $\Tr(\ee^{-\beta H})$ on a closed torus $T^2$ identifies the initial and final spatial slices with a global temporal twist, gluing the worldvolume cobordism into a closed 3-torus $T^3 = T^2 \times S^1$. On $T^3$, the topological Dijkgraaf–Witten partition amplitude $\Phi_\omega(a,b,c)$ carried by commuting noncontractible holonomies $(a,b,c)$ cannot be deformed away locally and directly determines whether finite-temperature vertex walks remain positive.
To formalize this exact boundary on $T^2$, let $G$ be a finite group and $\omega : G^3 \to U(1)$ a normalized $3$-cocycle satisfying $\omega(1,b,c) = \omega(a,1,c) = \omega(a,b,1) = 1$ and

<a id='eq-S66'></a>

$$
d\omega(a,b,c,d) = \frac{\omega(b,c,d)\,\omega(a,bc,d)\,\omega(a,b,c)}{\omega(ab,c,d)\,\omega(a,b,cd)} = 1 \qquad \forall\, a,b,c,d \in G. \tag{S66}
$$

Triangulate $T^2$ with $N_v$ vertices carrying a global total ordering $v_0 < v_1 < \dots < v_{N_v - 1}$. Orient every edge $(u, w)$ ($u < w$) from $u$ to $w$ with group label $g_{uw} \in G$ ($g_{wu} \equiv g_{uw}^{-1}$), give each triangle $\triangle = [p_0 < p_1 < p_2]$ an orientation $\varsigma(\triangle) \in \{+1,-1\}$, and let $B_p$ project onto local flatness $g_{p_0 p_1} g_{p_1 p_2} = g_{p_0 p_2}$.
Following Hu, Wan, and Wu [[9]](#ref-HuWanWu2013TQD) and Appendix C of Ref. [[10]](#ref-Shackleton2026TQD), on locally flat configurations the vertex operator $A_v^g$ inserts a virtual past vertex $v'$ ordered immediately before $v$ ($u < v' < v < w$ for all $u < v$ and $w > v$), assigns $g_{v'v} = g$, updates incident links ($g_{uv'} = g_{uv} g^{-1}$ for $u < v$, $g_{v'w} = g g_{vw}$ for $w > v$), and multiplies by the Dijkgraaf–Witten phase [[33]](#ref-DijkgraafWitten1990TQFT) of the triangular prism $\triangle \times [0,1]$:

<a id='eq-S67'></a>

$$
A_v^g |\{g_{uw}\}\rangle = \left[\prod_{\triangle = [p_0 < p_1 < p_2] \ni v} \omega_{\triangle, v}(g)^{\varepsilon(\triangle,v)}\right] |\{g'_{uw}\}\rangle, \tag{S67}
$$

where the three positions of $v$ in $\triangle = [p_0 < p_1 < p_2]$ yield:

<a id='eq-S68'></a>

$$
\begin{aligned}
v = p_0 &: \quad \text{tetrahedron } [v', v, p_1, p_2], \quad \varepsilon = +\varsigma(\triangle), \quad \omega(g, g_{v p_1}, g_{p_1 p_2})^{+\varsigma(\triangle)}, \\
v = p_1 &: \quad \text{tetrahedron } [p_0, v', v, p_2], \quad \varepsilon = -\varsigma(\triangle), \quad \omega(g_{p_0 v} g^{-1}, g, g_{v p_2})^{-\varsigma(\triangle)}, \\
v = p_2 &: \quad \text{tetrahedron } [p_0, p_1, v', v], \quad \varepsilon = +\varsigma(\triangle), \quad \omega(g_{p_0 p_1}, g_{p_1 v} g^{-1}, g)^{+\varsigma(\triangle)}.
\end{aligned} \tag{S68}
$$

On locally flat configurations, $A_v^g A_v^h = A_v^{gh}$ and $[A_u^g, A_v^h] = 0$ ($u \neq v$), and the twisted quantum double Hamiltonian reads $H_{\mathrm{TQD}} = -\sum_v A_v - \sum_p B_p$ with $A_v = |G|^{-1} \sum_{g \in G} A_v^g$ dressed by flatness projectors on triangles touching $v$.
Fix a locally flat configuration $|\{g_{uw}\}\rangle$ with commuting spatial holonomies $(a, b) \in G^2$ ($ab = ba$) based at $v_0$ along two generating cycles $\gamma_x, \gamma_y \in \pi_1(T^2, v_0)$. Every closed SSE walk returning to $|\{g_{uw}\}\rangle$ collapses to $\langle \{g_{uw}\} | \prod_v A_v^{c_v} | \{g_{uw}\} \rangle$. Since $g_{uw} \mapsto c_u g_{uw} c_w^{-1}$, returning to the same edge configuration forces parallel transport $c_w = g_{uw}^{-1} c_u g_{uw}$ along every edge. Setting $c_{v_0} = c$ fixes $c_v$ uniquely along contractible paths by flatness, while single-valued parallel transport around $\gamma_x$ returns $c = a^{-1} c a \implies ca = ac$ (and similarly $cb = bc$ around $\gamma_y$), forcing $c$ into the common centralizer

<a id='eq-S69'></a>

$$
c \in C_G(a,b) \equiv \{c \in G : ca = ac,\ cb = bc\}. \tag{S69}
$$

Applying $\prod_v A_v^{c_v}$ constructs a triangulated 3D spacetime slab (cobordism) $T^2 \times [0,1]$ whose identical top and bottom boundaries glue with temporal holonomy $c$ into a closed 3-torus $T^3 = T^2 \times S^1$ carrying a flat $G$-bundle with holonomies $(a,b,c)$. For a fixed flat bundle, the cocycle identity $d\omega = 1$ makes the product of oriented tetrahedron phases invariant under three-dimensional Pachner moves ($2 \leftrightarrow 3$ and $1 \leftrightarrow 4$). Thus the product over the entire triangulated cobordism equals the Dijkgraaf–Witten partition amplitude on the standard Kuhn triangulation of $[0,1]^3$, which subdivides the unit cube with edge holonomies $(a,b,c)$ into $3! = 6$ tetrahedra indexed by permutations $\pi \in S_3$ with orientation signs $\sgn(\pi)$:

<a id='eq-S70'></a>

$$
\langle \{g_{uw}\} | \prod_{v \in V} A_v^{c_v} | \{g_{uw}\} \rangle = \Phi_\omega(a,b,c) \equiv
\frac{\omega(a,b,c)\,\omega(b,c,a)\,\omega(c,a,b)}{\omega(b,a,c)\,\omega(a,c,b)\,\omega(c,b,a)}. \tag{S70}
$$

This reveals why Appendix C of Ref. [[10]](#ref-Shackleton2026TQD) overlooks a global torus obstruction: gluing identical initial and final $T^2$ slices yields a closed 3-torus $T^3$ with nontrivial topology, unlike a contractible 3-manifold. While $\Phi_\omega \equiv 1$ on the sphere $S^2$ ($a=b=1$) or when $c=1$, a nontrivial 3-cocycle can produce $\Phi_\omega(a,b,c) \neq 1$ on $T^3$.

<a id='sec-S5-B'></a>

### V.B Proof of the Global Torus Holonomy Theorem


<a id='lemma-S2'></a>

> **Lemma S2 (Algebraic properties of $\Phi_\omega$).** For every finite group $G$, normalized 3-cocycle $\omega$, and commuting triple $(a,b,c) \in G^3$:
> 1. Replacing $\omega$ by $\omega \cdot d\eta$ for any 2-cochain $\eta : G^2 \to U(1)$ leaves $\Phi_\omega(a,b,c)$ unchanged.
> 2. $\Phi_\omega(a,b,c)$ is totally antisymmetric under exchange of any two arguments and equals $+1$ whenever two arguments coincide.
> 3. Defining the dimensionally reduced (slant-product) phase $\beta_a(x,y) \equiv (i_a \omega)(x,y) = \frac{\omega(a,x,y)\,\omega(x,y,a)}{\omega(x,a,y)}$ along torus cycle $a$ on $C_G(a)$, $\beta_a$ is a 2-cocycle on $C_G(a)$ and obeys $\Phi_\omega(a,b,c) = \beta_a(b,c)/\beta_a(c,b)$.
> 4. For fixed commuting $(a,b)$, $c \mapsto \Phi_\omega(a,b,c)$ is a 1D character $\chi_{a,b} \in \Hom(C_G(a,b), U(1))$, and by antisymmetry $\Phi_\omega$ is multiplicative in each argument on commuting tuples.

*Proof.* (1) Substituting $(d\eta)(x,y,z) = \frac{\eta(y,z)\,\eta(x,yz)}{\eta(xy,z)\,\eta(x,y)}$ into $\Phi_{d\eta}(a,b,c)$ cancels the uncombined factors $\eta(y,z)$ and $\eta(x,y)$ separately in numerator and denominator; using $ab=ba, ac=ca, bc=cb$ pairs $\{\eta(a,bc),\eta(b,ca),\eta(c,ab)\}$ with $\{\eta(b,ac),\eta(a,cb),\eta(c,ba)\}$ and likewise for $\eta(xy,z)$, yielding $\Phi_{d\eta}(a,b,c) = 1$. (2) Antisymmetry and the formula $\Phi_\omega(a,b,c) = \beta_a(b,c)/\beta_a(c,b)$ are immediate rearrangements of Eq. ([S70](#eq-S70)). (3) For $x,y,z \in C_G(a)$, evaluating the alternating product $\frac{d\omega(x,a,y,z)\,d\omega(x,y,z,a)}{d\omega(a,x,y,z)\,d\omega(x,y,a,z)} = 1$ using $ax=xa$, $ay=ya$, $az=za$ cancels $\omega(x,y,z)$, $\omega(xa,y,z)=\omega(ax,y,z)$, $\omega(x,ay,z)=\omega(x,ya,z)$, and $\omega(x,y,za)=\omega(x,y,az)$, leaving $(d\beta_a)(x,y,z) = \frac{\beta_a(y,z)\,\beta_a(x,yz)}{\beta_a(xy,z)\,\beta_a(x,y)} = 1$. (4) The twisted group algebra $\mathbb{C}^{\beta_a}[C_G(a)]$ with $\tilde{T}_x \tilde{T}_y = \beta_a(x,y)\tilde{T}_{xy}$ is associative since $d\beta_a = 1$. For $b \in C_G(a)$ and $c \in C_G(a,b)$, $\tilde{T}_c \tilde{T}_b \tilde{T}_c^{-1} = \frac{\beta_a(c,b)}{\beta_a(b,c)} \tilde{T}_b = \Phi_\omega(a,b,c)^{-1} \tilde{T}_b$. Because conjugation by $\tilde{T}_{c_1 c_2} = \beta_a(c_1,c_2)^{-1}\tilde{T}_{c_1}\tilde{T}_{c_2}$ equals the composition of conjugations by $\tilde{T}_{c_1}$ and $\tilde{T}_{c_2}$, $\Phi_\omega(a,b,c_1 c_2) = \Phi_\omega(a,b,c_1)\Phi_\omega(a,b,c_2)$. $\square$

<a id='theorem-S2'></a>

> **Theorem S2 (Global Torus Holonomy Theorem).** For any finite group $G$ and 3-cocycle $\omega \in H^3(G,U(1))$, the following three statements are strictly equivalent:
> 1. $\Phi_\omega(a,b,c) = +1$ for every commuting triple $(a,b,c) \in G^3$.
> 2. For every $a \in G$, every commuting pair $(b,c)$ in $C_G(a)$ obeys $\beta_a(b,c) = \beta_a(c,b)$ (every conjugacy class of $C_G(a)$ is $\beta_a$-regular).
> 3. $\mathrm{GSD}(\mathcal{D}^\omega(G), T^2) = \mathrm{GSD}(\mathcal{D}(G), T^2)$.
> Whenever these fail, $\mathrm{GSD}(\mathcal{D}^\omega(G), T^2) < \mathrm{GSD}(\mathcal{D}(G), T^2)$ strictly, and every pair $(a,b)$ with $\chi_{a,b} \not\equiv 1$ hosts closed parallel-transported SSE walks $\prod_v A_v^{c_v}$ carrying non-positive or complex phase $\Phi_\omega(a,b,c) \neq 1$.

*Proof.* Equivalence $(1) \iff (2)$ is Lemma [S2](#lemma-S2)(3). Simple anyons of $\mathcal{D}^\omega(G)$ correspond to pairs $([a],\rho)$ where $[a]$ is a conjugacy class of $G$ and $\rho$ is an irreducible $\beta_a$-projective representation of $C_G(a)$ [[33]](#ref-DijkgraafWitten1990TQFT), [[9]](#ref-HuWanWu2013TQD). By Schur's theorem for projective representations, the number of inequivalent $\beta_a$-projective irreps of $H = C_G(a)$ equals the number of $\beta_a$-regular conjugacy classes $[b]_H$ (where $\beta_a(b,c) = \beta_a(c,b)$ for all $c \in C_H(b) = C_G(a,b)$). By Lemma [S2](#lemma-S2)(4), character orthogonality on $C_G(a,b)$ gives $|C_G(a,b)|^{-1}\sum_{c\in C_G(a,b)}\Phi_\omega(a,b,c) = 1$ if $\Phi_\omega(a,b,\cdot) \equiv 1$ and $0$ otherwise. Using $|[a]|\cdot|[b]_{C_G(a)}| = (|G|/|C_G(a)|)(|C_G(a)|/|C_G(a,b)|) = |G|/|C_G(a,b)|$ to cancel $|C_G(a,b)|^{-1}$ yields

<a id='eq-S71'></a>

$$
\mathrm{GSD}(\mathcal{D}^\omega(G), T^2) = \sum_{[a]} \sum_{[b]_{C_G(a)}} \frac{1}{|C_G(a,b)|} \sum_{c \in C_G(a,b)} \Phi_\omega(a,b,c)
= \frac{1}{|G|} \sum_{\substack{a,b,c \in G \\ ab=ba,\ ac=ca,\ bc=cb}} \Phi_\omega(a,b,c). \tag{S71}
$$

The same identity follows directly on the lattice by evaluating $\Tr_{\mathrm{flat}}(\prod_v A_v)$: choosing $|G|^{N_v - 1}$ gauge labels on a spanning tree of $N_v - 1$ edges rooted at $v_0$ plus the commuting holonomies $(a,b)$ uniquely fixes every remaining edge on the flat torus via $B_p = 1$, and summing over $c \in C_G(a,b)$ in $|G|^{-N_v}\sum_{\{c_v\}}\prod_v A_v^{c_v}$ yields Eq. ([S71](#eq-S71)). Since $\Phi_1 \equiv 1$ and $|\Phi_\omega| = 1$, each commuting pair $(a,b)$ contributes $+|C_G(a,b)|$ when $\chi_{a,b} \equiv 1$ and $0$ otherwise, proving $\mathrm{GSD}(\mathcal{D}^\omega(G),T^2) \le \mathrm{GSD}(\mathcal{D}(G),T^2)$ with equality if and only if $\Phi_\omega \equiv +1$ on all commuting triples. $\square$

<a id='corollary-S1'></a>

> **Corollary S1 (Rank-$\le 2$ Abelian subgroup criterion).** If every Abelian subgroup of $G$ is generated by at most two elements, then $\Phi_\omega(a,b,c) = +1$ identically for every $\omega \in H^3(G, U(1))$ and $\mathrm{GSD}(\mathcal{D}^\omega(G),T^2) = \mathrm{GSD}(\mathcal{D}(G),T^2)$. This holds for all cyclic groups $\mathbb{Z}_n$, all dihedral groups $D_n$ (including $S_3 = D_3$ and $D_4$), and all generalized quaternion groups $Q_{4n}$ (including $Q_8$).

*Proof.* Any commuting triple $(a,b,c) \in G^3$ generates an Abelian subgroup $A = \langle a,b,c \rangle \cong \mathbb{Z}_{d_1} \times \mathbb{Z}_{d_2}$ ($d_1 \mid d_2$, allowing $d_1 = 1$). By Künneth's theorem and universal coefficients, $H^3(A, U(1)) \cong \mathbb{Z}_{d_1} \oplus \mathbb{Z}_{d_2} \oplus \mathbb{Z}_{\gcd(d_1,d_2)}$ has no Type-III (three-cycle) factor and is generated by Type-I and Type-II (one- and two-cycle) representatives

<a id='eq-S72'></a>

$$
\omega_{\mathrm{I}}^{(i)}(x,y,z) = \exp\!\left[\frac{2\pi\ii}{d_i^2} x_i\bigl(y_i + z_i - [y_i + z_i]_{d_i}\bigr)\right], \qquad
\omega_{\mathrm{II}}(x,y,z) = \exp\!\left[\frac{2\pi\ii}{d_2\gcd(d_1,d_2)} x_1\bigl(y_2 + z_2 - [y_2 + z_2]_{d_2}\bigr)\right], \tag{S72}
$$

where $[u]_d \equiv u \bmod d \in \{0,\dots,d-1\}$. Both representatives are symmetric under exchanging $y \leftrightarrow z$, giving $\Phi_{\omega_{\mathrm{I}}} = \Phi_{\omega_{\mathrm{II}}} = +1$ identically, and cohomology invariance (Lemma [S2](#lemma-S2)(1)) extends this to all representatives of $[\omega|_A]$. In $D_n = \langle r,s \mid r^n = s^2 = 1, srs = r^{-1}\rangle$, every Abelian subgroup meets $\langle r \rangle$ with index $\le 2$ and needs $\le 2$ generators; in $Q_{4n}$, elements outside $\langle r \rangle$ commute only with $\{1, r^n\} \subset \langle r \rangle$ and square to $r^n$, so every Abelian subgroup is cyclic. $\square$

<a id='sec-S5-C'></a>

### V.C Exhaustive 167-class audit and $E_0 + 1$ finite-temperature breakdown

Solving the normalized bar-complex 3-cocycle equations via prime-power Smith normal form across $\mathbb{Z}_2$, $\mathbb{Z}_3$, $\mathbb{Z}_4$, $S_3$, $D_4$, $Q_8$, and $\mathbb{Z}_2^3$ covers $2+3+4+6+16+8+128 = 167$ cohomology classes [Fig. [S1](#fig-S1)(a)], cross-checked against $70{,}401$ class/triple $L = 3$ triangulated torus operator-product comparisons. Writing $\zeta_m = \ee^{2\pi\ii/m}$ and $\omega_3 = \zeta_3$, Tables [S12](#tab-S12) and [S13](#tab-S13) evaluate all $167$ classes directly on the twisted regular representation $T_x T_y = \beta_a(x,y) T_{xy}$ using the normalized cocycle generators of [`cohomology.py`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/code/tqd_holonomy/cohomology.py) [[10]](#ref-Shackleton2026TQD) (bar-complex convention $T_x T_y = \beta_a(x,y) T_{xy}$), reading topological spins $\theta_\alpha$ as the scalar eigenphases of $T_a$ on each simple block and computing Gauss sums $\tau_n = \sum_\alpha d_\alpha^2 \theta_\alpha^n$. Equal spin multisets or Gauss sums alone do not uniquely identify a braided modular category. Using the standard twisted-quantum-double trace identity $\tau_2 = \sum_{[a],\rho} (|[a]| d_\rho)^2 \theta_{[a],\rho}^2 = |G|\sum_{g^2=1}\omega(g,g,g)$ (since squaring a centralizer element $T_g$ on $g^2=1$ yields $\beta_g(g,g) = \omega(g,g,g)$ and character orthogonality collapses non-involution classes), for the dihedral group $D_4 = \langle r,s \mid r^4 = s^2 = 1, srs = r^{-1}\rangle$ ($|D_4| = 8$) with cohomology labels $(p,q,r) \in \mathbb{Z}_4 \times \mathbb{Z}_2^2$, summing over the six elements obeying $g^2 = 1$ (identity, half-turn, two even reflections, and two odd reflections) yields the closed-form check $\tau_2 = 8 \sum_{g^2 = 1} \omega(g,g,g) = 8\bigl[1 + (-1)^p + 2(-1)^q + 2(-1)^{q+r}\bigr]$, giving $\tau_2 = (32, 0, -32, 0)$ for $(q,r) = (0,0),(0,1),(1,0),(1,1)$ at each odd $p \in \{1,3\}$.

<a id='tab-S12'></a>

**Table S12.** Exhaustive cohomology audit across all $15$ classes of $\mathbb{Z}_2$, $\mathbb{Z}_3$, $\mathbb{Z}_4$, and $S_3$ in the `cohomology.py` bar-complex convention ($T_x T_y = \beta_a(x,y) T_{xy}$). All eight low-rank FDLU counterexamples analyzed in Ref. [[10]](#ref-Shackleton2026TQD) satisfy $\Phi_\omega \equiv +1$. In $(0,1)/(0,2)$ and $(1,1)/(1,2)$ of $S_3$, upper signs go together ($(0,1),(1,1)$ give $+6\sqrt{3}\,\ii$ and $\zeta_9^{1,4,7}$) and lower signs go together ($(0,2),(1,2)$ give $-6\sqrt{3}\,\ii$ and $\zeta_9^{-1,-4,-7}$).

| Group ($H^3$) | Class | $\mathrm{GSD}(T^2)$ | $\Phi_\omega$ (anom.) | $\tau_2,\ \tau_3$ | Anyon dimensions $d_\alpha$ & topological spins $\theta_\alpha$ |
| --- | --- | --- | --- | --- | --- |
| $\mathbb{Z}_2$ ($\mathbb{Z}_2$) | $(0)$ Toric Code | $4$ | $+1$ ($0/4$) | $+4,\ +2$ | $d=1$: $\{1^3, (-1)^1\}$ |
| $\mathbb{Z}_2$ ($\mathbb{Z}_2$) | $(1)$ Double Semion | $4$ | $+1$ ($0/4$) | $0,\ +2$ | $d=1$: $\{1^2, \ii^1, (-\ii)^1\}$ |
| $\mathbb{Z}_3$ ($\mathbb{Z}_3$) | $(0)$ | $9$ | $+1$ ($0/9$) | $+3,\ +9$ | $d=1$: $\{1^5, \omega_3^2, \bar{\omega}_3^2\}$ |
| $\mathbb{Z}_3$ ($\mathbb{Z}_3$) | $(1),(2)$ | $9$ | $+1$ ($0/9$) | $+3,\ \pm 3\sqrt{3}\,\ii$ | $d=1$: $\{1^3,\, (\zeta_9^{\pm 1, \pm 4, \pm 7})^2\}$ |
| $\mathbb{Z}_4$ ($\mathbb{Z}_4$) | $(0)$ | $16$ | $+1$ ($0/16$) | $+8,\ +4$ | $d=1$: $\{1^8, (-1)^4, \ii^2, (-\ii)^2\}$ |
| $\mathbb{Z}_4$ ($\mathbb{Z}_4$) | $(1),(3)$ | $16$ | $+1$ ($0/16$) | $0,\ +4$ | $d=1$: $\{1^4, \ii^2, (-\ii)^2,\, (\zeta_{16}^{\pm 1,\pm 5,\pm 9,\pm 13})^2\}$ |
| $\mathbb{Z}_4$ ($\mathbb{Z}_4$) | $(2)$ | $16$ | $+1$ ($0/16$) | $+8,\ +4$ | $d=1$: $\{1^6, (-1)^2,\, (\zeta_8^{1,3,5,7})^2\}$ |
| $S_3$ ($\mathbb{Z}_2 \times \mathbb{Z}_3$) | $(0,0)$ | $8$ | $+1$ ($0/18$) | $+24,\ +18$ | $d=1:\{1^2\}$; $d=2:\{1^2,\omega_3,\bar{\omega}_3\}$; $d=3:\{1,-1\}$ |
| $S_3$ ($\mathbb{Z}_2 \times \mathbb{Z}_3$) | $(0,1),(0,2)$ | $8$ | $+1$ ($0/18$) | $+24,\ \pm 6\sqrt{3}\,\ii$ | $d=1:\{1^2\}$; $d=2:\{1,\zeta_9^{\pm 1,\pm 4,\pm 7}\}$; $d=3:\{1,-1\}$ |
| $S_3$ ($\mathbb{Z}_2 \times \mathbb{Z}_3$) | $(1,0)$ | $8$ | $+1$ ($0/18$) | $-12,\ +18$ | $d=1:\{1^2\}$; $d=2:\{1^2,\omega_3,\bar{\omega}_3\}$; $d=3:\{\ii,-\ii\}$ |
| $S_3$ ($\mathbb{Z}_2 \times \mathbb{Z}_3$) | $(1,1),(1,2)$ | $8$ | $+1$ ($0/18$) | $-12,\ \pm 6\sqrt{3}\,\ii$ | $d=1:\{1^2\}$; $d=2:\{1,\zeta_9^{\pm 1,\pm 4,\pm 7}\}$; $d=3:\{\ii,-\ii\}$ |

<a id='tab-S13'></a>

**Table S13.** Exhaustive cohomology audit across all $152$ classes of $D_4$ ($16$), $Q_8$ ($8$), and $\mathbb{Z}_2^3$ ($128$) in the `cohomology.py` convention. All twists of $D_4$ and $Q_8$ obey $\Phi_\omega \equiv +1$, whereas every Type-III twist of $\mathbb{Z}_2^3$ takes both signs ($\pm 1$), producing $-1$ walks on $168/512$ commuting triples across $42/64$ spatial pairs ($\tau_2, \tau_3$ and dimension multiset in the last row refer to the pure representative $\omega_{\mathrm{III}}$).

| Group ($H^3$) | Class | $\mathrm{GSD}$ | $\Phi_\omega$ (anom.) | $\tau_2,\ \tau_3$ | Dimensions & spin spectrum (or identification) |
| --- | --- | --- | --- | --- | --- |
| $D_4$ ($\mathbb{Z}_4\times\mathbb{Z}_2^2$) | $(0,0,0)$ | $22$ | $+1$ ($0/40$) | $+48,\ +8$ | $d=1:\{1^8\}$; $d=2:\{1^6, (-1)^6, \ii, -\ii\}$ ($\mathcal{D}(D_4)$) |
| $D_4$ | $(0,0,1),(0,1,1)$ | $22$ | $+1$ ($0/40$) | $+16,\ +8$ | $d=1:\{1^8\}$; $d=2:\{1^4, (-1)^4, \ii^3, (-\ii)^3\}$ ($\mathcal{D}(Q_8)$) |
| $D_4$ | $(0,1,0)$ | $22$ | $+1$ ($0/40$) | $-16,\ +8$ | $d=1:\{1^8\}$; $d=2:\{1^2, (-1)^2, \ii^5, (-\ii)^5\}$ |
| $D_4$ | $(1,0,0)$ | $22$ | $+1$ ($0/40$) | $+32,\ +8$ | $d=1:\{1^4, (-\ii)^4\}$; $d=2:\{1^5, (-1)^4, \ii, \zeta_{16}^{1,5,9,13}\}$ |
| $D_4$ | $(1,0,1),(1,1,1)$ | $22$ | $+1$ ($0/40$) | $0,\ +8$ | $d=1:\{1^4, (-\ii)^4\}$; $d=2:\{1^3, (-1)^2, \ii^3, (-\ii)^2, \zeta_{16}^{1,5,9,13}\}$ |
| $D_4$ | $(1,1,0)$ | $22$ | $+1$ ($0/40$) | $-32,\ +8$ | $d=1:\{1^4, (-\ii)^4\}$; $d=2:\{1, \ii^5, (-\ii)^4, \zeta_{16}^{1,5,9,13}\}$ |
| $D_4$ | $(2,0,0)$ [$\mathrm{Rep}(H_8)$] | $22$ | $+1$ ($0/40$) | $+48,\ +8$ | $d=1:\{1^4, (-1)^4\}$; $d=2:\{1^6, (-1)^4, \zeta_8^{1,3,5,7}\}$ ($\mathcal{Z}(\mathrm{Rep}(H_8))$) |
| $D_4$ | $(2,0,1),(2,1,1)$ | $22$ | $+1$ ($0/40$) | $+16,\ +8$ | $d=1:\{1^4, (-1)^4\}$; $d=2:\{1^4, (-1)^2, \ii^2, (-\ii)^2, \zeta_8^{1,3,5,7}\}$ |
| $D_4$ | $(2,1,0)$ | $22$ | $+1$ ($0/40$) | $-16,\ +8$ | $d=1:\{1^4, (-1)^4\}$; $d=2:\{1^2, \ii^4, (-\ii)^4, \zeta_8^{1,3,5,7}\}$ |
| $D_4$ | $(3,0,0)$ | $22$ | $+1$ ($0/40$) | $+32,\ +8$ | $d=1:\{1^4, \ii^4\}$; $d=2:\{1^5, (-1)^4, -\ii, \zeta_{16}^{3,7,11,15}\}$ |
| $D_4$ | $(3,0,1),(3,1,1)$ | $22$ | $+1$ ($0/40$) | $0,\ +8$ | $d=1:\{1^4, \ii^4\}$; $d=2:\{1^3, (-1)^2, \ii^2, (-\ii)^3, \zeta_{16}^{3,7,11,15}\}$ |
| $D_4$ | $(3,1,0)$ | $22$ | $+1$ ($0/40$) | $-32,\ +8$ | $d=1:\{1^4, \ii^4\}$; $d=2:\{1, \ii^4, (-\ii)^5, \zeta_{16}^{3,7,11,15}\}$ |
| $Q_8$ ($\mathbb{Z}_8$) | All $8$ classes | $22$ | $+1$ ($0/40$) | — | $d_\alpha \in \{1^8, 2^{14}\}$ |
| $\mathbb{Z}_2^3$ ($\mathbb{Z}_2^7$) | $64$ Type-I/II | $64$ | $+1$ ($0/64$) | — | $d_\alpha \in \{1^{64}\}$, spins in $\{\pm 1, \pm\ii\}$ |
| $\mathbb{Z}_2^3$ ($\mathbb{Z}_2^7$) | $64$ Type-III | $22$ | $\pm 1$ ($42/64$, $168/512$) | $+48,\ +8$ ($\omega_{\mathrm{III}}$) | $d_\alpha \in \{1^8, 2^{14}\}$ (pure $\omega_{\mathrm{III}}$ matches $\mathcal{D}(D_4)$) |
For $G = \mathbb{Z}_2^3$, every Type-III cocycle $\omega_{\mathrm{III}}(g,h,k) = (-1)^{g_1 h_2 k_3}$ (possibly multiplied by any Type-I/II cocycle) gives $\Phi_\omega(a,b,c) = (-1)^{\det(a,b,c)}$ on $\mathbb{F}_2^3$. Across the $512$ commuting triples, $|\GL_3(\mathbb{F}_2)| = 7\times 6\times 4 = 168$ triples carry $\Phi_\omega = -1$. Among the $64$ spatial pairs $(a,b)$, the $42 = 7\times 6$ linearly independent pairs ($a \wedge b \neq 0$) each have four choices of $c$ with $\Phi_\omega = -1$, while the remaining $22$ pairs carry $\Phi_\omega \equiv +1$, matching $\mathrm{GSD} = 22$.
Crucially, these $42$ anomalous sectors break finite-temperature vertex-basis positivity on $T^2$ whenever the vertex terms $A_v$ are thermally populated (even with all spatial plaquettes kept flat, $B_p = 1$ everywhere) at an $O(1)$ gap independent of system size $L$. Fix an anomalous $(a,b)$ and omit a single vertex projector $A_{v_*}$. In $\prod_{v \neq v_*} A_v^{c_v}$, excluding $A_{v_*}$ forces $c_{v_*} = 1$, and parallel transport forces $c_v = 1$ at every vertex, yielding the exact trace

<a id='eq-S73'></a>

$$
\Tr_{\mathrm{flat},(a,b)}\!\left(\prod_{v \neq v_*} A_v\right) = |G|^{N_v - 1} \cdot \frac{1}{|G|^{N_v - 1}} \cdot 1 = 1. \tag{S73}
$$

Because all $A_v$ are commuting projectors and $\prod_v A_v = 0$ on an anomalous sector $(a,b)$, the joint projector $\bigl(\prod_{v \neq v_*} A_v\bigr)(1 - A_{v_*})$ has trace $1 - 0 = 1$, proving the existence of a unique eigenstate in sector $(a,b)$ with $B_p = 1$ everywhere, $A_v = 1$ at $N_v - 1$ vertices, and $A_{v_*} = 0$, at energy $E = -(N_v - 1) - N_p = E_0 + 1$ with $E_0 = -3L^2$ for the $L\times L$ triangulation ($N_v = L^2$ vertices and $N_p = 2L^2$ triangles; all $64$ Type-III classes were checked on $L = 3$, and $L = 4, 5$ checks for the pure representative $\omega_{\mathrm{III}}$ confirm $22$ sectors at $E_0$ and $42$ sectors at $E_0 + 1$). At any finite temperature $T = 1/\beta > 0$, each $E_0 + 1$ eigenstate carries relative Boltzmann factor $\ee^{-\beta} > 0$ compared to $E_0$ (independent of $L$, with normalized weight determined by the full partition function), and the corresponding closed parallel-transported walk $\prod_{v \in V} A_v^{c_v}$ generates a strictly negative SSE contribution: for the $L = 3$ triple $(a,b,c) = (1,2,4)$, the parallel-transport phase is $\Phi_\omega = -1$, the nine normalized vertex matrix elements give $-|G|^{-N_v} = -8^{-9} = -2^{-27}$, and one ordered Taylor word carries an additional factor $\beta^9/9!$ (whereas the symmetrized projector product $\prod_v A_v$ vanishes identically on $(a,b)$). This negative SSE word uses the Type-III $\mathbb{Z}_2^3$ vertex operators defined above (while Appendix D of Ref. [[10]](#ref-Shackleton2026TQD) tests the distinct $\mathbb{Z}_2$ Double Semion model with a finite-energy Gauss-law term). On the finite torus, the unrestricted flat-sector vertex SSE satisfies $\lim_{\beta\to\infty} Z / Z_{\mathrm{abs}} = 22/64 = 11/32$: the signed and absolute-weight traces share the same ground energy $E_0$, with ground-state multiplicities $22$ and $64$, respectively. Restricting the flat trace explicitly to the $22$ regular spatial holonomies restores nonnegative closed words at every temperature; similarly, trivial spatial holonomies on $S^2$ carry unit phase, and for the pure Type-III twist the untwisted Morita-equivalent $\mathrm{Vec}_{D_4}$ presentation ($\mathcal{D}(D_4) \simeq \mathcal{D}^{\omega_{\mathrm{III}}}(\mathbb{Z}_2^3)$) realizes the same bulk topological order with nonnegative gauge weights.

<a id='sec-S5-D'></a>

### V.D Depth-3 Morita circuits and the conditions for a thermal trace map

What does “Morita equivalence” mean on a lattice Hamiltonian? Morita-equivalent string-net inputs realize the same bulk topological order—for example, the untwisted group labels $\mathrm{Vec}_G$ (whose bonds carry group elements $g \in G$) and representation labels $\mathrm{Rep}(G)$ (whose bonds carry irreducible representations of $G$) give the same bulk anyons. The depth-3 circuit of Lootens *et al.* maps their fixed-point ground spaces and uses ancillary degrees of freedom on the extended spaces [[27]](#ref-LootensVancraeynestSchuchVerstraete2022Morita).
Mathematically, a unitary fusion category $\mathcal{C}$ is Morita equivalent to $\mathrm{Vec}_G^\omega$ (so that its Drinfeld center is braided equivalent to $\mathcal{D}^\omega(G)$, $\mathcal{Z}(\mathcal{C}) \simeq \mathcal{D}^\omega(G)$) if and only if $\mathcal{C} \simeq \mathcal{C}(G,\omega,H,\psi)$ for a subgroup $H \le G$ trivializing $[\omega|_H] = 1$ [[11]](#ref-Ostrik2003ModuleCategories), [[34]](#ref-EtingofNikshychOstrik2005Fusion). Lootens *et al.* [[27]](#ref-LootensVancraeynestSchuchVerstraete2022Morita) construct an explicit depth-3 local quantum circuit $V : \mathcal{H}_{\mathrm{ext}}(\mathcal{C}) \otimes \mathcal{H}_{\mathrm{anc}} \to \mathcal{H}_{\mathrm{ext}}(\mathrm{Vec}_G^\omega) \otimes \mathcal{H}_{\mathrm{anc}}'$ on the extended string-net space (attaching open legs and input plaquette ancillas initialized in $|0\rangle_p$, while producing output ancilla degrees of freedom $\mathcal{H}_{\mathrm{anc}}'$), pulling back any local operator $O$ on $\mathrm{Vec}_G^\omega$ to $V^\dagger O V$ at $O(1)$ circuit depth per fixed category. For a proposed thermal trace map, let $P_0$ and $P'_0$ select the intended input and output sectors with their ancillas in $|0\rangle$, and set $U_0 = P'_0 V P_0$. An isometry requires $U_0^\dagger U_0 = P_0$ (equivalently $P_0 V^\dagger P'_0 V P_0 = P_0$). To transfer the trace by this map, one also needs $U_0 U_0^\dagger = P'_0$ and $U_0 H_{\mathrm{in}} = H_{\mathrm{out}} U_0$ on the selected invariant sectors, including the perturbation. Equations (44)–(45) of Ref. [[27]](#ref-LootensVancraeynestSchuchVerstraete2022Morita) show that excited states can entangle with output ancillas and that projection can discard them; these sector and Hamiltonian identities remain to be established for the perturbed string-net examples below.
1. *Untwisted $\mathrm{Rep}(S_3)$ ($\omega = 1$).* Under the Buerschaper–Aguado group Fourier transform [[35]](#ref-BuerschaperAguado2009QD) to $\{|g_e\rangle\}$, the central irrep projector maps to $\Pi_\rho = \frac{d_\rho}{|G|} \sum_{g \in G} \overline{\chi_\rho(g)}\,\overrightarrow{X}^{(g)}$. Consequently, the vacuum-irrep string tension $-h\sum_e |1\rangle_e\langle 1|_e$ maps to $-\frac{h}{|G|}\sum_e \sum_{g\in G} \overrightarrow{X}_e^{(g)}$ (stoquastic in $\{|g_e\rangle\}$ for $h \ge 0$ even though edge shifts can create magnetic flux), whereas perturbing by $-h_E \Pi_E$ for the non-vacuum 2D irrep $E$ ($\chi_E = -1$ on 3-cycles, $d_E = 2$, $|S_3| = 6$) enters $-H$ as $+h_E \Pi_E$, producing off-diagonal single-edge matrix elements $+h_E (d_E / |S_3|) \chi_E = -h_E / 3$ on 3-cycles and negative three-step walks $(-h_E/3)^3 < 0$ for $h_E > 0$.
2. *Twisted $\mathrm{Rep}(S_3)$, $\mathcal{C}_1 = \mathcal{C}(S_3, \omega_{(0,1)}, \mathbb{Z}_2, 1)$ ($\omega \neq 1$).* The order-three class restricts to the identity class on $H = \{1, s\}$ because $H^3(\mathbb{Z}_2, U(1)) \cong \mathbb{Z}_2$ has order two. In the $r^i s^j$ encoding, the reflections $s, rs, r^2 s$ have $i = 0, 1, 2$, respectively; both elements of $H$ have $i = 0$, so the rotation cocycle in `cohomology.py` is identically unity on $H \times H \times H$ and $\psi \equiv 1$ suffices. The dual category $\mathcal{C}_1$ on three cosets $H \backslash S_3$ obeys exact $\mathrm{Rep}(S_3)$ fusion rules $\{1,\epsilon,X\}$ while breaking tetrahedral symmetry via nontrivial complex $6j$-symbols [[14]](#ref-HahnWolf2020GeneralizedSN), [[36]](#ref-EtingofKinserWalton2021TensorAlgebras), and its center $\mathcal{D}^{\omega_{(0,1)}}(S_3)$ has $\tau_3 = +6\sqrt{3}\,\ii \notin \mathbb{R}_{>0}$ in Table [S12](#tab-S12) (or $-6\sqrt{3}\,\ii$ for $(0,2)$), violating FDLU Gauss-sum and spin-permutation criteria [[7]](#ref-SmithGolanRingel2020Intrinsic), [[8]](#ref-SeoYouKimCho2025GaussSum). For each of the $18$ commuting spatial pairs, every compatible temporal holonomy has $\Phi_\omega = 1$ (Table [S12](#tab-S12)). In the flat gauge sector $B_{\triangle} = 1$, a diagonal perturbation such as $-J\sum_e \delta_{g_e \in \mathbb{Z}_3}$ preserves the nonnegative closed-history weights while allowing excitations of the vertex gauge projectors $A_v$, and large positive $J$ selects $\mathbb{Z}_3$ link labels with the restricted twist $\omega|_{\mathbb{Z}_3}$. A thermal SSE for the dual $\mathcal{C}_1$ Hamiltonian would require the excited-sector trace map above.
3. *Kac–Paljutkin $\mathrm{Rep}(H_8) \sim_{\mathrm{Morita}} \mathrm{Vec}_{D_4}^{\omega_{(2,0,0)}}$.* Among the four $\mathrm{TY}(\mathbb{Z}_2\times\mathbb{Z}_2)$ categories (input group order $d = |A| = 4$, $d_\sigma = 2$, $\mathcal{D}^2 = 8$), $\mathrm{Rep}(H_8)$ has center $\mathcal{Z}(\mathrm{Rep}(H_8)) \simeq \mathcal{D}^{\omega_{(2,0,0)}}(D_4)$ in Table [S13](#tab-S13) ($\tau_2 = +48, \tau_3 = +8$, bulk $d=2$ spins $\{1^6, (-1)^4, \zeta_8^{1,3,5,7}\}$). In the normalized Hamiltonian ([S9](#eq-S9)), Eq. ([S18](#eq-S18)) gives an explicit alternating-$\sigma$ four-step witness in $B_p$ of weight $-1/(2d^2)^4 = -2^{-20}$, corresponding to $-2^{-16}$ for $T_p = B_p^\sigma/\sqrt{d}$ (removing the $1/2$ projector factor) and $-2^{-8}$ when removing the full $(2d)^{-1} = 1/8$ Hamiltonian prefactor (i.e., evaluating four steps of $\sqrt{d}\, B_p^\sigma = d\,T_p$, yielding $-2^{-20}\cdot 8^4 = -2^{-8}$). Corollary [S1](#corollary-S1) ensures $\Phi_\omega \equiv +1$ in the flat $D_4$ gauge representation, while directly inside the native $\mathrm{TY}(\mathbb{Z}_2\times\mathbb{Z}_2)$ string-net basis, Sec. [III](#sec-S3) proves positive finite-$K_v$ SSE for any $\sigma$-grade tension $V(x)$ with $(m_0 = 16, g_0 = 10)$ and $(m_{w\neq 0} = 4, g_{w\neq 0} = 4)$, yielding $\Tr(W) = +4$ everywhere.

<a id='fig-S1'></a>

![Figure S1](figures/fig4_boundaries.svg)

**FIG. S1.** **Structural boundaries across twisted quantum doubles and Doubled Fibonacci.**
**a**, Torus holonomy audit across all $167$ phase-twist classes in $H^3(G,U(1))$, separating $103$ anomaly-free regular classes ($\Phi_\omega\equiv +1$) from all $64$ anomalous three-cycle $\mathbb{Z}_2^3$ Type-III classes (where some torus phases yield $\Phi_\omega=-1$). Inset details $344(+1)/168(-1)$ Type-III triples and $22(E_0)/42(E_0+1)$ spatial flux sectors (Sec. [V](#sec-S5)).
**b**, Operator nonzeros $\nnz(\tilde{P}_0)$ under sequential $F$-moves along $L$ anyon lines: Fibonacci spreads across $O((1+\sqrt{2})^L)$ nonzero entries ($48.78\%$ negative among counted nonzeros at $L=16$, versus $15.06\%$ of all $610^2$ entries) whereas Ising compresses to $2^{L/2}$ nonnegative entries. Inset compares $2\times 2$ fixed-excitation block dimensions $\dim\mathcal{H}_{\mathbf{b}}(k)$ ($k$ excited plaquettes) for Toric Code $(4,0,4,0,4)$, Fibonacci $L_k^2$, and Ising $2\cdot 3^k+1+6(-1)^k$ (Sec. [VI](#sec-S6)).


<a id='sec-S6'></a>
## Sec. VI. Doubled Fibonacci: Native Sign Obstruction and Branching Cost Wall

Finally, we turn to the most famous non-Abelian string-net beyond the Tambara–Yamagami family: the Doubled Fibonacci model, which hosts only two string types—the empty vacuum $1_{\mathrm{vac}}$ and one Fibonacci string $\tau$ obeying $\tau \otimes \tau = 1_{\mathrm{vac}} \oplus \tau$ with golden-ratio quantum dimension $\varphi = (1+\sqrt{5})/2$—and is universal for topological quantum computation. Unlike Tambara–Yamagami categories, Fibonacci strings carry no hidden invertible Abelian subgroup that can be traced out inside conserved blocks. In this section we pinpoint the sharp microscopic and complexity barriers that separate Doubled Fibonacci from our positive partial-trace regime: explicit three-step negative closed walks in the microscopic edge basis, local-rotation no-go theorems, and exponential $O((1+\sqrt{2})^L)$ operator branching along sequential diagonalization circuits.

<a id='sec-S6-A'></a>

### VI.A Explicit three-step negative closed walks

In the Fibonacci category, strings are $I = \{0, 1\} \equiv \{1_{\mathrm{vac}}, \tau\}$ (so bit $0$ denotes vacuum $1_{\mathrm{vac}}$ and bit $1$ denotes the non-Abelian string $\tau$) with $\tau \otimes \tau = 1_{\mathrm{vac}} \oplus \tau$, $d_{1_{\mathrm{vac}}} = 1$, $d_\tau = \varphi = (1+\sqrt{5})/2$, $\mathcal{D}^2 = 1 + \varphi^2 = 2 + \varphi$, and sole nontrivial $2\times 2$ associator block in the ordered basis $\{|0\rangle, |1\rangle\} = \{|1_{\mathrm{vac}}\rangle, |\tau\rangle\}$:

<a id='eq-S74'></a>

$$
F_\tau^{\tau\tau\tau} = \begin{pmatrix}
\varphi^{-1} & \varphi^{-1/2} \\
\varphi^{-1/2} & -\varphi^{-1}
\end{pmatrix}. \tag{S74}
$$

All other admissible $F$-symbols equal $+1$. On a honeycomb plaquette $p$, matching the Sec. [I](#sec-S1) associator convention via $[F_t^{abc}]_{ef} \equiv F(a,b,c;t,e,f)$, the matrix elements of $B_p$ (acting on the locally vertex-admissible configurations around face $p$, zero-extended otherwise) read [[1]](#ref-LevinWen2005StringNet)

<a id='eq-S75'></a>

$$
\langle k | B_p | j \rangle = \frac{1}{\mathcal{D}^2}\left(\delta_{kj} + \varphi \prod_{i=0}^5 \left[F_{k_i}^{a_i j_{i-1} \tau}\right]_{j_i, k_{i-1}}\right). \tag{S75}
$$

Although diagonal entries $\langle j | B_p | j \rangle \ge 0$ are non-negative, two independent three-step closed walks are strictly negative:
1. *Ordinary-hexagon summed-Hamiltonian witness.* Put $\tau$ ($1$) on all six external legs $a_i$ and all exterior edges of a single ordinary hexagon $p$, and consider the three admissible ring states $A = 111111$, $B = 010111$, and $C = 101011$. Setting $u = \varphi^{-1/2}$ and $v = \varphi^{-1}$, the six cyclic $F$-factors evaluate to:
   | Transition | Six cyclic $F$-factors | $\mathcal{D}^2 \langle k \| B_p \| j \rangle$ |
   | --- | --- | --- |
   | $A \to B$ | $1,\ u,\ 1,\ u,\ -v,\ -v$ | $+\varphi^{-2}$ |
   | $B \to C$ | $u,\ 1,\ v,\ 1,\ u,\ -v$ | $-\varphi^{-2}$ |
   | $C \to A$ | $-v,\ u,\ 1,\ u,\ 1,\ -v$ | $+\varphi^{-2}$ |
   Their product is $\langle A | B_p | C \rangle \langle C | B_p | B \rangle \langle B | B_p | A \rangle = -\varphi^{-6}/\mathcal{D}^6 < 0$ (multiplied by $J_p^3$ in $-H$ whenever face $p$ has $J_p > 0$). Whenever distinct hexagons share at most one edge ($L \ge 3$, verified directly on $4\times 4$ and $5\times 5$), each pair among $\{A,B,C\}$ differs on two or four edges, so no other $B_q$ ($q \neq p$) connects them. Adding any diagonal string tension $-h\sum_e |0\rangle_e\langle 0|$ leaves off-diagonal transitions unchanged, ruling out every diagonal many-body phase unitary by Theorem [S1](#theorem-S1) at any $h$.
2. *Minimal $2\times 2$ torus witness.* On the $2\times 2$ torus ($175$ globally vertex-admissible states, $322$ locally valid face-$0$ states out of $4{,}096$, $2{,}092$ term-labelled and $1{,}996$ summed undirected off-diagonal edges), the three admissible strings $z_1 = 000101110111$, $z_2 = 101110110111$, and $z_3 = 101111110111$ give $B_0$ amplitudes $(-\varphi^{-1}/\mathcal{D}^2,\, +\varphi^{-3/2}/\mathcal{D}^2,\, +\varphi^{-3/2}/\mathcal{D}^2)$ and three-step product $-\varphi^{-4}/\mathcal{D}^6 \approx -0.003080573 < 0$.

<a id='sec-S6-B'></a>

### VI.B Single-edge and product-rotation no-go theorems on Doubled Fibonacci

As a topologically degenerate string-net on $T^2$ ($\mathrm{GSD} = 4$), Doubled Fibonacci is already excluded from bounded-spread full-space product diagonalization by Proposition [S3](#proposition-S3), while local-basis/symmetry-preserving FDLU stoquastization is excluded under the conditional spin-set criterion of Ref. [[7]](#ref-SmithGolanRingel2020Intrinsic) assuming its universal wave-function-overlap conjecture (Sec. [II.D](#sec-S2_qca_nogo), noting that the Gauss-sum theorem of Ref. [[8]](#ref-SeoYouKimCho2025GaussSum) explicitly leaves Doubled Fibonacci unresolved). Turning directly to local basis rotations:

<a id='proposition-S4'></a>

> **Proposition S4 (Single-edge and vertex-preserving product rotation no-go on $2\times 2$ Fibonacci).** On a $2\times 2$ Doubled Fibonacci torus, (a) no single-edge $U(2)$ rotation $U_e$ removes negative closed walks, and (b) every tensor-product unitary $\bigotimes_e U_e$ preserving $P = \prod_v Q_v$ leaves closed-walk phases invariant.

*Proof.* (a) On every edge $e \in \{0,\dots,11\}$ of $2\times 2$ Fibonacci ($322$ locally valid configurations on face $p$), exhaustive graph enumeration verifies a negative closed cycle whose spectator configurations uniquely specify the label on edge $e$ within the full support of the face operators; Proposition [S1](#proposition-S1) then applies verbatim. (b) Preserving $P = \prod_v Q_v$ requires each $U_e$ to commute with the one-edge marginal $\operatorname{Tr}_{\neq e}(P)$. Across all $175$ globally admissible states of $2\times 2$ Fibonacci, every edge marginal has unequal counts $(50, 125)$ for $(0,1) = (1_{\mathrm{vac}}, \tau)$; because $50 \neq 125$ gives nondegenerate diagonal eigenvalues, every $U_e$ is forced to be diagonal, whose phases cancel around every closed walk. $\square$

<a id='sec-S6-C'></a>

### VI.C Fixed-syndrome growth and $O((1+\sqrt{2})^L)$ sequential non-Clifford branching

On $\mathcal{H}_{Q_v = 1}$, the commuting projectors $\{B_p\}$ partition the space into fixed-syndrome blocks $\mathcal{H}_{\mathbf{b}}(k)$ carrying *specified positions* of $k = \sum_p (1 - b_p)$ excited plaquettes ($B_p = 0$). Using the punctured-torus Verlinde formula [[37]](#ref-Vidal2022PartitionLW), [[38]](#ref-RitzZwilling2024Degeneracies),

<a id='eq-S76'></a>

$$
\dim \mathcal{H}_{\mathbf{b}}(k) = \sum_{\alpha \in \mathcal{Z}(\mathcal{C})} \left(\sum_{a \neq \mathbf{1}} n_{a,\mathbf{1}} \frac{S_{a\alpha}}{S_{\mathbf{1}\alpha}}\right)^k, \tag{S76}
$$

where $a$ and $\alpha$ range over simple bulk anyons in $\mathcal{Z}(\mathcal{C})$, $S_{a\alpha}$ is the modular $S$-matrix of $\mathcal{Z}(\mathcal{C})$, and $n_{a,\mathbf{1}}$ counts the multiplicity of the input vacuum $\mathbf{1} \in \mathcal{C}$ in the forgetful restriction of $a$, yields exact block dimensions on the $2\times 2$ torus ($N_p = 4$):
- $\mathbb{Z}_2$ Toric Code: $\dim \mathcal{H}_{\mathbf{b}}(k) = 4$ for even $k$ and $0$ for odd $k$ ($4, 0, 4, 0, 4$; summing over $\binom{4}{k}$ placements gives $4 + 24 + 4 = 32$).
- Doubled Ising: $\dim \mathcal{H}_{\mathbf{b}}(k) = 2\cdot 3^k + 1 + 6(-1)^k$ ($9, 1, 25, 49, 169$; summing over $\binom{4}{k}$ placements gives $9 + 4(1) + 6(25) + 4(49) + 169 = 528$).
- Doubled Fibonacci: the single-copy Fibonacci category has modular $S$-matrix $S^{\mathrm{Fib}} = \frac{1}{\sqrt{2+\varphi}}\bigl(\begin{smallmatrix} 1 & \varphi \\ \varphi & -1 \end{smallmatrix}\bigr)$ in basis $\{1_{\mathrm{vac}}, \tau\}$. In the doubled bulk phase $\mathcal{Z}(\mathrm{Fib}) = \mathrm{Fib}\boxtimes\overline{\mathrm{Fib}}$, combining chiral and antichiral strings $(x,\bar{y}) \mapsto x \otimes y$ leaves only $a = (\tau,\bar{\tau})$ among $a \neq \mathbf{1}$ containing vacuum $\mathbf{1}$ ($n_{a,\mathbf{1}} = 1$). Its tensor-square modular ratios $S_{(\tau,\bar{\tau}),\alpha}/S_{\mathbf{1},\alpha} = (S^{\mathrm{Fib}}_{\tau,x}/S^{\mathrm{Fib}}_{1,x})(S^{\mathrm{Fib}}_{\tau,y}/S^{\mathrm{Fib}}_{1,y})$ across the four bulk anyons $\alpha \in \{(\mathbf{1},\mathbf{1}), (\mathbf{1},\bar{\tau}), (\tau,\mathbf{1}), (\tau,\bar{\tau})\}$ are therefore $(\varphi^2, -1, -1, \varphi^{-2})$, giving $\dim \mathcal{H}_{\mathbf{b}}(k) = \varphi^{2k} + 2(-1)^k + \varphi^{-2k} = (\varphi^k + (-\varphi)^{-k})^2 = L_k^2 \sim \varphi^{2k}$ ($4, 1, 9, 16, 49$; summing over $\binom{4}{k}$ placements gives $4 + 4(1) + 6(9) + 4(16) + 49 = 175$).
Because any string tension (such as $P_e = |1\rangle_e\langle 1|_e$, the $\tau$-occupancy projector) fails to commute with $B_p$, even an exponential diagonalizer $U_{\mathrm{diag}}$ of $\{B_p\}$ couples distinct syndrome blocks directly: on $2\times 2$ Doubled Fibonacci, the off-diagonal $k = 0 \leftrightarrow k = 2$ coupling matrix of $P_e$ has four basis-invariant singular values equal to $1/\sqrt{5}$.
Finally, Table [S14](#tab-S14) and Fig. [S1](#fig-S1)(b) expose the algebraic contrast between Ising Clifford trees and Fibonacci non-Clifford branching when measuring internal fusion channels along a line of $L$ fundamental anyons fused sequentially to the vacuum, $(((\tau\otimes\tau)_{c_1}\otimes\tau)_{c_2}\cdots\otimes\tau)_{c_{L-1}=0}$ (where $c_k \in \{0,1\}$ labels the $k$-th internal fusion bond, $b_0 \equiv c_1$ is the first internal coordinate, and $c_{L-1}=0$ fixes the terminal total-charge sentinel so gate $L-2$ acts as the identity). We conjugate the single vacuum bond projector $P_0 = |0\rangle\langle 0|_{b_0}$ by a sequential sweep $U_{\mathrm{seq}} = G_{L-3}\cdots G_1$ of $L - 3$ active local $F$-moves. For Ising with fixed $\sigma$-lines and even $L$ in the left-associated fusion basis, odd-bond $F$-moves act as Clifford Hadamard gates $H$ and even-bond $F$-moves act as controlled-$Z$ gates $\mathrm{CZ}$, mapping $P_0 = \frac{1}{2}(I + Z_1)$ to the single multi-qubit Pauli projector $\tilde{P}_0 = U_{\mathrm{seq}} P_0 U_{\mathrm{seq}}^\dagger = \frac{1}{2}(I + X^{\otimes (L/2-1)})$, which contains $2\dim = 2^{L/2}$ entries equal to $+1/2$ and zero negative entries (turning into a non-Clifford controlled-Hadamard only when $\sigma$-vortices fluctuate dynamically in 2D). In Fibonacci, $F_\tau^{\tau\tau\tau}$ splits $|0\rangle\langle 0|$ into $\left(\begin{smallmatrix}\varphi^{-2}&\varphi^{-3/2}\\\varphi^{-3/2}&\varphi^{-1}\end{smallmatrix}\right)$ in the ordered $\{|0\rangle,|1\rangle\}$ basis, generating negative entries (reaching $47.58\%$ at $L=14$ and $48.78\%$ at $L=16$) and negative $3$-loops across all tested even sizes $L = 6,\dots,16$ in Table [S14](#tab-S14).
Remarkably, the exact strip operator $\tilde{P}_0$ remains strictly sparser than dense $F_{L-1}^2 \sim \varphi^{2L}$ growth:

<a id='proposition-S5'></a>

> **Proposition S5 (Exact $O((1+\sqrt{2})^L)$ sparsity of the Fibonacci sequential sweep).** In the left-associated fusion basis of $L$ Fibonacci $\tau$-anyons fused to vacuum ($\dim = F_{L-1}$), the conjugated vacuum bond projector $\tilde{P}_0 = U_{\mathrm{seq}} P_0 U_{\mathrm{seq}}^\dagger$ obeys
> <a id='eq-S77'></a>
> 
> $$
> \nnz(\tilde{P}_0) = O\!\left((1 + \sqrt{2})^L\right) = o(\varphi^{2L}), \tag{S77}
> $$
> because $(1+\sqrt{2})^2 \approx 5.8284 < \varphi^4 \approx 6.8541$.

*Proof.* Every admissible fusion chain $c = (c_0, c_1, \dots, c_{L-2})$ (with fixed boundary labels $c_0 = c_{L-2} = 1$, and terminal total-charge sentinel $c_{L-1} = 0$) contains no adjacent zeros (`00`). Active gate $k \in \{1, \dots, L-3\}$ updates only coordinate $c_k$, controlled by $(c_{k-1}, c_{k+1})$ (while gate $L-2$ sees $c_{L-1} = 0$, forcing $c_{L-2} = 1$ and acting trivially as the identity). Define the intermediate operators $M_j = G_j \cdots G_1 P_0 G_1^\dagger \cdots G_j^\dagger$ ($M_0 = P_0 = |0\rangle\langle 0|_{c_1} \otimes I_{>1}$). By induction on $j \in \{0,\dots,L-3\}$, right after gates $1,\dots,j$ have acted, $M_j$ is diagonal in coordinate $c_{j+1}$ and acts as the identity $I_{>j+1}$ on all suffix coordinates $> j+1$, while every remaining gate $G_k$ ($k > j$) leaves $c_j$ untouched. Now restrict to any sector with a common zero $c_j = c'_j = 0$: the no-`00` fusion constraint forces $c_{j+1} = c'_{j+1} = 1$, so the next gate $G_{j+1}$ sees control pair $(c_j, c_{j+2}) = (0, \cdot)$ (forcing $c_{j+1} = 1$) and therefore acts as the *identity*, leaving $M_{j+1}$ equal to the identity $I_{>j+1}$ on all suffix coordinates $> j+1$. Every subsequent gate $G_{j+2}, \dots, G_{L-3}$ then acts purely as a unitary $U_{\mathrm{suffix}}$ within that suffix Hilbert space (with its left boundary fixed at $c_{j+1} = 1$), preserving $U_{\mathrm{suffix}} I_{>j+1} U_{\mathrm{suffix}}^\dagger = I_{>j+1}$. Consequently, every nonzero matrix element $\langle c | \tilde{P}_0 | c' \rangle$ with $c_j = c'_j = 0$ must have identical suffixes $c_k = c'_k$ for all $k > j$. Let $m$ be the last mismatch index where $c_m \neq c'_m$ (taking $m = 0$ for diagonal elements). If $(c_k, c'_k) = (0,0)$ ever occurred at $k < m$, the suffix theorem would force $c_m = c'_m$, a contradiction. Therefore all paired coordinates $(c_k, c'_k)$ for $k = 1, \dots, m$ can take only the three states $\{01, 10, 11\}$, whose valid non-`00` steps obey the $3\times 3$ transfer matrix $\left(\begin{smallmatrix}0&1&1\\1&0&1\\1&1&1\end{smallmatrix}\right)$ of largest eigenvalue $1 + \sqrt{2} \approx 2.4142$. Summing over $m$ with an identical suffix of length $s$ (contributing $O(\varphi^s)$ choices with $\varphi < 1 + \sqrt{2}$) yields $\nnz(\tilde{P}_0) = O((1 + \sqrt{2})^L) = o(\varphi^{2L})$. $\square$

<a id='tab-S14'></a>

**Table S14.** Sparsity and sign structure of $\tilde{P}_0 = U_{\mathrm{seq}} P_0 U_{\mathrm{seq}}^\dagger$ across $L$ fundamental anyons fused to vacuum ($F_{L-1}$ denotes the $(L-1)$-th Fibonacci number with $F_0 = 0, F_1 = 1$). Nonzeros and negative entries are counted numerically with magnitude threshold $> 10^{-12}$; across every row, all $\dim = F_{L-1}$ diagonal entries are nonzero and positive.

| $L$ | Ising $\dim$ | Ising $\nnz(\tilde{P}_0)$ | Ising neg. / 3-loops | Fib. $\dim = F_{L-1}$ | Fib. $\nnz(\tilde{P}_0)$ | Fib. density | Fib. neg. entries (3-loop?) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $4$ | $2$ | $4$ | $0$ / False | $2$ | $4$ | $100.0\%$ | $0$ (False) |
| $6$ | $4$ | $8$ | $0$ / False | $5$ | $21$ | $84.0\%$ | $4$ (True) |
| $8$ | $8$ | $16$ | $0$ / False | $13$ | $111$ | $65.7\%$ | $36$ (True) |
| $10$ | $16$ | $32$ | $0$ / False | $34$ | $610$ | $52.8\%$ | $248$ (True) |
| $12$ | $32$ | $64$ | $0$ / False | $89$ | $3{,}451$ | $43.6\%$ | $1{,}560$ (True) |
| $14$ | $64$ | $128$ | $0$ / False | $233$ | $19{,}833$ | $36.5\%$ | $9{,}436$ (True) |
| $16$ | — | — | — | $610$ | $114{,}852$ | $30.9\%$ | $56{,}028$ (True) |
Likewise, in two dimensions, maintaining an explicit uncompressed sequential-circuit fusion frontier [[23]](#ref-ChenDuaHermeleStephenTantivasadakarnVanhoveZhao2024SQC) across width $m = \Theta(L) = \Theta(\sqrt{N})$ incurs $\Theta(\varphi^{\Theta(\sqrt{N})})$ frontier storage. The exact plaquette removal of König, Reichardt, and Vidal [[24]](#ref-KoenigReichardtVidal2009ER) requires $B_p = 1$ on each removed plaquette (property (iii) and Lemma 2), whereas a perturbation with $[V_e, B_p] \neq 0$ can couple this sector to $B_p = 0$. As a separate storage estimate, if a representation retains $n_c = c\log_b N_p$ independent seven-state variables, its space has dimension $7^{n_c} = N_p^{c\log_b 7}$ and a dense operator has $7^{2n_c} = N_p^{2c\log_b 7}$ entries; applying this estimate to a perturbed model requires constructing such a representation.
We separate these proven structural obstructions cleanly from open complexity questions: non-Clifford branching in explicit $F$-move circuits, the cost of explicitly storing a specified fusion frontier, and the hardness ($\mathrm{DQC1}$-completeness, the quantum complexity class of one clean qubit) of additively approximating Fibonacci Turaev–Viro invariants on general mapping tori [[25]](#ref-JordanAlagic2011TuraevViro) do not rule out every conceivable compressed non-diagonal classical reformulation of the uniform tension partition function. As Doubled Ising demonstrates—where negative $4$-step native walks and $2\cdot 3^k + 1 + 6(-1)^k$ block growth collapse to an $O(d^2 N)$ fiber trace once $\{1,\psi\}$ labels are traced out—whether an analogous algebraic compression exists for Doubled Fibonacci or non-integral $q$-deformed categories remains an open problem.

<a id='sec-S7'></a>
## Sec. VII. Index of Standalone Lean 4 Machine Verification and Physical Inputs

All analytical proofs in Sections [I](#sec-S1)–[VI](#sec-S6) are self-contained without reference to external software. To eliminate algebraic sign or combinatorics errors in the core identities, we mechanized the algebraic backbone in standalone Lean 4 (`Lean 4.20.0`, `Lake 5.0.0`) under [`lean/TYSignFree/`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/tree/main/lean/TYSignFree). A clean build runs $69$ public theorem axiom checks in [`VerifyAxioms.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/VerifyAxioms.lean) depending exclusively on Lean's standard kernel axioms (`propext`, `Quot.sound`, and `Classical.choice`; the finite $\mathbb{Z}_2^3$ kernel reductions depend only on `propext`), with zero custom axioms. To make the exact verification scope transparent, Table [S15](#tab-S15) lists both the verified Lean declarations and the physical hypotheses supplied as inputs from the derivations in Secs. [I](#sec-S1)–[VI](#sec-S6). Notice that this Lean package does *not* formalize the microscopic Fibonacci plaquette witness, the general microscopic $\mathrm{TY}$ lattice construction, the $O(d^2 N)$ spanning-tree fiber-counting algorithm, or Monte Carlo cluster detailed balance.

<a id='tab-S15'></a>

**Table S15.** Cross-reference index linking analytical arguments to the standalone Lean 4 formalizations under [`lean/TYSignFree/`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/tree/main/lean/TYSignFree), explicitly recording the physical inputs supplied to each formalized module.

| Analytical Result | Physical / Algebraic Inputs | Lean 4 Module | Verified Identifiers |
| --- | --- | --- | --- |
| Phase-quotient tactic | Commutative phase-group laws | [`Algebra.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/Algebra.lean) | `TY.GroupLike`, `TY.CommGroupLike`, |
|  |  |  | `TY.Phase.equal`, `phase` |
| Closed walks & rephasing | Edge transition weights on graph | [`Walk.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/Walk.lean) | `TY.Walk`, `TY.Walk.weight_reverse`, |
|  |  |  | `TY.Walk.closed_rephase` |
| Hen's criterion & $T^2$ no-go | Local-indistinguishability $c(O)$ | [`NoGoAndHen.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/NoGoAndHen.lean) | `TY.Walk.hen_criterion`, |
| (Thm. [S1](#theorem-S1), Prop. [S3](#proposition-S3)) | & separating product states |  | `TY.diagonalization_no_go` |
| Flip-word parity reduction | Commuting active involutions | [`FlipWord.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/FlipWord.lean) | `TY.SSE.word_by_parity`, |
| ($W = \prod_p T_p$) | & connected honeycomb parity |  | `TY.SSE.selected_even`, `TY.SSE.selected_odd` |
| Native 4-step walk, $\Tr(W)=+d$, | Four phases as input; | [`TambaraYamagami.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/TambaraYamagami.lean) | `TY.SSE.native_four_step`, |
| permutation basis, word trace, | `centerCounts` $(2d,c,2d)$, $b$-action, |  | `TY.SSE.all_faces_trace`, |
| & nonsquare $\sqrt{d}$ separation | `fiberRank` defining $m_0=d^2$, $m_{w\neq 0}=d$ |  | `TY.SSE.permutation_blocks`, |
|  | (equality derived outside Lean) |  | `TY.SSE.closed_word_trace`, |
|  |  |  | `TY.SSE.nonsquare_tqd_dimension` |
| 3-cocycle slant identity, | Normalized 3-cocycle | [`Cochains.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/Cochains.lean) | `TY.Torus.slant_identity`, |
| cohomology inv., $\chi_{a,b}$ | $\omega : G^3 \to \text{Abelian}$ |  | `TY.Torus.cohomology_invariance`, |
| (Lem. [S2](#lemma-S2)) |  |  | `TY.Torus.slant_cocycle`, |
|  |  |  | `TY.Torus.character_mul`, `TY.Torus.regular_iff` |
| Character orthogonality | Finite subgroup | [`Character.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/Character.lean) | `TY.Torus.shift_permutation`, |
|  |  |  | `TY.Torus.character_orthogonality` |
| Global Torus Holonomy Thm. | State-sum GSD $\times \|G\|$ as | [`TorusHolonomy.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/TorusHolonomy.lean) | `TY.Torus.torus_trace_count`, |
| (Thm. [S2](#theorem-S2)) | hypotheses for `gsd_comparison` |  | `TY.Torus.sharp_equivalence`, |
|  |  |  | `TY.Torus.gsd_comparison` |
| Exhaustive $\mathbb{Z}_2^3$ Type-III | Explicit `Fin 2` coords & cofactor $\det$ | [`TypeIII.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/TypeIII.lean) | `TY.Torus.TypeIII.determinant_phase`, |
| audit ($168/512$, $\mathrm{GSD}=22$) |  |  | `TY.Torus.TypeIII.negative_triples`, |
|  |  |  | `TY.Torus.TypeIII.anomalous_pairs`, |
|  |  |  | `TY.Torus.TypeIII.torus_gsd` |
| Axiom-cleanliness audit | All $69$ public theorem checks | [`VerifyAxioms.lean`](https://github.com/YinkaiYu/tambara-yamagami-sign-free/blob/main/lean/TYSignFree/VerifyAxioms.lean) | `#print axioms` checks (standard only) |

<a id='references'></a>
## References

<a id='ref-LevinWen2005StringNet'></a>**[1]** Michael A. Levin and Xiao-Gang Wen, *String-net condensation: A physical mechanism for topological phases*, Phys. Rev. B **71**, 045110 (2005). ([DOI](https://doi.org/10.1103/PhysRevB.71.045110), [arXiv:cond-mat/0404617](https://arxiv.org/abs/cond-mat/0404617))

<a id='ref-Sandvik1999SSE'></a>**[2]** Anders W. Sandvik, *Stochastic series expansion method with operator-loop update*, Phys. Rev. B **59**, R14157–R14160 (1999). ([DOI](https://doi.org/10.1103/PhysRevB.59.R14157), [arXiv:cond-mat/9902226](https://arxiv.org/abs/cond-mat/9902226))

<a id='ref-Wei2024Semigroup'></a>**[3]** Zhong-Chao Wei, *Semigroup approach to the sign problem in quantum Monte Carlo simulations*, Phys. Rev. B **110**, 075146 (2024). ([DOI](https://doi.org/10.1103/PhysRevB.110.075146), [arXiv:1712.09412](https://arxiv.org/abs/1712.09412))

<a id='ref-Hen2021GeometricPhases'></a>**[4]** Itay Hen, *Determining quantum Monte Carlo simulability with geometric phases*, Phys. Rev. Research **3**, 023080 (2021). ([DOI](https://doi.org/10.1103/PhysRevResearch.3.023080), [arXiv:2012.02022](https://arxiv.org/abs/2012.02022))

<a id='ref-BravyiHastingsMichalakis2010TQO'></a>**[5]** Sergey Bravyi, Matthew B. Hastings, and Spyridon Michalakis, *Topological quantum order: Stability under local perturbations*, J. Math. Phys. **51**, 093512 (2010). ([DOI](https://doi.org/10.1063/1.3490195), [arXiv:1001.0344](https://arxiv.org/abs/1001.0344))

<a id='ref-FreedmanHastings2020QCA'></a>**[6]** Michael Freedman and Matthew B. Hastings, *Classification of Quantum Cellular Automata*, Commun. Math. Phys. **376**, 1171–1222 (2020). ([DOI](https://doi.org/10.1007/s00220-020-03735-y), [arXiv:1902.10285](https://arxiv.org/abs/1902.10285))

<a id='ref-SmithGolanRingel2020Intrinsic'></a>**[7]** Adam Smith, Omri Golan, and Zohar Ringel, *Intrinsic sign problems in topological quantum field theories*, Phys. Rev. Research **2**, 033515 (2020). ([DOI](https://doi.org/10.1103/PhysRevResearch.2.033515), [arXiv:2005.05343](https://arxiv.org/abs/2005.05343))

<a id='ref-SeoYouKimCho2025GaussSum'></a>**[8]** Donghae Seo, Minyoung You, Hee-Cheol Kim, and Gil Young Cho, *Most Two-Dimensional Bosonic Topological Orders Forbid Sign-Problem-Free Quantum Monte Carlo Simulation: Nonpositive Gauss Sum as an Indicator*, Phys. Rev. Lett. **135**, 146602 (2025). ([DOI](https://doi.org/10.1103/c8n5-l11j), [arXiv:2503.21925](https://arxiv.org/abs/2503.21925))

<a id='ref-HuWanWu2013TQD'></a>**[9]** Yuting Hu, Yidun Wan, and Yong-Shi Wu, *Twisted quantum double model of topological phases in two dimensions*, Phys. Rev. B **87**, 125114 (2013). ([DOI](https://doi.org/10.1103/PhysRevB.87.125114), [arXiv:1211.3695](https://arxiv.org/abs/1211.3695))

<a id='ref-Shackleton2026TQD'></a>**[10]** Leyna Shackleton, *Twisted Quantum Doubles Are Sign Problem-Free*, Phys. Rev. Lett. **136**, 186503 (2026). ([DOI](https://doi.org/10.1103/j6h1-hzyz), [arXiv:2509.03708](https://arxiv.org/abs/2509.03708))

<a id='ref-Ostrik2003ModuleCategories'></a>**[11]** Viktor Ostrik, *Module categories over the Drinfeld double of a finite group*, Int. Math. Res. Not. **2003**, 1507–1520 (2003). ([DOI](https://doi.org/10.1155/S1073792803205079), [arXiv:math/0202130](https://arxiv.org/abs/math/0202130))

<a id='ref-TambaraYamagami1998SelfDual'></a>**[12]** Daisuke Tambara and Shigeru Yamagami, *Tensor Categories with Fusion Rules of Self-Duality for Finite Abelian Groups*, J. Algebra **209**, 692–707 (1998). ([DOI](https://doi.org/10.1006/jabr.1998.7558))

<a id='ref-GelakiNaiduNikshych2009Centers'></a>**[13]** Shlomo Gelaki, Deepak Naidu, and Dmitri Nikshych, *Centers of graded fusion categories*, Algebra Number Theory **3**, 959–990 (2009). ([DOI](https://doi.org/10.2140/ant.2009.3.959), [arXiv:0905.3117](https://arxiv.org/abs/0905.3117))

<a id='ref-HahnWolf2020GeneralizedSN'></a>**[14]** Alexander Hahn and Ramona Wolf, *Generalized string-net model for unitary fusion categories without tetrahedral symmetry*, Phys. Rev. B **102**, 115154 (2020). ([DOI](https://doi.org/10.1103/PhysRevB.102.115154), [arXiv:2004.07045](https://arxiv.org/abs/2004.07045))

<a id='ref-SchulzBurnell2016Frustrated'></a>**[15]** Marc D. Schulz and Fiona J. Burnell, *Frustrated topological symmetry breaking: geometrical frustration and anyon condensation*, Phys. Rev. B **94**, 165110 (2016). ([DOI](https://doi.org/10.1103/PhysRevB.94.165110), [arXiv:1510.08104](https://arxiv.org/abs/1510.08104))

<a id='ref-BloteDeng2002TFIM'></a>**[16]** Henk W. J. Blöte and Youjin Deng, *Cluster Monte Carlo simulation of the transverse Ising model*, Phys. Rev. E **66**, 066110 (2002). ([DOI](https://doi.org/10.1103/PhysRevE.66.066110))

<a id='ref-KandelBenAvDomany1990Cluster'></a>**[17]** Daniel Kandel, Radel Ben-Av, and Eytan Domany, *Cluster dynamics for fully frustrated systems*, Phys. Rev. Lett. **65**, 941–944 (1990). ([DOI](https://doi.org/10.1103/PhysRevLett.65.941))

<a id='ref-BiswasRakalaDamle2016Cluster'></a>**[18]** Sounak Biswas, Geet Rakala, and Kedar Damle, *Quantum cluster algorithm for frustrated Ising models in a transverse field*, Phys. Rev. B **93**, 235103 (2016). ([DOI](https://doi.org/10.1103/PhysRevB.93.235103), [arXiv:1512.00931](https://arxiv.org/abs/1512.00931))

<a id='ref-Hasenbusch2019XY'></a>**[19]** Martin Hasenbusch, *Monte Carlo study of an improved clock model in three dimensions*, Phys. Rev. B **100**, 224517 (2019). ([DOI](https://doi.org/10.1103/PhysRevB.100.224517), [arXiv:1910.05916](https://arxiv.org/abs/1910.05916))

<a id='ref-CampostriniHasenbuschPelissettoVicari2006XY'></a>**[20]** Massimo Campostrini, Martin Hasenbusch, Andrea Pelissetto, and Ettore Vicari, *Theoretical estimates of the critical exponents of the superfluid transition in $^{4}\mathrm{He}$ by lattice methods*, Phys. Rev. B **74**, 144506 (2006). ([DOI](https://doi.org/10.1103/PhysRevB.74.144506), [arXiv:cond-mat/0605083](https://arxiv.org/abs/cond-mat/0605083))

<a id='ref-HeinrichBurnellFidkowskiLevin2016SET'></a>**[21]** Chris Heinrich, Fiona Burnell, Lukasz Fidkowski, and Michael Levin, *Symmetry-enriched string nets: Exactly solvable models for SET phases*, Phys. Rev. B **94**, 235136 (2016). ([DOI](https://doi.org/10.1103/PhysRevB.94.235136), [arXiv:1606.07816](https://arxiv.org/abs/1606.07816))

<a id='ref-Hasenbusch2010Ising3D'></a>**[22]** Martin Hasenbusch, *Finite size scaling study of lattice models in the three-dimensional Ising universality class*, Phys. Rev. B **82**, 174433 (2010). ([DOI](https://doi.org/10.1103/PhysRevB.82.174433))

<a id='ref-ChenDuaHermeleStephenTantivasadakarnVanhoveZhao2024SQC'></a>**[23]** Xie Chen, Arpit Dua, Michael Hermele, David T. Stephen, Nathanan Tantivasadakarn, Robijn Vanhove, and Jing-Yu Zhao, *Sequential Quantum Circuits as Maps between Gapped Phases*, Phys. Rev. B **109**, 075116 (2024). ([DOI](https://doi.org/10.1103/PhysRevB.109.075116), [arXiv:2307.01267](https://arxiv.org/abs/2307.01267))

<a id='ref-KoenigReichardtVidal2009ER'></a>**[24]** Robert König, Ben W. Reichardt, and Guifré Vidal, *Exact entanglement renormalization for string-net models*, Phys. Rev. B **79**, 195123 (2009). ([DOI](https://doi.org/10.1103/PhysRevB.79.195123), [arXiv:0806.4583](https://arxiv.org/abs/0806.4583))

<a id='ref-JordanAlagic2011TuraevViro'></a>**[25]** Stephen P. Jordan and Gorjan Alagic, *Approximating the Turaev-Viro Invariant of Mapping Tori is Complete for One Clean Qubit*, Theory of Quantum Computation, Communication, and Cryptography **6745**, 53–72 (2014). ([DOI](https://doi.org/10.1007/978-3-642-54429-3_5), [arXiv:1105.5100](https://arxiv.org/abs/1105.5100))

<a id='ref-LinLevinBurnell2021GeneralizedSN'></a>**[26]** Chien-Hung Lin, Michael Levin, and Fiona J. Burnell, *Generalized string-net models: A thorough exposition*, Phys. Rev. B **103**, 195155 (2021). ([DOI](https://doi.org/10.1103/PhysRevB.103.195155), [arXiv:2012.14424](https://arxiv.org/abs/2012.14424))

<a id='ref-LootensVancraeynestSchuchVerstraete2022Morita'></a>**[27]** Laurens Lootens, Bram Vancraeynest-De Cuiper, Norbert Schuch, and Frank Verstraete, *Mapping between Morita-equivalent string-net states with a constant depth quantum circuit*, Phys. Rev. B **105**, 085130 (2022). ([DOI](https://doi.org/10.1103/PhysRevB.105.085130), [arXiv:2112.12757](https://arxiv.org/abs/2112.12757))

<a id='ref-KandelDomany1991General'></a>**[28]** Daniel Kandel and Eytan Domany, *General cluster Monte Carlo dynamics*, Phys. Rev. B **43**, 8539–8548 (1991). ([DOI](https://doi.org/10.1103/PhysRevB.43.8539))

<a id='ref-BurnellSimonSlingerland2011Condensation'></a>**[29]** F. J. Burnell, Steven H. Simon, and J. K. Slingerland, *Condensation of achiral simple currents in topological lattice models: Hamiltonian study of topological symmetry breaking*, Phys. Rev. B **84**, 125434 (2011). ([DOI](https://doi.org/10.1103/PhysRevB.84.125434), [arXiv:1104.1701](https://arxiv.org/abs/1104.1701))

<a id='ref-SchulzDusuelMisguichSchmidtVidal2014Ising'></a>**[30]** M. D. Schulz, S. Dusuel, G. Misguich, K. P. Schmidt, and J. Vidal, *Ising anyons with a string tension*, Phys. Rev. B **89**, 201103(R) (2014). ([DOI](https://doi.org/10.1103/PhysRevB.89.201103), [arXiv:1401.1033](https://arxiv.org/abs/1401.1033))

<a id='ref-MoessnerSondhi2001Frustration'></a>**[31]** R. Moessner and S. L. Sondhi, *Ising models of quantum frustration*, Phys. Rev. B **63**, 224401 (2001). ([DOI](https://doi.org/10.1103/PhysRevB.63.224401), [arXiv:cond-mat/0011250](https://arxiv.org/abs/cond-mat/0011250))

<a id='ref-IsakovMoessner2003Interplay'></a>**[32]** S. V. Isakov and R. Moessner, *Interplay of quantum and thermal fluctuations in a frustrated magnet*, Phys. Rev. B **68**, 104409 (2003). ([DOI](https://doi.org/10.1103/PhysRevB.68.104409), [arXiv:cond-mat/0302105](https://arxiv.org/abs/cond-mat/0302105))

<a id='ref-DijkgraafWitten1990TQFT'></a>**[33]** Robbert Dijkgraaf and Edward Witten, *Topological gauge theories and group cohomology*, Commun. Math. Phys. **129**, 393–429 (1990). ([DOI](https://doi.org/10.1007/BF02096988))

<a id='ref-EtingofNikshychOstrik2005Fusion'></a>**[34]** Pavel Etingof, Dmitri Nikshych, and Viktor Ostrik, *On fusion categories*, Ann. of Math. (2) **162**, 581–642 (2005). ([DOI](https://doi.org/10.4007/annals.2005.162.581), [arXiv:math/0203060](https://arxiv.org/abs/math/0203060))

<a id='ref-BuerschaperAguado2009QD'></a>**[35]** Oliver Buerschaper and Miguel Aguado, *Mapping Kitaev's quantum double lattice models to Levin and Wen's string-net models*, Phys. Rev. B **80**, 155136 (2009). ([DOI](https://doi.org/10.1103/PhysRevB.80.155136), [arXiv:0907.2670](https://arxiv.org/abs/0907.2670))

<a id='ref-EtingofKinserWalton2021TensorAlgebras'></a>**[36]** Pavel Etingof, Ryan Kinser, and Chelsea Walton, *Tensor algebras in finite tensor categories*, Int. Math. Res. Not. **2021**, 18529–18572 (2021). ([DOI](https://doi.org/10.1093/imrn/rnz332), [arXiv:1906.02828](https://arxiv.org/abs/1906.02828))

<a id='ref-Vidal2022PartitionLW'></a>**[37]** Julien Vidal, *Partition function of the Levin-Wen model*, Phys. Rev. B **105**, L041110 (2022). ([DOI](https://doi.org/10.1103/PhysRevB.105.L041110), [arXiv:2108.13425](https://arxiv.org/abs/2108.13425))

<a id='ref-RitzZwilling2024Degeneracies'></a>**[38]** Anna Ritz-Zwilling, Jean-Noël Fuchs, Steven H. Simon, and Julien Vidal, *Topological and nontopological degeneracies in generalized string-net models*, Phys. Rev. B **109**, 045130 (2024). ([DOI](https://doi.org/10.1103/PhysRevB.109.045130), [arXiv:2309.00343](https://arxiv.org/abs/2309.00343))
