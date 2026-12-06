# Three-Dimensional Clifford QCAs for Sign-Problem-Free Quantum Monte Carlo

In two spatial dimensions, every unconstrained locality-preserving unitary on a tensor-product Hilbert space factors stably into a finite-depth local unitary (FDLU) circuit composed with a lattice coordinate shift [1]. Bypassing FDLU topological sign obstructions in two dimensions therefore requires restricting dualities to conserved sectors or constrained operator subalgebras, as realized for twisted quantum doubles [7] and Tambara–Yamagami string-net transitions ([01_tambara_yamagami_positive_sse.md](./01_tambara_yamagami_positive_sse.md), [02_beyond_fdlu_framework_and_boundaries.md](./02_beyond_fdlu_framework_and_boundaries.md)).

Two spatial dimensions restrict unconstrained local operators. By contrast, three spatial dimensions host Clifford QCAs outside FDLU equivalence, enabling $O(1)$ sign-free stochastic series expansion (SSE) [5] on the full spin Hilbert space. Using the exact involutionary representative $\tilde{\alpha}_{3F}$ constructed by Shirley et al. [12], we formulate two three-dimensional non-integrable spin models—the perturbed three-fermion Walker–Wang model ($\mathrm{GSD} = 1$) [22] and a coupled twisted non-CSS $\mathbb{Z}_2$ gauge–Higgs model ($\mathrm{GSD} = 8 \to 1$)—that suffer unconditional four-step $-1$ SSE loops in the physical computational basis yet map in $O(1)$ operations per site to strictly stoquastic dual Hamiltonians. Exact diagonalization and parallel-tempering SSE simulations up to $6{,}000$ qubits confirm exact isospectrality, $\langle \mathrm{sign} \rangle \equiv 1$, and sharp first-order confinement into the three-fermion Walker–Wang phase. Contrasting these constructions against the three-dimensional fermionic toric code (`FcBl`) [14, 15] then pinpoints the exact boundary set by point-fermion statistics.

---

## 1. Why Three Dimensions Breaks the Two-Dimensional Tensor-Product Barrier

Consider a family of bounded-degree $d$-dimensional lattices carrying finite-dimensional local Hilbert spaces on $\mathcal{H}_{\mathrm{full}} = \bigotimes_x \mathcal{H}_x$. A unitary automorphism $U$ on $\mathcal{H}_{\mathrm{full}}$ is an unconstrained QCA of spread $r = O(1)$ if, for every spatial region $R$ and every operator $O_R$ supported in $R$, both $U O_R U^\dagger$ and $U^\dagger O_R U$ act within the $r$-neighborhood $R^{+r} = \{x : \operatorname{dist}(x, R) \le r\}$.

In $d = 2$, Freedman and Hastings [1] proved that under ancilla stabilization by local product spaces, every unconstrained QCA factors as an FDLU circuit composed with a lattice shift $\Pi$. Two structural consequences follow for Monte Carlo sign removal:

1. A lattice shift $\Pi$ relabels sites in a local product basis without altering the signs or magnitudes of matrix elements.
2. An FDLU circuit preserves the modular $(S, T)$ data and higher Gauss sums of a two-dimensional topological phase, leaving the intrinsic FDLU sign obstructions of Smith, Golan, and Ringel [2] and Seo, You, Kim, and Cho [3] intact. At the same time, topological local indistinguishability $P O P = c(O) P$ excludes any bounded-spread unitary on $\mathcal{H}_{\mathrm{full}}$ that diagonalizes a degenerate torus ground space ($\mathrm{GSD} > 1$) into a product basis [4].

In two dimensions, therefore, any $O(1)$-computable cure beyond FDLU must act on a constrained subalgebra or conserved symmetry sector.

In $d = 3$, this constraint disappears on the full unconstrained tensor-product space. Haah [10] and Haah, Fidkowski, and Hastings [11] constructed three-dimensional Clifford QCAs representing a nontrivial $\mathbb{Z}_2$ element of the three-dimensional Clifford QCA Witt group, and proved that no finite-depth Clifford circuit plus lattice shifts can implement them. Kwan, Long, and Haah [13] subsequently proved unconditionally that the three-fermion QCA $\alpha_{3F}$ cannot be decomposed into any general (possibly non-Clifford) FDLU circuit plus shifts, even with ancilla stabilization. Because a Clifford QCA maps every Pauli generator to a bounded-support Pauli word via finite polynomial arithmetic, both conjugating a Hamiltonian $H_{\mathrm{phys}} = \alpha(H_0)$ and mapping physical observables $O_{\mathrm{phys}} \mapsto \alpha^{-1}(O_{\mathrm{phys}})$ cost $O(1)$ arithmetic operations per lattice site across the entire Hilbert space.

Not every three-dimensional non-FDLU QCA shares this immediate Monte Carlo practicality. In Shirley et al. [12, Sec. II and Appendix B], condensing the transparent bulk $\mathbb{Z}_2$ boson in the $\mathbb{Z}_4^{(1)}$ Walker–Wang model yields a QCA $\alpha_1$ pumping chiral semion surface topological order [8, 12], whose modified stabilizers are non-Pauli operators in the Clifford hierarchy and whose commuting flippers are not given in closed Pauli form. By contrast, the involutionary Clifford QCA $\tilde{\alpha}_{3F}$ [12, Appendix E] supplies closed-form bounded Pauli images directly suited for large-scale SSE simulation.

---

## 2. Exact Involutionary Three-Fermion Clifford QCA ($\tilde{\alpha}_{3F}$)

We adopt the cubic-lattice formulation of Shirley et al. [12, Appendix E], which simplifies the three-fermion QCA into an exact involution $\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$.

### 2.1 Cubic-Lattice Hilbert Space and Symplectic Laurent Formalism

Take an $L_x \times L_y \times L_z$ periodic cubic lattice with unit cells indexed by $\mathbf{r} = (x, y, z) \in \mathbb{Z}^3$. Each unit cell contains three directed edges emanating from $(x, y, z)$ along $+\hat{x}$, $+\hat{y}$, and $+\hat{z}$, and two qubits (flavors $a \in \{1, 2\}$) reside on each edge. The $6$ qubits in a unit cell are ordered as
$$q \in \{ (1,x),\; (1,y),\; (1,z),\; (2,x),\; (2,y),\; (2,z) \}.$$

In the Laurent-polynomial symplectic formalism over $\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]$, a translationally generated Pauli operator is encoded by a $12$-component column vector
$$v = \begin{pmatrix} v_{Z,1} \\ v_{Z,2} \\ v_{X,1} \\ v_{X,2} \end{pmatrix}, \qquad v_{Z,a}, v_{X,a} \in \left(\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]\right)^3,$$
where a monomial $x^{\Delta x} y^{\Delta y} z^{\Delta z}$ in row $(Z, a, \mu)$ or $(X, a, \mu)$ places a $Z$ or $X$ operator on qubit $(a, \mu)$ in cell $\mathbf{r} + (\Delta x, \Delta y, \Delta z)$. Writing spatial inversion as $\overline{f}(x, y, z) \equiv f(x^{-1}, y^{-1}, z^{-1})$ and $M^\dagger \equiv \overline{M}^T$, two translated Pauli operators $v(\mathbf{r})$ and $w(\mathbf{r}')$ commute everywhere if and only if $v^\dagger \Omega_{12} w = 0$, with the $12 \times 12$ symplectic form over $\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]$ given by
$$\Omega_{12} = \begin{pmatrix} 0 & I_6 \\ I_6 & 0 \end{pmatrix}.$$

### 2.2 Exact $12 \times 12$ Symplectic Laurent Matrix

Ordering the rows as $(Z_{1,x}, Z_{1,y}, Z_{1,z}, Z_{2,x}, Z_{2,y}, Z_{2,z}, X_{1,x}, X_{1,y}, X_{1,z}, X_{2,x}, X_{2,y}, X_{2,z})^T$, the automorphism $\tilde{\alpha}_{3F}$ maps the single-qubit generators according to
$$\tilde{\alpha}_{3F}(Z_{1,\mu}) = B_{1,\mu}, \qquad \tilde{\alpha}_{3F}(Z_{2,\mu}) = B_{2,\mu}, \qquad \tilde{\alpha}_{3F}(X_{1,\mu}) = F_{1,\mu}, \qquad \tilde{\alpha}_{3F}(X_{2,\mu}) = F_{2,\mu},$$
with $12 \times 12$ symplectic matrix $\tilde{\alpha}_{3F} = \begin{pmatrix} B_1 & B_2 & F_1 & F_2 \end{pmatrix}$ given block-by-block over $\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]$ by

$$B_1 = \begin{pmatrix}
1 & 0 & 0 \\
0 & 1 & 0 \\
0 & 0 & 1 \\
xyz + x & xy + y & xyz + yz \\
\frac{x}{y} + x & xyz + xy + x + 1 & xyz + xz \\
\frac{x}{z} + x & \frac{xy}{z} + xy & xy + 1 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
0 & yz + y & yz + z \\
xz + x & 0 & xz + z \\
xy + x & xy + y & 0
\end{pmatrix}, \qquad
B_2 = \begin{pmatrix}
\frac{1}{yz} + 1 & \frac{1}{xz} + \frac{1}{z} & \frac{1}{x} + 1 \\
\frac{1}{y^2 z} + \frac{1}{yz} & \frac{1}{xyz} + \frac{1}{yz} + \frac{1}{z} + 1 & \frac{1}{y} + 1 \\
\frac{1}{yz^2} + \frac{1}{yz} & \frac{1}{z^2} + \frac{1}{z} & \frac{1}{xyz} + \frac{1}{z} \\
1 & 0 & 0 \\
0 & 1 & 0 \\
0 & 0 & 1 \\
0 & \frac{1}{xz} + \frac{1}{x} & \frac{1}{xy} + \frac{1}{x} \\
\frac{1}{yz} + \frac{1}{y} & 0 & \frac{1}{xy} + \frac{1}{y} \\
\frac{1}{yz} + \frac{1}{z} & \frac{1}{xz} + \frac{1}{z} & 0 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
0 & 0 & 0
\end{pmatrix},$$

$$F_1 = \begin{pmatrix}
0 & 0 & 0 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
xyz + x + yz + 1 & xy^2 z + y^2 z + yz + 1 & xyz + yz^2 + yz + z \\
xyz + \frac{x}{y} + x + \frac{1}{y} & xy^2 z + xyz + \frac{1}{y} + 1 & xyz^2 + xyz + xz + \frac{z}{y} \\
xy + \frac{x}{z} + x + 1 & xy^2 + y + \frac{1}{z} + 1 & xyz + xy + z + 1 \\
1 & 0 & 0 \\
0 & 1 & 0 \\
0 & 0 & 1 \\
yz + 1 & y^2 z + yz & yz^2 + yz \\
xz + z & xyz + yz + z + 1 & z^2 + z \\
x + 1 & y + 1 & xyz + z
\end{pmatrix}, \qquad
F_2 = \begin{pmatrix}
\frac{1}{xyz} + \frac{1}{x} + \frac{1}{yz} + 1 & \frac{1}{xyz} + \frac{y}{x} + \frac{1}{x} + y & \frac{1}{xy} + \frac{z}{x} + \frac{1}{x} + 1 \\
\frac{1}{xy^2 z} + \frac{1}{y^2 z} + \frac{1}{yz} + 1 & \frac{1}{xy^2 z} + \frac{1}{xyz} + y + 1 & \frac{1}{xy^2} + \frac{1}{y} + z + 1 \\
\frac{1}{xyz} + \frac{1}{yz^2} + \frac{1}{yz} + \frac{1}{z} & \frac{1}{xyz^2} + \frac{1}{xyz} + \frac{1}{xz} + \frac{y}{z} & \frac{1}{xyz} + \frac{1}{xy} + \frac{1}{z} + 1 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
0 & 0 & 0 \\
\frac{1}{xyz} + \frac{1}{x} & \frac{y}{x} + \frac{1}{x} & \frac{z}{x} + \frac{1}{x} \\
\frac{1}{xy} + \frac{1}{y} & \frac{1}{xyz} + \frac{1}{xy} + \frac{1}{x} + 1 & \frac{z}{xy} + \frac{1}{xy} \\
\frac{1}{xyz} + \frac{1}{yz} & \frac{1}{xyz} + \frac{1}{xz} & \frac{1}{xy} + 1 \\
1 & 0 & 0 \\
0 & 1 & 0 \\
0 & 0 & 1
\end{pmatrix}.$$

Direct symbolic multiplication in [pauli_qca.py](../code/qca3d/pauli_qca.py) confirms both the symplectic preservation $\tilde{\alpha}_{3F}^\dagger \Omega_{12} \tilde{\alpha}_{3F} = \Omega_{12}$ and the matrix involution $\tilde{\alpha}_{3F}^2 = I_{12}$ over $\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]$.

### 2.3 Operator-Level Phase Convention ($\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$)

A symplectic matrix fixes a Clifford automorphism only up to $\pm 1$ signs on the generators. Because Hamiltonian signs govern stoquasticity and closed-walk phases in SSE, we fix the exact $\pm 1$ operator rule following Shirley et al. [12, Appendix E], where $Z$ operators are applied first. Map any binary column $(v_Z, v_X)$ to the Pauli word
$$\mathcal{P}(v_Z, v_X) \equiv \prod_j X_j^{(v_X)_j} Z_j^{(v_Z)_j},$$
with overall coefficient $+1$. On every qubit $j$ where both $(v_X)_j = 1$ and $(v_Z)_j = 1$, the single-qubit identity $X_j Z_j = -i Y_j$ holds. Letting $n_Y(v) = \sum_j (v_X)_j (v_Z)_j$ count these overlapped qubits, the Hermitian $\{I, X, Y, Z\}$ expansion reads
$$\mathcal{P}(v_Z, v_X) = (-i)^{n_Y(v)} \prod_{\substack{j:\, v_X=1,\, v_Z=0}} X_j \prod_{\substack{j:\, v_X=0,\, v_Z=1}} Z_j \prod_{\substack{j:\, v_X=1,\, v_Z=1}} Y_j.$$
Since $(X_j Z_j)^\dagger = Z_j X_j = -X_j Z_j$ and $(X_j Z_j)^2 = (-i Y_j)^2 = -I$, we have
$$\mathcal{P}(v_Z, v_X)^\dagger = (-1)^{n_Y(v)} \mathcal{P}(v_Z, v_X), \qquad \mathcal{P}(v_Z, v_X)^2 = (-1)^{n_Y(v)} I.$$
Whenever $n_Y(v)$ is even, $\mathcal{P}(v_Z, v_X)$ is Hermitian, squares to $+I$, and carries the real overall sign $(-i)^{n_Y(v)} = (-1)^{n_Y(v)/2}$ in the $\{I, X, Y, Z\}$ basis.

Counting $Y$ overlaps across all twelve columns of $\tilde{\alpha}_{3F}$ yields exclusively even integers:
$$n_Y(B_{1,x}, B_{1,y}, B_{1,z}) = (2, 2, 2), \qquad n_Y(B_{2,x}, B_{2,y}, B_{2,z}) = (2, 2, 2),$$
$$n_Y(F_{1,x}, F_{1,y}, F_{1,z}) = (4, 6, 4), \qquad n_Y(F_{2,x}, F_{2,y}, F_{2,z}) = (4, 6, 4).$$
Defining $\tilde{\alpha}_{3F}(Z_{a,\mu}(\mathbf{r})) = +\mathcal{P}(\mathrm{col}(B_{a,\mu}))(\mathbf{r})$ and $\tilde{\alpha}_{3F}(X_{a,\mu}(\mathbf{r})) = +\mathcal{P}(\mathrm{col}(F_{a,\mu}))(\mathbf{r})$ and extending multiplicatively ($\tilde{\alpha}_{3F}(X_j Z_j) = \tilde{\alpha}_{3F}(X_j) \tilde{\alpha}_{3F}(Z_j)$) yields the full $\pm 1$ operator relations verified on periodic cubic lattices $L = 2, 3, 4$ ($48$, $162$, and $384$ qubits) in [test_qca3d.py](../code/tests/test_qca3d.py):
1. $\tilde{\alpha}_{3F}^2(P) = +P$ for every single-qubit Pauli generator $P \in \{Z_{a,\mu}(\mathbf{r}), X_{a,\mu}(\mathbf{r})\}$, with zero minus-sign flips anywhere.
2. $[B_{a,\mu}(\mathbf{r}), B_{b,\nu}(\mathbf{r}')] = 0$, $[F_{a,\mu}(\mathbf{r}), F_{b,\nu}(\mathbf{r}')] = 0$, and $B_{a,\mu}(\mathbf{r}) F_{b,\nu}(\mathbf{r}') = (-1)^{\delta_{ab}\delta_{\mu\nu}\delta_{\mathbf{r}\mathbf{r}'}} F_{b,\nu}(\mathbf{r}') B_{a,\mu}(\mathbf{r})$.

### 2.4 Real-Space Pauli Expansion of $(B_{a,\mu}, F_{a,\mu})$

Evaluating $(-1)^{n_Y/2}$ gives Hermitian sign $-1$ for all six $B_{a,\mu}$ ($n_Y = 2$), $+1$ for $F_{a,x}$ and $F_{a,z}$ ($n_Y = 4$), and $-1$ for $F_{a,y}$ ($n_Y = 6$). Centered at unit cell $(0,0,0)$, the twelve operators in the Hermitian $\{I, X, Y, Z\}$ basis are:

- **Plaquette separators $B_1$** (weights $9, 11, 9$):
  $$\begin{aligned}
  B_{1,x}(0) &= -\, Z_{1x}(0,0,0)\, Z_{2y}(1,-1,0)\, Z_{2z}(1,0,-1)\, Z_{2x}(1,0,0)\, Y_{2y}(1,0,0)\, Y_{2z}(1,0,0)\, X_{2y}(1,0,1)\, X_{2z}(1,1,0)\, Z_{2x}(1,1,1), \\
  B_{1,y}(0) &= -\, Z_{1y}(0,0,0)\, Z_{2y}(0,0,0)\, Y_{2x}(0,1,0)\, X_{2z}(0,1,0)\, X_{2x}(0,1,1)\, Z_{2y}(1,0,0)\, Z_{2z}(1,1,-1)\, Z_{2x}(1,1,0)\, Z_{2y}(1,1,0)\, Y_{2z}(1,1,0)\, Z_{2y}(1,1,1), \\
  B_{1,z}(0) &= -\, Z_{1z}(0,0,0)\, Z_{2z}(0,0,0)\, X_{2x}(0,0,1)\, X_{2y}(0,0,1)\, Y_{2x}(0,1,1)\, Y_{2y}(1,0,1)\, Z_{2z}(1,1,0)\, Z_{2x}(1,1,1)\, Z_{2y}(1,1,1).
  \end{aligned}$$

- **Plaquette separators $B_2$** (weights $9, 11, 9$):
  $$\begin{aligned}
  B_{2,x}(0) &= -\, Z_{1y}(0,-2,-1)\, Z_{1z}(0,-1,-2)\, Z_{1x}(0,-1,-1)\, Y_{1y}(0,-1,-1)\, Y_{1z}(0,-1,-1)\, X_{1y}(0,-1,0)\, X_{1z}(0,0,-1)\, Z_{1x}(0,0,0)\, Z_{2x}(0,0,0), \\
  B_{2,y}(0) &= -\, Z_{1y}(-1,-1,-1)\, Y_{1x}(-1,0,-1)\, X_{1z}(-1,0,-1)\, X_{1x}(-1,0,0)\, Z_{1y}(0,-1,-1)\, Z_{1z}(0,0,-2)\, Z_{1x}(0,0,-1)\, Z_{1y}(0,0,-1)\, Y_{1z}(0,0,-1)\, Z_{1y}(0,0,0)\, Z_{2y}(0,0,0), \\
  B_{2,z}(0) &= -\, Z_{1z}(-1,-1,-1)\, X_{1x}(-1,-1,0)\, X_{1y}(-1,-1,0)\, Y_{1x}(-1,0,0)\, Y_{1y}(0,-1,0)\, Z_{1z}(0,0,-1)\, Z_{1x}(0,0,0)\, Z_{1y}(0,0,0)\, Z_{2z}(0,0,0).
  \end{aligned}$$

- **Commuting flippers $F_1$** (weights $15, 15, 15$):
  $$\begin{aligned}
  F_{1,x}(0) &= +\, Z_{2y}(0,-1,0)\, X_{1x}(0,0,0)\, Y_{2x}(0,0,0)\, Y_{2z}(0,0,0)\, X_{2y}(0,0,1)\, Y_{2x}(0,1,1)\, Z_{2y}(1,-1,0)\, Z_{2z}(1,0,-1)\, Z_{2x}(1,0,0)\, Z_{2y}(1,0,0)\, Y_{2z}(1,0,0)\, X_{2y}(1,0,1)\, Z_{2z}(1,1,0)\, Z_{2x}(1,1,1)\, Z_{2y}(1,1,1), \\
  F_{1,y}(0) &= -\, Z_{2y}(0,-1,0)\, Z_{2z}(0,0,-1)\, X_{1y}(0,0,0)\, Z_{2x}(0,0,0)\, Y_{2y}(0,0,0)\, Y_{2z}(0,0,0)\, X_{2y}(0,0,1)\, Y_{2z}(0,1,0)\, Y_{2x}(0,1,1)\, X_{2y}(0,1,1)\, Y_{2x}(0,2,1)\, Y_{2y}(1,1,1)\, Z_{2z}(1,2,0)\, Z_{2x}(1,2,1)\, Z_{2y}(1,2,1), \\
  F_{1,z}(0) &= +\, Z_{2y}(0,-1,1)\, X_{1z}(0,0,0)\, Z_{2z}(0,0,0)\, Z_{2x}(0,0,1)\, X_{2y}(0,0,1)\, Y_{2z}(0,0,1)\, X_{2y}(0,0,2)\, Y_{2x}(0,1,1)\, Y_{2x}(0,1,2)\, Z_{2y}(1,0,1)\, Z_{2z}(1,1,0)\, Z_{2x}(1,1,1)\, Z_{2y}(1,1,1)\, Y_{2z}(1,1,1)\, Z_{2y}(1,1,2).
  \end{aligned}$$

- **Commuting flippers $F_2$** (weights $15, 15, 15$):
  $$\begin{aligned}
  F_{2,x}(0) &= +\, Z_{1y}(-1,-2,-1)\, Y_{1x}(-1,-1,-1)\, Y_{1z}(-1,-1,-1)\, X_{1y}(-1,-1,0)\, Y_{1x}(-1,0,0)\, Z_{1y}(0,-2,-1)\, Z_{1z}(0,-1,-2)\, Z_{1x}(0,-1,-1)\, Z_{1y}(0,-1,-1)\, Y_{1z}(0,-1,-1)\, X_{1y}(0,-1,0)\, Z_{1z}(0,0,-1)\, Z_{1x}(0,0,0)\, Z_{1y}(0,0,0)\, X_{2x}(0,0,0), \\
  F_{2,y}(0) &= -\, Z_{1y}(-1,-2,-1)\, Z_{1z}(-1,-1,-2)\, Z_{1x}(-1,-1,-1)\, Y_{1y}(-1,-1,-1)\, Y_{1z}(-1,-1,-1)\, X_{1y}(-1,-1,0)\, Y_{1z}(-1,0,-1)\, Y_{1x}(-1,0,0)\, X_{1y}(-1,0,0)\, Y_{1x}(-1,1,0)\, Y_{1y}(0,0,0)\, X_{2y}(0,0,0)\, Z_{1z}(0,1,-1)\, Z_{1x}(0,1,0)\, Z_{1y}(0,1,0), \\
  F_{2,z}(0) &= +\, Z_{1y}(-1,-2,0)\, Z_{1z}(-1,-1,-1)\, Z_{1x}(-1,-1,0)\, X_{1y}(-1,-1,0)\, Y_{1z}(-1,-1,0)\, X_{1y}(-1,-1,1)\, Y_{1x}(-1,0,0)\, Y_{1x}(-1,0,1)\, Z_{1y}(0,-1,0)\, Z_{1z}(0,0,-1)\, Z_{1x}(0,0,0)\, Z_{1y}(0,0,0)\, Y_{1z}(0,0,0)\, X_{2z}(0,0,0)\, Z_{1y}(0,0,1).
  \end{aligned}$$

Shifting any operator to cell $\mathbf{r} = (x, y, z)$ replaces each offset $(\Delta x, \Delta y, \Delta z)$ with $(x + \Delta x, y + \Delta y, z + \Delta z)$ modulo $(L_x, L_y, L_z)$.

### 2.5 Exact Vertex Fixed-Point Identity

Around vertex $v = (0,0,0)$, the six incident edges are $(0,0,0)_\mu$ and $(-\hat{\mu})_\mu$ for $\mu \in \{x, y, z\}$. In the Laurent representation, the 6-body star operator $A_v^{(Z,a)} = \prod_{e \ni v} Z_{a,e}$ carries vector $(1+x^{-1},\; 1+y^{-1},\; 1+z^{-1})^T$ in block $Z_a$ and zero elsewhere. Multiplying this column vector by $B_1$ over $\mathbb{F}_2[x^{\pm 1}, y^{\pm 1}, z^{\pm 1}]$ preserves the $Z_1$ block and cancels every polynomial in the $Z_2$ and $X_2$ blocks identically:
- Row $Z_{2,x}$: $(xyz + x)(1 + x^{-1}) + (xy + y)(1 + y^{-1}) + (xyz + yz)(1 + z^{-1}) = (xyz + yz + x + 1) + (xy + x + y + 1) + (xyz + xy + yz + y) = 0 \pmod 2$.
- Row $Z_{2,y}$: $(x y^{-1} + x)(1 + x^{-1}) + (xyz + xy + x + 1)(1 + y^{-1}) + (xyz + xz)(1 + z^{-1}) = (x y^{-1} + y^{-1} + x + 1) + (xyz + xz + xy + x y^{-1} + 1 + y^{-1}) + (xyz + xy + xz + x) = 0 \pmod 2$.
- Row $Z_{2,z}$: $(x z^{-1} + x)(1 + x^{-1}) + (xy z^{-1} + xy)(1 + y^{-1}) + (xy + 1)(1 + z^{-1}) = (x z^{-1} + z^{-1} + x + 1) + (xy z^{-1} + x z^{-1} + xy + x) + (xy + xy z^{-1} + 1 + z^{-1}) = 0 \pmod 2$.
- Row $X_{2,x}$: $(yz + y)(1 + y^{-1}) + (yz + z)(1 + z^{-1}) = (yz + z + y + 1) + (yz + y + z + 1) = 0 \pmod 2$, and symmetrically for $X_{2,y}$ and $X_{2,z}$.

By spatial inversion symmetry, multiplying $(1+x^{-1}, 1+y^{-1}, 1+z^{-1})^T$ by $B_2$ cancels all off-flavor $Z_1$ and $X_1$ rows similarly. Explicit multiplication of the six Hermitian operators in Section 2.4 fixes the overall operator sign to $+1$ (verified on $L = 2, 3$ in [test_qca3d.py](../code/tests/test_qca3d.py)):
$$\prod_{e \ni v} B_{a,e} = \prod_{e \ni v} Z_{a,e} \equiv A_v^{(Z,a)} \qquad (a = 1, 2).$$
Since $\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$, every 6-body $Z$-star is an exact fixed point of the QCA,
$$\tilde{\alpha}_{3F}\!\left(A_v^{(Z,a)}\right) = A_v^{(Z,a)}.$$
This explains footnote 13 of Shirley et al. [12]: the vertex checks of the three-fermion Walker–Wang model are redundant products of the six separators $B_{a,e}$ meeting at $v$, and their invariance under $\tilde{\alpha}_{3F}$ keeps vertex terms compact when coupling to three-dimensional topological order.

---

## 3. Perturbed 3D Models, Observable Map, and Unbiased SSE Benchmarks

### 3.1 Model 1: Perturbed Three-Fermion Walker–Wang ($\mathrm{GSD} = 1$)

Define the strictly locally stoquastic dual Hamiltonian on the 6-qubit-per-cell periodic cubic lattice,
$$H_0^{(1)}(J, J', g) = -\sum_{a=1}^2 \sum_{e} Z_{a,e} - J' \sum_{e} Z_{1,e} Z_{2,e} - J \sum_{a=1}^2 \sum_{\langle e, e' \rangle} X_{a,e} X_{a,e'} - g \sum_{e} X_{1,e} X_{2,e},$$
with couplings $J, J', g \ge 0$, where $\langle e, e' \rangle$ sums over nearest-neighbor parallel edge pairs sharing a plaquette (or any bounded-range three-dimensional interaction graph). Every term is either diagonal in the computational $Z$-basis or strictly non-positive off-diagonally. The model is non-integrable for $J, J', g > 0$ and preserves the global diagonal $\mathbb{Z}_2$ symmetry $S_{\mathrm{diag}} = \prod_e Z_{1,e} Z_{2,e}$.

Conjugating by $\tilde{\alpha}_{3F}$ gives the physical Hamiltonian $H_{\mathrm{phys}}^{(1)} = \tilde{\alpha}_{3F}(H_0^{(1)})$:
$$H_{\mathrm{phys}}^{(1)}(J, J', g) = -\sum_{a=1}^2 \sum_{e} B_{a,e} - J' \sum_{e} B_{1,e} B_{2,e} - J \sum_{a=1}^2 \sum_{\langle e, e' \rangle} F_{a,e} F_{a,e'} - g \sum_{e} F_{1,e} F_{2,e}.$$
At $J = J' = g = 0$, $H_{\mathrm{phys}}^{(1)}(0,0,0) = -\sum_{a,e} B_{a,e}$ is the three-fermion Walker–Wang separator Hamiltonian [22], confirmed on $L = 3$ ($162$ qubits) to have full $\mathbb{F}_2$-rank $162/162$ and $\mathrm{GSD} = 1$ in [test_qca3d.py](../code/tests/test_qca3d.py). Increasing $J$ at fixed $J', g \ge 0$ drives a three-dimensional $\mathbb{Z}_2$ symmetry-breaking transition from the three-fermion Walker–Wang phase ($J < J_c$, supporting the anomalous three-fermion surface topological order on open boundaries) into a phase condensing pairs of $F_{a,e}$ flippers ($J > J_c$). Restricting the $X$-pair couplings to a single edge species such as $(1, x)$ while holding the remaining separators gapped realizes an isotropic three-dimensional transverse-field Ising transition inside the coupled sublattice.

In the physical computational $Z$-basis, $H_{\mathrm{phys}}^{(1)}$ suffers an unconditional sign problem that no diagonal phase unitary can cure:
- Every local operator $B_{a,e}$ and $F_{a,e}$ contains at least one $X$ or $Y$ factor, so every term in $H_{\mathrm{phys}}^{(1)}$ is purely off-diagonal in the $Z$-basis (constant shifts add zero diagonal weight). Moreover, $n_Y(B_{a,e}) = 2$ gives Hermitian sign $-1$, so $-B_{a,e}$ carries $+1$ off-diagonal elements on half of the basis states.
- Because $B_{1,e}$ anticommutes with both $F_{1,e} F_{1,e'}$ and $F_{1,e} F_{2,e}$ while all factors are Hermitian involutions, every computational basis state $|z\rangle$ admits explicit four-step negative closed SSE walks:
  $$\langle z | (-B_{1,e})(-F_{1,e} F_{1,e'})(-B_{1,e})(-F_{1,e} F_{1,e'}) | z \rangle = -1 < 0,$$
  $$\langle z | (-B_{1,e})(-F_{1,e} F_{2,e})(-B_{1,e})(-F_{1,e} F_{2,e}) | z \rangle = -1 < 0.$$

By Hen's geometric-phase theorem [6], no diagonal phase unitary $U_{\mathrm{diag}} = \sum_z e^{i\theta_z} |z\rangle\langle z|$ (local or non-local) can render $H_{\mathrm{phys}}^{(1)}$ sign-problem-free in the physical computational basis. Under $\tilde{\alpha}_{3F}^{-1} = \tilde{\alpha}_{3F}$, simulating $H_0^{(1)}$ in SSE reconstructs every physical observable in $O(1)$ operations per site:
$$\langle B_{a,e}(\mathbf{r}) \rangle_{\mathrm{phys}} = \langle Z_{a,e}(\mathbf{r}) \rangle_{H_0}, \qquad \langle F_{a,e}(\mathbf{r}) F_{a,e'}(\mathbf{r}') \rangle_{\mathrm{phys}} = \langle X_{a,e}(\mathbf{r}) X_{a,e'}(\mathbf{r}') \rangle_{H_0},$$
$$\left\langle \prod_{e \in \Sigma} B_{a,e} \right\rangle_{\mathrm{phys}} = \left\langle \prod_{e \in \Sigma} Z_{a,e} \right\rangle_{H_0}, \qquad \left\langle \prod_{e \ni v} Z_{a,e} \right\rangle_{\mathrm{phys}} = \left\langle \prod_{e \ni v} Z_{a,e} \right\rangle_{H_0}.$$

### 3.2 Model 2: Coupled 3D $\mathbb{Z}_2$ Gauge–Higgs $\otimes$ Three-Fermion Walker–Wang ($\mathrm{GSD} = 8 \to 1$)

To realize a genuine three-dimensional topological degeneracy ($\mathrm{GSD} = 8$ on $T^3$) and a confinement transition directly into the three-fermion Walker–Wang phase, place the standard three-dimensional $\mathbb{Z}_2$ gauge–Higgs model on flavor $1$ and couple it to flavor $2$ in the dual Hamiltonian
$$H_0^{(2)}(\lambda_1, \lambda_2, J, g) = -\sum_v A_v^{(Z,1)} - \sum_p B_p^{(X,1)} - h_2 \sum_e Z_{2,e} - \lambda_1 \sum_e Z_{1,e} - \lambda_2 \sum_e X_{1,e} - J \sum_e X_{1,e} X_{2,e} - g \sum_e Z_{1,e} Z_{2,e},$$
with $h_2 > 0$ and $\lambda_1, \lambda_2, J, g \ge 0$, where $A_v^{(Z,1)} = \prod_{e \ni v} Z_{1,e}$ and $B_p^{(X,1)} = \prod_{e \in \partial p} X_{1,e}$. Every term in $H_0^{(2)}$ has non-positive off-diagonal elements in the computational $Z$-basis.

Conjugating by $\tilde{\alpha}_{3F}$ and applying the vertex fixed-point identity $\tilde{\alpha}_{3F}(A_v^{(Z,1)}) = A_v^{(Z,1)}$ yields the physical Hamiltonian $H_{\mathrm{phys}}^{(2)} = \tilde{\alpha}_{3F}(H_0^{(2)})$:
$$H_{\mathrm{phys}}^{(2)}(\lambda_1, \lambda_2, J, g) = -\sum_v \prod_{e \ni v} Z_{1,e} - \sum_p \tilde{B}_p^{(1)} - h_2 \sum_e B_{2,e} - \lambda_1 \sum_e B_{1,e} - \lambda_2 \sum_e F_{1,e} - J \sum_e F_{1,e} F_{2,e} - g \sum_e B_{1,e} B_{2,e},$$
where $\tilde{B}_p^{(1)} \equiv \tilde{\alpha}_{3F}(B_p^{(X,1)}) = \prod_{e \in \partial p} F_{1,e}$. On the infinite cubic lattice $\mathbb{Z}^3$ and on all periodic tori with $L \ge 3$, the three plaquette orientations $(p_{xy}, p_{xz}, p_{yz})$ carry Pauli weights $(20, 22, 20)$, each with $n_Y = 4$ and Hermitian sign $+1$ (on $L = 2$, $\tilde{B}_{p_{xz}}^{(1)}$ has $z$-span $4$ across $z \in [-1, 2]$ and wraps modulo $2$ to weight $20$). For the $xy$-plaquette at $(0,0,0)$ bounded by edges $(0,0,0)_x$, $(1,0,0)_y$, $(0,1,0)_x$, and $(0,0,0)_y$, multiplying the four $F_1$ factors in un-wrapped $\mathbb{Z}^3$ coordinates gives
$$\begin{aligned}
\tilde{B}_{p_{xy}}^{(1)}(0) = +\, & X_{1x}(0,0,0)\, X_{1y}(0,0,0)\, X_{2x}(0,0,0)\, X_{2y}(0,0,0)\, Z_{2z}(0,0,-1)\, X_{1x}(0,1,0)\, Y_{2x}(0,1,0)\, X_{1y}(1,0,0)\, Y_{2y}(1,0,0)\, Z_{2x}(1,1,0) \\
&\times Z_{2y}(1,1,0)\, Z_{2z}(1,1,0)\, X_{2x}(1,1,1)\, X_{2y}(1,1,1)\, Z_{2z}(1,1,-1)\, Y_{2x}(1,2,1)\, Y_{2y}(2,1,1)\, Z_{2z}(2,2,0)\, Z_{2x}(2,2,1)\, Z_{2y}(2,2,1).
\end{aligned}$$
Direct checks on $L = 4$ ($384$ qubits) confirm that these un-wrapped $\mathbb{Z}^3$ coordinates commute with all $192$ separators $B_{2,e}$ and all $64$ stars $A_v^{(Z,1)}$, whereas wrapping the last five positive offsets $(1,2,1)$, $(2,1,1)$, $(2,2,0)$, $(2,2,1)$, $(2,2,1)$ modulo $3$ into negative offsets breaks commutation with $B_{2,x}(1,2,1)$ and $B_{2,x}(1,3,1)$ on $L = 4$.

At $\lambda_1 = \lambda_2 = J = g = 0$, the commuting stabilizers $\{A_v^{(Z,1)}, \tilde{B}_p^{(1)}, B_{2,e}\}$ have $\mathbb{F}_2$-rank $45/48$ on $L = 2$ and $159/162$ on $L = 3$, giving $\mathrm{GSD}(T^3) = 8$. In $H_0^{(2)}$, a closed non-contractible loop $\gamma_k$ ($k \in \{x,y,z\}$) of $X_{1,e}$ operators passes through every vertex an even number of times and commutes with $B_p^{(X,1)}$, while a closed dual sheet $\Sigma_k^*$ of $Z_{1,e}$ operators meets every plaquette boundary an even number of times and commutes with $A_v^{(Z,1)}$. Conjugating by $\tilde{\alpha}_{3F}$ yields the three pairs of logical operators of $H_{\mathrm{phys}}^{(2)}(0)$:
$$\bar{Z}_k = \tilde{\alpha}_{3F}\!\left(\prod_{e \in \gamma_k} X_{1,e}\right) = \prod_{e \in \gamma_k} F_{1,e}, \qquad \bar{X}_k = \tilde{\alpha}_{3F}\!\left(\prod_{e \in \Sigma_k^*} Z_{1,e}\right) = \prod_{e \in \Sigma_k^*} B_{1,e},$$
which transport $A_v^{(Z,1)}$ point charges and $\tilde{B}_p^{(1)}$ flux loops, commute with all stabilizers, and obey $\bar{Z}_k \bar{X}_l = (-1)^{\delta_{kl}} \bar{X}_l \bar{Z}_k$.

Varying $\lambda_1 \ge 0$ at fixed $h_2 > 0$ drives a three-dimensional confinement transition [21] from the twisted non-CSS $\mathbb{Z}_2$ topological phase ($\mathrm{GSD} = 8$ for $\lambda_1 < \lambda_{1,c}$) into the three-fermion Walker–Wang phase ($\mathrm{GSD} = 1$, where $Z_{1,e}, Z_{2,e} \to +1$ maps to $B_{1,e}, B_{2,e} \to +1$). For any $\lambda_1 > 0$, choosing an edge $e_0 \in \partial p$ gives $\{B_{1,e_0}, \tilde{B}_p^{(1)}\} = 0$, generating the four-step negative closed walk
$$\langle z | (-B_{1,e_0}) \left(-\tilde{B}_p^{(1)}\right) (-B_{1,e_0}) \left(-\tilde{B}_p^{(1)}\right) | z \rangle = -1 < 0 \qquad \forall\, |z\rangle.$$
Evaluating the explicit step trajectory from $|z = \mathbf{0}\rangle$ with $e_0 = (0,0,0)_x$ and $p = p_{xy}(0,0,0)$ yields the factor product $(-1)(-1)(+1)(-1) = -1$ ([test_qca3d.py](../code/tests/test_qca3d.py)), ruling out every diagonal phase unitary in the physical computational basis by Hen's theorem [6].

In SSE simulations of $H_0^{(2)}$, every physical observable is evaluated in $O(1)$ per measurement:
$$\langle B_{1,e} \rangle_{\mathrm{phys}} = \langle Z_{1,e} \rangle_{H_0}, \qquad \langle B_{2,e} \rangle_{\mathrm{phys}} = \langle Z_{2,e} \rangle_{H_0}, \qquad \langle \tilde{B}_p^{(1)} \rangle_{\mathrm{phys}} = \langle B_p^{(X,1)} \rangle_{H_0}, \qquad \langle A_v^{(Z,1)} \rangle_{\mathrm{phys}} = \langle A_v^{(Z,1)} \rangle_{H_0},$$
$$\langle W_\gamma^{(e)} \rangle_{\mathrm{phys}} \equiv \left\langle \prod_{e \in \gamma} F_{1,e} \right\rangle_{\mathrm{phys}} = \left\langle \prod_{e \in \gamma} X_{1,e} \right\rangle_{H_0}, \qquad \langle M_{\Sigma^*}^{(m)} \rangle_{\mathrm{phys}} \equiv \left\langle \prod_{e \in \Sigma^*} B_{1,e} \right\rangle_{\mathrm{phys}} = \left\langle \prod_{e \in \Sigma^*} Z_{1,e} \right\rangle_{H_0},$$
including $2 \times 1$ closed Wilson loops $\langle W_{2\times 1}^{(e)} \rangle_{\mathrm{phys}} = \langle B_{p_1}^{(X,1)} B_{p_2}^{(X,1)} \rangle_{H_0}$, open $R_1 \times R_2$ rectangular 't Hooft membranes $M_{R_1 \times R_2}$, and the Creutz ratio $\chi_{\mathrm{Creutz}}(2) = -\ln\!\left(\frac{M_{2\times 2} M_{1\times 1}}{M_{2\times 1} M_{1\times 2}}\right)$.

### 3.3 Exact Isospectrality and Unbiased SSE Benchmarks up to $6{,}000$ Qubits

The full duality and SSE implementation in [ed_verify.py](../code/qca3d/ed_verify.py), [sse3d.cpp](../code/qca3d/sse3d.cpp), and [test_qca3d.py](../code/tests/test_qca3d.py) have been cross-checked against exact diagonalization (ED) and analytical partition functions before production runs (benchmarks archived in [summary.json](../code/qca3d/results/summary.json)):

1. **Full-space $(2,1,1)$ $12$-qubit torus isospectrality.** At $h_2=1.0, \lambda_1=0.6, \lambda_2=0.15, J=0.25, g=0.2$, exact diagonalization across all $4{,}096$ states confirms $\max_i |E_{\mathrm{phys}, i} - E_{0, i}| = 2.70 \times 10^{-13}$.
2. **$L=3$ ($162$-qubit) invariant $12$-qubit commuting subalgebra block.** Pinning $150$ external separators $B_j = +1 \leftrightarrow Z_j = +1$ while retaining two perpendicular plaquettes $p_{xy}, p_{xz}$ sharing $(1, x)(0,0,0)$ and five flavor-2 partner edges reproduces $H_0^{(2)}|_{\mathcal{A}}$ entrywise from the $162$-qubit physical operators. Thermal SSE at $\beta=1.5$ ($20{,}000$ thermalization sweeps, $400{,}000$ measurement sweeps) matches ED across all six observables $(E, C_V, \langle Z_{1,e}\rangle, \langle Z_{2,e}\rangle, \langle B_p^{(X,1)}\rangle, \langle A_v^{(Z,1)}\rangle)$ within $\le 0.72\sigma$ with $\langle \mathrm{sign} \rangle \equiv 1$.
3. **$2 \times 2 \times 1$ $16$-qubit periodic gauge–Higgs check.** At $\beta=1.2, h_2=1.0, \lambda_1=0.6, g=0.2$, SSE matches ED across all six observables within $\le 0.77\sigma$.
4. **Analytical $48$-qubit $L=2$ check.** At $\lambda_1=\lambda_2=J=g=0, h_2=1.0$, exact sector enumeration matches the three-dimensional lattice SSE solver at $\beta = 1.0, 2.0, 4.0$ (within $\le 1.85\sigma$ at $120{,}000$ sweeps, and $z \in \{-1.79, +1.76, +0.20\}$ on $10^6$-sweep multi-seed checks of $\langle A_v^{(Z,1)} \rangle$ at $\beta = 1.0$).

For large-scale simulation, [sse3d.cpp](../code/qca3d/sse3d.cpp) implements SSE in the $Z$-basis with strictly non-negative operator weights (shifted stars $1 + A_v^{(Z,1)} \in \{0, 2\}$, shifted combined edge diagonal weights, and symmetric pairs $I + B_p^{(X,1)}$, $\lambda_2(I + X_{1,e})$, and $J(I + X_{1,e} X_{2,e})$). Each sweep combines $O(M)$ diagonal updates, rejection-free plaquette segment heat-bath updates, compact-window $6$-face elementary cube parity updates, $X_{1,e}$ and $X_{1,e} X_{2,e}$ segment updates (plus $5$-operator $B_p^{(X,1)} + 4 X_{1,e}$ loops when $\lambda_2 > 0$), global and winding-line flips mixing all $8$ topological flux sectors, and $O(1)$-cost parallel tempering across $\lambda_1$. Every run has $\langle \mathrm{sign} \rangle \equiv 1$ identically.

At $\beta = 2.0$ ($T = 0.5$, well below the three-dimensional $\mathbb{Z}_2$ thermal flux-loop transition near $T_c \approx 1.31$ and star gap $\Delta = 2$, keeping $\langle A_v^{(Z,1)} \rangle \ge 0.964$ in the pure-gauge limit), simulations across $L = 4, 6, 8, 10$ (up to $6{,}000$ qubits, $h_2 = 1.0$) map out the $\mathrm{GSD} = 8 \to 1$ confinement transition:

- **Pure-gauge limit ($J = g = \lambda_2 = 0$, $\beta = 2.0$)**: Exact Kramers–Wannier self-duality ($B_p^{(X,1)} \leftrightarrow Z_{1,e^*}$) fixes the zero-temperature transition at $\lambda_{1,c} = 1.000$. The SSE data exhibit a sharp first-order jump pinned at $\lambda_{1,c} = 1.000$ across $L = 4, 6, 8, 10$. On $L = 10$ ($6{,}000$ qubits) across $[0.995, 1.000]$, $\langle B_{1,e} \rangle_{\mathrm{phys}}$ jumps from $0.3085$ to $0.8229$, $\langle \tilde{B}_p^{(1)} \rangle_{\mathrm{phys}}$ jumps from $0.8269$ to $0.3125$, the torus 't Hooft membrane $\langle M_{\Sigma^*}^{(m)} \rangle_{\mathrm{phys}}$ jumps from $0.011$ to $0.985$, and the $2\times 1$ Wilson loop $\langle W_{2\times 1}^{(e)} \rangle_{\mathrm{phys}}$ drops from $0.744$ to $0.124$. Simultaneously, on $L = 8$ and $L = 10$, open 't Hooft membranes $(M_{2\times 2}, M_{3\times 3}, M_{4\times 4})$ cross over discontinuously from area-law decay ($0.018, 0.004, 0.009$, with $\chi_{\mathrm{Creutz}}(2) \approx 0.7$–$1.5$ on $L = 10$) in the $\mathrm{GSD} = 8$ phase to perimeter-law survival ($0.658, 0.539, 0.430$, with $\chi_{\mathrm{Creutz}}(2) = 0.004$ on $L = 10$) in the $\mathrm{GSD} = 1$ three-fermion Walker–Wang phase.
- **Non-integrable coupled regimes ($J = 0.2, g = 0.2, h_2 = 1.0$)**: Turning on couplings across both qubit flavors shifts the transition down to $\lambda_{1,c} \approx 0.80$ while preserving the sharp first-order jump across all tested sizes, both at $\lambda_2 = 0.0$ ($L = 4, 6, 8$, preserving the dressed $\mathbb{Z}_2$ 1-form symmetry $\prod_{e \ni v} Z_{1,e} Z_{2,e}$) and at $\lambda_2 = 0.1$ ($L = 4, 6, 8, 10$, explicitly breaking all exact 1-form symmetries and dressing stars $\langle A_v^{(Z,1)} \rangle_{\mathrm{phys}} \approx 0.935 \to 0.986$). At $\lambda_2 = 0.1, \beta = 3.0$ on $L = 4$, the jump tightens to $[0.770, 0.785]$, converging toward the $T \to 0$ boundary $\lambda_{1,c} \approx 0.78$–$0.80$. At stronger 1-form breaking ($\lambda_2 = 0.5, J = 0.2, g = 0.2$), the transition shifts up to $\lambda_1 \approx 1.03$ ($L = 4$) and $[0.985, 1.005]$ ($L = 6$) while retaining a sharp jump in $\langle B_{1,e} \rangle_{\mathrm{phys}}$ ($0.308 \to 0.845$ on $L = 6$).

| Regime ($h_2=1.0, \beta=2.0$) | $L$ ($N=6L^3$) | Jump Bracket | $\langle B_{1,e} \rangle_{\mathrm{phys}}$ | $\langle \tilde{B}_p^{(1)} \rangle_{\mathrm{phys}}$ | $\langle M_{\Sigma^*}^{(m)} \rangle_{\mathrm{phys}}$ | $M_{2\times 2} / M_{3\times 3} / M_{4\times 4}$ (Confined) | $\langle W_{2\times 1}^{(e)} \rangle_{\mathrm{phys}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Pure gauge ($J=g=\lambda_2=0$) | $4$ ($384$) | $[0.990, 1.010]$ | $0.3425 \to 0.7847$ | $0.7927 \to 0.3506$ | $0.071 \to 0.904$ | $0.621 / 0.511 / \text{closed}$ | $0.708 \to 0.172$ |
| | $6$ ($1{,}296$) | $[0.985, 0.992]$ | $0.3065 \to 0.8115$ | $0.8289 \to 0.3237$ | $0.016 \to 0.980$ | $0.645 / 0.515 / \text{—}$ | $0.752 \to 0.133$ |
| | $8$ ($3{,}072$) | $[0.992, 0.997]$ | $0.3062 \to 0.8200$ | $0.8289 \to 0.3153$ | $0.010 \to 0.980$ | $0.660 / 0.529 / \text{—}$ | $0.752 \to 0.131$ |
| | $10$ ($6{,}000$) | $[0.995, 1.000]$ | $0.3085 \to 0.8229$ | $0.8269 \to 0.3125$ | $0.011 \to 0.985$ | $0.658 / 0.539 / 0.430$ | $0.744 \to 0.124$ |
| Coupled ($J=g=0.2, \lambda_2=0.1$) | $4$ ($384$) | $[0.800, 0.830]$ | $0.3161 \to 0.8169$ | $0.8182 \to 0.3165$ | $0.017 \to 0.926$ | $0.658 / 0.546 / \text{closed}$ | $0.736 \to 0.133$ |
| | $6$ ($1{,}296$) | $[0.785, 0.795]$ | $0.2968 \to 0.8108$ | $0.8377 \to 0.3224$ | $-0.004 \to 0.898$ | $0.637 / 0.498 / 0.391$ | $0.765 \to 0.133$ |
| | $8$ ($3{,}072$) | $[0.800, 0.808]$ | $0.3044 \to 0.8216$ | $0.8302 \to 0.3121$ | $-0.007 \to 0.851$ | $0.660 / 0.520 / 0.418$ | $0.751 \to 0.121$ |
| | $10$ ($6{,}000$) | $[0.795, 0.805]$ | $0.3018 \to 0.8201$ | $0.8336 \to 0.3136$ | $0.006 \to 0.783$ | $0.668 / 0.522 / 0.419$ | $0.760 \to 0.125$ |

At $\beta = 2.0$, self-duality at $\lambda_{1,c} \approx 1.00$ ($\langle B_p^{(X,1)} \rangle + \langle Z_{1,e} \rangle \approx 1.135$ across both coexisting branches, and analogously $\lambda_{1,c} + g \approx 1.00$ in the coupled regime) causes the latent heat $\Delta E$ to nearly cancel. Raising the temperature into the quantum-critical crossover window ($\beta = 1.2$, $80{,}000$ sweeps on $L = 4$ and $30{,}000$ sweeps on $L = 6$) cleanly reveals the finite-size sharpening of the specific heat $C_V / L^3$ and the susceptibilities $(\chi_B, \chi_Z)$:
- In the pure-gauge limit ($\beta = 1.2$), the $C_V / L^3$ peak increases and shifts toward $\lambda_{1,c} = 1.00$ from $2.945 \pm 0.172$ at $\lambda_1 = 1.08$ ($L = 4$) to $3.295 \pm 0.205$ at $\lambda_1 = 1.04$ ($L = 6$), while $\chi_B$ reaches $11.09$ at $\lambda_1 = 1.02$ and $\chi_Z$ reaches $10.09$ at $\lambda_1 = 1.04$.
- In the coupled non-integrable regime ($\lambda_2 = 0.1, J = 0.2, g = 0.2$, $\beta = 1.2$), the $C_V / L^3$ peak sits near $3.923 \pm 0.115$ ($L = 4$, $\lambda_1 = 0.90$) and $3.936 \pm 0.255$ ($L = 6$, $\lambda_1 = 0.90$), while the susceptibility peaks sharpen strongly from $(\chi_B, \chi_Z) = (6.09, 6.29)$ on $L = 4$ ($\lambda_1 = 0.90$) to $(13.74, 11.31)$ on $L = 6$ ($\lambda_1 = 0.86$).

---

## 4. Three-Dimensional Fermionic Toric Code (`FcBl`) — Exact Contrast and Scope Boundaries

To establish the exact boundary of QCA-based sign cures in three dimensions, we analyze the three-dimensional $\mathbb{Z}_2$ toric code with fermionic point charges and bosonic flux loops (`FcBl`). Two dual cubic-lattice presentations are used in the literature, both supporting $3L^3$ qubits and $\mathrm{GSD}(T^3) = 8$.

### 4.1 Microscopic Construction and Fermionic Point Statistics

On an $L \times L \times L$ periodic cubic lattice ($L \ge 3$) with one qubit per unoriented edge, fix an orientation and an ordering $<_v$ of the six edges incident to each vertex $v$ [9, 18, 19]. Define the $X$-diagonal star operator and the edge representation of the Majorana hopping algebra
$$A_v = \prod_{e \ni v} X_e, \qquad t_e = Z_e \prod_{v \in \partial e} \prod_{\substack{f \ni v \\ f <_v e}} X_f.$$
Each $t_e$ is a Hermitian involution that anticommutes with the two endpoint stars $A_v$. Two distinct hopping operators $t_e, t_{e'}$ anticommute whenever $e$ and $e'$ share a vertex (exactly one of the two factors traverses the $Z$ of the other) and commute otherwise. Associating formal Majorana modes $\gamma_v$ to vertices and bilinears $b_e = i\gamma_u\gamma_v$ to oriented edges $e : u \to v$ reproduces the identical squares and pairwise commutation signs. Around any elementary square plaquette $p$ with ordered boundary edges $e_1, e_2, e_3, e_4$, define the scalar $c_p = b_{e_1} b_{e_2} b_{e_3} b_{e_4} = \pm 1$ and the commuting plaquette operator
$$B_p = c_p^{-1} t_{e_1} t_{e_2} t_{e_3} t_{e_4}, \qquad H_f(0) = -K \sum_v A_v - J \sum_p B_p \qquad (K, J > 0).$$
Because any plaquette shares an even number of edges with every vertex and an even number of shared vertices with every edge $e$, all $A_v$, $B_p$, and $t_{e'}$ commute with $B_p$.

Equivalently, on the dual cubic lattice where cubes become vertices and faces $f \in \{f_x, f_y, f_z\}$ carry one qubit each, Chen and Kapustin [14, Appendix A] construct the same phase using the cubic higher cup product $\cup_1$. For cube $c = (x,y,z)$ with faces $L = f_x(x,y,z)$, $R = f_x(x+1,y,z)$, $F = f_y(x,y,z)$, $B = f_y(x,y+1,z)$, $D = f_z(x,y,z)$, and $U = f_z(x,y,z+1)$,
$$(\beta \cup_1 \beta')(c) = \beta(L)\beta'(B) + \beta(L)\beta'(D) + \beta(B)\beta'(D) + \beta(U)\beta'(F) + \beta(U)\beta'(R) + \beta(F)\beta'(R) \pmod 2$$
defines the $Z$-diagonal cube stabilizers $W_c = \prod_{f \subset c} Z_f$, the weight-$3$ hopping operators $U_f = X_f \prod_{f'} Z_{f'}^{\int f' \cup_1 f}$ ($n_Y = 0$),
$$\begin{aligned}
U_{f_x}(0,0,0) &= +\, X_{f_x}(0,0,0)\, Z_{f_y}(-1,0,0)\, Z_{f_z}(-1,0,1), \\
U_{f_y}(0,0,0) &= +\, X_{f_y}(0,0,0)\, Z_{f_z}(0,0,1)\, Z_{f_x}(0,-1,0), \\
U_{f_z}(0,0,0) &= +\, Z_{f_x}(0,0,0)\, X_{f_z}(0,0,0)\, Z_{f_y}(0,1,0),
\end{aligned}$$
and the modified Gauss-law flux-loop stabilizers $G_e = (\prod_{f \in \delta e} X_f) \prod_{f'} Z_{f'}^{\int \delta e \cup_1 f'}$ ($n_Y = 2$, weights $8, 10, 8$):
$$\begin{aligned}
G_{e_x}(0,0,0) &= -\, X_{f_y}(0,0,0)\, X_{f_z}(0,0,0)\, Y_{f_y}(0,0,-1)\, Y_{f_z}(0,-1,0)\, Z_{f_y}(0,-1,-1)\, Z_{f_z}(0,-1,-1)\, Z_{f_x}(1,0,0)\, Z_{f_x}(1,-1,-1), \\
G_{e_y}(0,0,0) &= -\, X_{f_x}(0,0,0)\, Y_{f_z}(0,0,0)\, Y_{f_x}(0,0,-1)\, Z_{f_y}(0,0,-1)\, Z_{f_z}(0,0,-1)\, Z_{f_y}(0,1,0)\, Z_{f_y}(0,1,-1)\, Z_{f_x}(1,0,-1)\, X_{f_z}(-1,0,0)\, Z_{f_y}(-1,0,-1), \\
G_{e_z}(0,0,0) &= -\, Y_{f_x}(0,0,0)\, Y_{f_y}(0,0,0)\, Z_{f_z}(0,0,0)\, Z_{f_y}(0,1,0)\, X_{f_x}(0,-1,0)\, Z_{f_x}(1,0,0)\, X_{f_y}(-1,0,0)\, Z_{f_z}(-1,-1,0).
\end{aligned}$$
Under $H_{\mathrm{FTC}} = -\sum_c W_c - \sum_e G_e$, binary elimination yields stabilizer rank $78/81$ on $L = 3$ (and $189/192$ on $L = 4$ in the edge presentation), leaving $\mathrm{GSD}(T^3) = 8$.

Two structural properties hold across the full spin Hilbert space in both presentations:
1. **Fermionic exchange**: Three hopping operators meeting at a three-arm junction pairwise anticommute, giving $t_{e_1} t_{e_2} t_{e_3} = -t_{e_3} t_{e_2} t_{e_1}$ (and $U_R U_F U_U = -U_U U_F U_R$ on inward cube faces). By the Levin–Wen hopping-operator exchange test [19], the $A_v = -1$ ($W_c = -1$) point excitation is a fermion.
2. **Closed-surface $+I$ identity**: For every closed 2-cycle $S$ ($\partial S = 0$, including non-contractible $T^2$ sheets), expanding $\prod_{p \in S} B_p$ in the $t_e$ operators visits every edge an even number of times. Sorting the product into canceling pairs produces the exact same commutation signs as sorting the $b_e = i\gamma_u\gamma_v$ word, where all pairs cancel to $\prod_{p \in S} c_p$ identically. Thus
   $$\prod_{p \in S} B_p = +I \qquad (\text{and equivalently } \prod_{e \in \Lambda} G_e = +I \text{ for all } \delta\Lambda = 0)$$
   holds as an operator identity on the full spin space, including in all charged sectors.

### 4.2 Pure Diagonal Perturbations Already Permit Positive SSE on Even-$L$ Tori

Consider adding a diagonal string tension without dynamical hopping:
$$H_f(h, 0) = -K \sum_v A_v - J \sum_p B_p - h \sum_e X_e \qquad (\text{dually } H_{\mathrm{FTC}} - \lambda \sum_f Z_f),$$
with $K, J > 0$ and $h \ge 0$. Working in the $X$-basis of $H_f(h, 0)$ (or the $Z_f$-basis of $H_{\mathrm{FTC}}$), $A_v$ and $X_e$ are diagonal while each $B_p$ flips the four boundary $X$-bits of plaquette $p$. Any closed SSE history flips a set of plaquettes $S$ satisfying $\partial S = 0 \pmod 2$.

On any periodic torus $T^3$ with **even** side lengths $L$, every closed 2-cycle $S$ has even cardinality $|S| \in 2\mathbb{Z}$: every homologically trivial boundary $S = \partial C$ of a set of cubes $C$ obeys $|\partial C| = 6|C| - 2|\text{shared faces}| \in 2\mathbb{Z}$, and each non-contractible coordinate plane $T^2$ contributes $L^2 \in 2\mathbb{Z}$ plaquettes. Combining this with $\prod_{p \in S} B_p = +I$ gives
$$\prod_{p \in S} (-B_p) = (-1)^{|S|} (+I) = +I \qquad \text{for every closed loop } \partial S = 0 \text{ on even } L$$
(whereas on odd $L$, a single non-contractible $T^2$ sheet of $L^2$ faces would give $(-1)^{L^2} = -I$). By Hen's theorem [6], there exists a non-local diagonal phase unitary $D$ in the $X$-basis (or $Z_f$-basis) conjugating $B_p \mapsto \prod_{e \in \partial p} Z_e$ (or $G_e \mapsto \prod_{f \in \delta e} X_f$) while leaving $A_v$ and $X_e$ (or $W_c$ and $Z_f$) invariant. Thus $H_f(h, 0)$ and $H_{\mathrm{FTC}} - \lambda \sum_f Z_f$ are already SSE sign-problem-free on even-$L$ tori with zero QCA required, at the cost that $D$ spreads single hopping operators $t_e$ ($U_f$) non-locally.

### 4.3 Matching-Bond Fermion Hopping ($-g \sum_{e \in M} t_e$)

Extending sign-free SSE to include dynamical charge fluctuations requires preventing hopping operators from closing negative anticommuting loops. Fix a static edge matching $M$ of the cubic lattice, so that no two edges in $M$ share a vertex (for instance, on even $L$, pair neighboring vertices along $x$ starting at even $x$), and define
$$H_f(h, g) = -K \sum_v A_v - J \sum_p B_p - h \sum_e X_e - g \sum_{e \in M} t_e, \qquad K, J > 0,\quad h, g \ge 0.$$
A matching hop $t_e$ ($e \in M$) creates, moves, or annihilates a pair of endpoint charges $A_v$, driving genuine transitions between charge sectors.

In the $X$-eigenbasis, $A_v$ and $X_e$ remain diagonal, and every off-diagonal involution in $\{B_p\} \cup \{t_e : e \in M\}$ commutes with every other because $[B_p, t_e] = 0$ and distinct matching edges share no vertices. Any closed SSE walk flips the binary edge chain $\partial S + D_M \equiv 0 \pmod 2$, where $S$ is the mod-$2$ set of plaquettes used oddly and $D_M \subseteq M$ is the mod-$2$ set of matching edges used oddly. Applying the vertex boundary $\partial_1$ gives $\partial_1 D_M = \partial_1(\partial S + D_M) = 0$. Since every vertex touches at most one edge of the matching $M$, $\partial_1 D_M = 0$ forces $D_M = \varnothing$. Consequently, every matching edge $e \in M$ appears an even number of times in any closed history, contributing $(-g t_e)^{2k_e} = g^{2k_e} I > 0$, while the remaining closed plaquette surface $\partial S = 0$ gives $\prod_{p \in S} (-B_p) = +I$ on even $L$.

This proves unit phase across all closed walks of $H_f(h, g)$ in the full spin Hilbert space, covering every $A_v = -1$ charge sector and all $8$ topological sectors. By Hen's theorem [6] (and its perturbation-cone extension in [02_beyond_fdlu_framework_and_boundaries.md](./02_beyond_fdlu_framework_and_boundaries.md)), a diagonal phase unitary $D$ in the $X$-basis maps $H_f(h, g)$ isospectrally to an ordinary stoquastic $\mathbb{Z}_2$ lattice gauge theory coupled to matching-bond Higgs fields:
$$D^\dagger X_e D = X_e, \qquad D^\dagger B_p D = \prod_{e \in \partial p} Z_e, \qquad D^\dagger t_e D = Z_e \quad (e \in M).$$
All dual SSE updates cost $O(1)$ per step without evaluating $D$. Every charge-preserving local observable (constructed as a cycle of $Z$ masks closed by local $B_p$ products) together with $A_v$, $X_e$, and matching hops $t_e$ ($e \in M$) retains a local dual image, while unpaired hops outside $M$ acquire non-local dressings whose explicit phase difference under a bit flip can still be evaluated in polynomial time via $O(N^3)$ binary elimination on flip-mask cosets.

### 4.4 Unconstrained Hopping and the Point-Fermion QCA Obstruction

Once unconstrained fermion hopping is turned on across all edges or faces,
$$H_{\mathrm{FTC}} - \lambda \sum_f U_f \qquad (\text{or } H_f - g \sum_e t_e),$$
adjacent hopping operators immediately generate negative closed walks. Any two inward cube faces such as $(R, F)$ obey $\{U_R, U_F\} = 0$ (and adjacent edges $e, f$ obey $\{t_e, t_f\} = 0$), producing a four-step $-1$ walk
$$(-U_R)(-U_F)(-U_R)(-U_F) = -I, \qquad (-t_e)(-t_f)(-t_e)(-t_f) = -I,$$
as well as a five-step $-1$ walk inside the $W_c = +1$ charge-free sector via $U_{f_z}(0,-1,0) U_{f_y}(0,0,0) U_{f_y}(0,0,-1) U_{f_z}(0,0,0) = +G_{e_x}(0,0,0) W_{(0,0,0)} W_{(0,-1,-1)}$. Furthermore, Chen–Kapustin's exact three-dimensional bosonization [14, Sec. IV, Eqs. (71)–(78)] and related fermionic gauging dualities [20] map $H_{\mathrm{FTC}} - \lambda \sum_f U_f$ to a $\mathbb{Z}_2$ $2$-form gauge theory coupled to dynamical Majorana fermions, leaving a fermionic sign or fixed-gauge-sector problem outside stoquastic bosonic QMC.

This failure reflects a structural no-go theorem on the full spin algebra. Any bounded-spread QCA with a bounded-spread inverse maps a macroscopic charge-transport string to a thickened string with bounded endpoint regions while preserving operator products, disjointness at macroscopic separation, and the Levin–Wen T-junction exchange scalar. It therefore induces a bijection between deconfined point-excitation sectors that preserves exchange statistics (as a localized point excitation cannot map to a macroscopic flux loop under bounded spread). Since `FcBl` has a fermionic point charge ($-1$) whereas the ordinary three-dimensional bosonic toric code has only a bosonic point charge ($+1$), no QCA on the full spin algebra—Clifford or non-Clifford—can map `FcBl` to the bosonic toric code or implement the matching transformation $D$ locally across all edges.

---

## 5. Scope Boundaries and Structural Caveats

To keep proved results sharply separated from open conjectures, five scope boundaries govern the three-dimensional QCA constructions:

1. **Automorphism nontriviality vs. closed-$T^3$ ground-state lower bounds.** At the level of operator-algebra automorphisms, $\tilde{\alpha}_{3F}$ is proven unconditionally non-Clifford-FDLU [10, 11] and unconditionally non-FDLU against general finite-depth unitary circuits with shifts and ancilla stabilization [13]. On a closed periodic $3$-torus $T^3$ without boundaries, however, proving unconditionally that no general (non-Clifford) FDLU can prepare the ground state of $H_{\mathrm{phys}}^{(1)}$ from a product state, or prepare the ground state of $H_{\mathrm{phys}}^{(2)}$ from the untwisted 3D toric code $\otimes$ product state—as well as ruling out finite-time Hamiltonian disentangling—remains open [12, Secs. IV.B and V]. When $H_{\mathrm{phys}}^{(2)}(0)$ is truncated to a slab $T^2 \times [-M, 0]$ with its commuting-projector three-fermion surface on $z = 0$ and a standard $m$-condensed or $e$-condensed toric-code boundary on $z = -M$, compactifying to $2$D yields a strictly two-dimensional commuting-projector Hamiltonian realizing the three-fermion modular tensor category $\mathcal{M}_{3F}$ (or $\text{2D toric code} \boxtimes \mathcal{M}_{3F}$), with chiral central charge $c_- \equiv 4 \pmod 8$. Ruling out FDLU equivalence via slab compactification relies on the widely accepted but unproven conjecture barring $c_- \neq 0 \pmod 8$ chiral topological orders from 2D commuting-projector Hamiltonians (supported by Kapustin and Spodyneiko's proof of vanishing thermal Hall conductance $\kappa_{xy} = 0$ [16], and connected on open chiral surfaces to Golan–Smith–Ringel [17] and Ringel–Kovrizhin [23]).
2. **Imported nontriviality in Model 2.** At the fixed point $\lambda_1 = \lambda_2 = J = g = 0$, the parent of Model 2 factorizes as $(\text{three-fermion Walker–Wang}) \otimes (\text{3D }\mathbb{Z}_2\text{ toric code})$. All QCA nontriviality is carried by the invertible three-fermion factor, and the $\mathrm{GSD} = 8 \to 1$ confinement transition is driven by the ordinary $\mathbb{Z}_2$ gauge sector into the three-fermion Walker–Wang phase.
3. **Basis-dependent vs. intrinsic sign obstruction.** Hen's four-step $-1$ closed walks prove unconditionally that no diagonal phase unitary in the physical computational basis can cure $H_{\mathrm{phys}}^{(1)}$ or $H_{\mathrm{phys}}^{(2)}(\lambda_1 > 0)$. They do not imply a phase-wide obstruction across all local bases for the three-dimensional $\mathbb{Z}_2$ gauge phase itself, which admits an elementary locally stoquastic representative in the untwisted 3D toric code.
4. **Model construction vs. natural condensed-matter Hamiltonians.** Conjugating a gauge–Higgs model by $\tilde{\alpha}_{3F}$ produces weight-$20$ and weight-$22$ non-CSS plaquette operators $\tilde{B}_p^{(1)}$ alongside weight-$9$ and weight-$11$ Walker–Wang terms. Model 1 and Model 2 therefore serve as rigorous proof-of-principle lattice spin models demonstrating full-space non-FDLU sign-problem removal, distinct from naturally occurring condensed-matter interactions.
5. **Boundaries on `FcBl` vs. `FcFl`.** While point-fermion statistics exclude any full-algebra QCA mapping `FcBl` to the bosonic 3D toric code and restrict positive SSE to diagonal perturbations or static edge matchings, they do not exclude the existence of some other locally stoquastic realization of the `FcBl` bulk phase without a boundary. By contrast, the 3D toric code with both fermionic charges and fermionic loop self-statistics (`FcFl`) carries a $(3+1)$-dimensional gravitational anomaly [15].

Taken together, these results settle the central dimensionality-versus-computability question for QCA-based sign cures:

| Spatial Dimension | Unconstrained Tensor-Product QCA Class | $O(1)$ Full-Space Beyond-FDLU Cure? | Required Mechanism & Remaining Obstruction |
| :---: | :--- | :---: | :--- |
| **$d = 2$** | Stably equivalent to $\mathrm{FDLU} \times \text{shift}$ [1] | No | Must restrict to gauge-invariant or sector subalgebras (e.g., twisted quantum doubles [7] or Tambara–Yamagami grade traces); intrinsic chiral obstructions persist [2, 3, 17] |
| **$d = 3$ (Bosonic / 3F)** | Hosts unconditionally non-FDLU Clifford QCA $\tilde{\alpha}_{3F}$ [10, 11, 12, 13] | Yes | Full-space $O(1)$ involution cures Hen-obstructed invertible ($\mathrm{GSD}=1$) and coupled gauge ($\mathrm{GSD}=8 \to 1$) models; closed-$T^3$ general-FDLU ground-state bounds remain open [12] |
| **$d = 3$ (`FcBl`)** | Point-fermion statistics exclude QCA map to 3D bosonic toric code | No | Diagonal tensions and static-matching hops $M$ remain SSE-positive via non-local $D$ on even-$L$ tori; unconstrained hopping hits four-step $-1$ walks and maps to dynamical fermions [14] |

---

## 6. Verified Primary References

1. M. H. Freedman and M. B. Hastings, *Classification of Quantum Cellular Automata*, Commun. Math. Phys. **376**, 1171–1222 (2020), `doi:10.1007/s00220-020-03735-y`, `arXiv:1902.10285`.
2. A. Smith, O. Golan, and Z. Ringel, *Intrinsic sign problems in topological quantum field theories*, Phys. Rev. Research **2**, 033515 (2020), `doi:10.1103/PhysRevResearch.2.033515`, `arXiv:2005.05343`.
3. D. Seo, Minyoung You, H.-C. Kim, and G. Y. Cho, *Most Two-Dimensional Bosonic Topological Orders Forbid Sign-Problem-Free Quantum Monte Carlo: Nonpositive Gauss Sum as an Indicator*, Phys. Rev. Lett. **135**, 146602 (2025), `doi:10.1103/c8n5-l11j`, `arXiv:2503.21925`.
4. S. Bravyi, M. B. Hastings, and S. Michalakis, *Topological quantum order: Stability under local perturbations*, J. Math. Phys. **51**, 093512 (2010), `doi:10.1063/1.3490195`, `arXiv:1001.0344`.
5. A. W. Sandvik, *Stochastic series expansion method with operator-loop update*, Phys. Rev. B **59**, R14157 (1999), `doi:10.1103/PhysRevB.59.R14157`.
6. I. Hen, *Determining QMC simulability with geometric phases*, Phys. Rev. Research **3**, 023080 (2021), `doi:10.1103/PhysRevResearch.3.023080`, `arXiv:2012.02022`.
7. L. Shackleton, *Twisted quantum doubles are sign problem-free*, Phys. Rev. Lett. **136**, 186503 (2026), `doi:10.1103/j6h1-hzyz`, `arXiv:2509.03708`.
8. Y.-A. Chen, M. Sun, N. Tantivasadakarn, Z. Wang, and B. Yang, *Invertible subalgebras for chiral semion topological order*, `arXiv:2610.18953` (2026).
9. S.-T. Zhou, M. Cheng, T. Rakovszky, C. W. von Keyserlingk, and T. D. Ellison, *Finite-Temperature Quantum Topological Order in Three Dimensions*, Phys. Rev. Lett. **135**, 040402 (2025), `doi:10.1103/n9sq-8cxw`, `arXiv:2503.02928`.
10. J. Haah, *Clifford quantum cellular automata: Trivial group in 2D and Witt group in 3D*, J. Math. Phys. **62**, 092202 (2021), `doi:10.1063/5.0022185`, `arXiv:1907.02075`.
11. J. Haah, L. Fidkowski, and M. B. Hastings, *Nontrivial Quantum Cellular Automata in Higher Dimensions*, Commun. Math. Phys. **398**, 469–540 (2023), `doi:10.1007/s00220-022-04528-1`, `arXiv:1812.01625`.
12. W. Shirley, Y.-A. Chen, A. Dua, T. D. Ellison, N. Tantivasadakarn, and D. J. Williamson, *Three-Dimensional Quantum Cellular Automata from Chiral Semion Surface Topological Order and Beyond*, PRX Quantum **3**, 030326 (2022), `doi:10.1103/PRXQuantum.3.030326`, `arXiv:2202.05442`.
13. J. Kwan, D. M. Long, and J. Haah, *Nontriviality proof of the three-fermion QCA in 3d*, `arXiv:2612.04519` (2026).
14. Y.-A. Chen and A. Kapustin, *Bosonization in three spatial dimensions and a 2-form gauge theory*, Phys. Rev. B **100**, 245127 (2019), `doi:10.1103/PhysRevB.100.245127`, `arXiv:1807.07081`.
15. L. Fidkowski, J. Haah, and M. B. Hastings, *Gravitational anomaly of 3+1 dimensional $\mathbb{Z}_2$ toric code with fermionic charges and fermionic loop self-statistics*, Phys. Rev. B **106**, 165135 (2022), `doi:10.1103/PhysRevB.106.165135`, `arXiv:2110.14654`.
16. A. Kapustin and L. Spodyneiko, *Thermal Hall conductance and a relative topological invariant of gapped two-dimensional systems*, Phys. Rev. B **101**, 045137 (2020), `doi:10.1103/PhysRevB.101.045137`, `arXiv:1905.06488`.
17. O. Golan, A. Smith, and Z. Ringel, *Intrinsic sign problem in fermionic and bosonic chiral topological matter*, Phys. Rev. Research **2**, 043032 (2020), `doi:10.1103/PhysRevResearch.2.043032`, `arXiv:2005.05566`.
18. S. Bravyi and A. Kitaev, *Fermionic quantum computation*, Ann. Phys. **298**, 210–226 (2002), `doi:10.1006/aphy.2002.6254`, `arXiv:quant-ph/0003137`.
19. M. Levin and X.-G. Wen, *Fermions, strings, and gauge fields in lattice spin models*, Phys. Rev. B **67**, 245316 (2003), `doi:10.1103/PhysRevB.67.245316`, `arXiv:cond-mat/0302460`.
20. L. Su, *$\mathbb{Z}_2$ lattice gauge theories: Fermionic gauging, transmutation, and Kramers-Wannier dualities*, Phys. Rev. B accepted (2026), `doi:10.1103/gqxv-sfgr`, `arXiv:2510.20893`.
21. F. J. Burnell, C. W. von Keyserlingk, and S. H. Simon, *Phase transitions in three-dimensional topological lattice models with surface anyons*, Phys. Rev. B **88**, 235120 (2013), `doi:10.1103/PhysRevB.88.235120`, `arXiv:1303.0851`.
22. F. J. Burnell, X. Chen, L. Fidkowski, and A. Vishwanath, *Exactly soluble model of a 3D symmetry protected topological phase of bosons with surface topological order*, Phys. Rev. B **90**, 245122 (2014), `doi:10.1103/PhysRevB.90.245122`, `arXiv:1302.7072`.
23. Z. Ringel and D. L. Kovrizhin, *Quantized gravitational responses, the sign problem, and quantum complexity*, Sci. Adv. **3**, no. 9, e1701758 (2017), `doi:10.1126/sciadv.1701758`, `arXiv:1704.03880`.
