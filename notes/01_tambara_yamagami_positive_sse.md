# A positive thermal expansion for Tambara–Yamagami string nets

On a honeycomb edge, one measurement distinguishes the noninvertible string $\sigma$ from every Abelian string. Call the result $x_e=1$ for $\sigma$ and $x_e=0$ otherwise. Inserting a $\sigma$ loop around a hexagon reverses all six of these bits. The same move can have negative or complex amplitudes between individual edge states. A thermal history of the bits leaves the Abelian labels unobserved. Their trace can be taken exactly, including when the history covers the entire torus.

**Theorem.** Take a finite Abelian group $A$ of order $d$, a nondegenerate symmetric bicharacter $\chi$, and either Frobenius–Schur indicator $\epsilon=\pm1$. On a connected periodic honeycomb torus with ordinary simple hexagons ($L\ge2$ on the square array of unit cells), the Hamiltonian (1) has a nonnegative stochastic series expansion (SSE) for its **full edge-space partition function**. This holds for every inverse temperature $\beta\ge0$, plaquette coupling $J_p\ge0$, finite real vertex coupling $K_v$, and real potential $V(x)$ depending only on the edge grades. A history that flips every face an odd number of times has internal trace $+d$ in each of the four spatial winding sectors. Every other closed history has the nonnegative integer multiplicity of its initial grade and conserved quantum numbers. For fixed $A$ this integer takes polynomial work in the lattice size. The remaining cost of a history is the evaluation of $V$ on its time slices, polynomial for efficiently specified potentials and linear in the number of flips after initialization for bounded-range terms of bounded density.

## 1. Microscopic Hamiltonian and oriented plaquette

Write $A$ additively, with vacuum $0$. A bicharacter obeys $\chi(a+b,c)=\chi(a,c)\chi(b,c)$ and the same law in the second argument, with values on the unit circle. Nondegeneracy means that $\chi(a,\cdot)=1$ only for $a=0$. The string labels form $A\sqcup\{\sigma\}$. Their fusion rules are

$$
a\otimes b=a+b,\qquad a\otimes\sigma=\sigma\otimes a=\sigma,\qquad
\sigma\otimes\sigma=\bigoplus_{a\in A}a .
$$

The duals are $\bar a=-a$ and $\bar\sigma=\sigma$. The dimensions are $d_a=1$ and $d_\sigma=\sqrt d$, so the squared total quantum dimension of the input is $\mathcal D^2=2d$. Each oriented edge has a $(d+1)$-dimensional Hilbert space. Reversing its arrow dualizes its label. At a fusion vertex $i,j\to k$, the diagonal projector $Q_v$ tests whether $k$ occurs in $i\otimes j$. The splitting vertex uses the adjoint rule.

Let $B_p^s$ insert a loop of type $s$ in face $p$ and fuse it into the boundary. Both its incoming and outgoing rim states must pass all six incident vertex tests. It acts as zero elsewhere, even for $s=0$. Thus $B_p^0=D_p=\prod_{v\in\partial p}Q_v$. This extension specifies the energy and dynamics of vertex defects at finite $K_v$. With all other labels on the lattice held fixed, the Hamiltonian is

$$
H=-\sum_v K_vQ_v-\sum_p J_p B_p+V(x),\qquad
B_p=\frac{1}{2d}\left(\sum_{a\in A} B_p^a+\sqrt d\,B_p^\sigma\right).
\tag{1}
$$

For example, $V=-h\sum_e(-1)^{x_e}$ penalizes $\sigma$ strings when $h>0$. A field that distinguishes the vacuum from a different $a\in A$ on an even edge resolves information beyond $x$. [Levin and Wen, Phys. Rev. B **71**, 045110 (2005)](https://doi.org/10.1103/PhysRevB.71.045110)

### Recoupling at the six corners

Use an orthonormal fusion basis. Write $F(a,b,c;t,e,f)$ for the amplitude from $((ab)_e c)_t$ to $(a(bc)_f)_t$. It vanishes unless $e\in ab$, $t\in ec$, $f\in bc$, and $t\in af$. For $a,b\in A$ the three families below give all departures from a unit entry on the allowed channels.

$$
\begin{aligned}
 F(a,\sigma,b;\sigma,\sigma,\sigma)&=\chi(a,b),\\
 F(\sigma,b,\sigma;a,\sigma,\sigma)&=\chi(b,a),\\
 F(\sigma,\sigma,\sigma;\sigma,a,b)&=\frac{\epsilon}{\sqrt d}\,\overline{\chi(a,b)} .
\end{aligned}
\tag{2}
$$

The last matrix is unitary since $\sum_b\chi(a-a',b)=d\,\delta_{a,a'}$. The orientation matters already for $A=\mathbb Z_3$, where $\chi(a,b)=\exp(2\pi iab/3)$ and $1$ and $-1$ label distinct strings. [Gelaki, Naidu and Nikshych, Sec. 4.1](https://arxiv.org/abs/0905.3117)

Fix edge types $0,1,2$ at each vertex. Orient types $0,2$ from the first honeycomb sublattice to the second, and type $1$ in the reverse direction. At either sublattice the label on type $1$ must occur in the fusion of the labels on types $0$ and $2$. Around a face write $i_j$ for the input rim label, $i'_j$ for the output, and $e_j$ for the external leg between rim edges $j-1$ and $j$. Indices are cyclic, with $j=1,\ldots,6$. The six local branchings, in order, are

$$
i_6 i_1\to e_1,\quad i_1 e_2\to i_2,\quad i_3 e_3\to i_2,\quad
i_4 i_3\to e_4,\quad e_5 i_4\to i_5,\quad e_6 i_6\to i_5 .
$$

The primed labels obey the same tests. The following construction gives $\langle i'|B_p^s|i\rangle$, with the external legs unchanged.

1. Open the inserted loop in the vacuum channel $s\bar s\to0$. In the positive vertex normalization $Y(a,b;c)=\sqrt{d_a d_b/d_c}$ this gives $Y(s,\bar s;0)=d_s$. The three alternating vertices whose normalizations survive are $i_6i_1\to e_1$, $i_3e_3\to i_2$ and $e_5i_4\to i_5$. Dividing their incoming factors by their outgoing factors gives the scalar

   $$
   R=d_s\frac{Y(i_6,i_1;e_1)Y(i_3,e_3;i_2)Y(e_5,i_4;i_5)}
                {Y(i'_6,i'_1;e_1)Y(i'_3,e_3;i'_2)Y(e_5,i'_4;i'_5)} .
   $$

2. Move the loop past each external leg by changing the association of its three incident labels. Reading the four fusion tests of $F$ fixes the intermediate channels to the old and new rim labels. Traversing the inverse recoupling gives the complex conjugate matrix element. For example, at leg 3 the two trees are $((\bar s\,i_3)_{i'_3}e_3)_{i'_2}$ and $(\bar s(i_3e_3)_{i_2})_{i'_2}$. At leg 2 the same change of association is traversed in reverse. The six corner factors are

   | Leg | Factor $C_j$ |
   |---|---|
   | 1 | $\overline{F(i'_6,\bar s,i_1;e_1,i_6,i'_1)}$ |
   | 2 | $\overline{F(\bar s,i_1,e_2;i'_2,i'_1,i_2)}$ |
   | 3 | $F(\bar s,i_3,e_3;i'_2,i'_3,i_2)$ |
   | 4 | $F(i'_4,\bar s,i_3;e_4,i_4,i'_3)$ |
   | 5 | $\overline{F(e_5,i_4,s;i'_5,i_5,i'_4)}$ |
   | 6 | $F(e_6,i_6,s;i'_5,i_5,i'_6)$ |

3. At edges 6 and 4 the doubled strand turns back into the vacuum. Recoupling $((i_j s)_{i'_j}\bar s)_{i_j}$ to $(i_j(s\bar s)_0)_{i_j}$ gives a forward factor on edge 6 and an inverse factor on edge 4. Joining the loop gives

   $$
   \langle i'|B_p^s|i\rangle
   =R\,F(i_6,s,\bar s;i_6,i'_6,0)\,
    \overline{F(i_4,s,\bar s;i_4,i'_4,0)}\prod_{j=1}^{6}C_j .
   \tag{3}
   $$

   For $s=i_j=\sigma$, the vacuum-channel entry is $\epsilon/\sqrt d$ by (2). Other corners can also contain $\epsilon$. In particular the positive circle dimension alone does not determine a bent strand's amplitude.

Equation (3) is the Lin–Levin–Burnell plaquette in positive $Y$ normalization. For the Hahn–Wolf form, write the rim as $g,h,i,j,k,l$ and the legs as $a,b,c,\ell_4,e,f$ in the same cyclic order. Dualize rim positions $g,h,i$ on both time slices and legs $c,\ell_4,e$ in converting stored labels to these local arrows. A left bend contributes $\sqrt{d_{\bar u}d_w/d_v}\,F(u,\bar u,w;w,0,v)$, and a right bend contributes $\sqrt{d_{\bar v}d_w/d_u}\,\overline{F(w,\bar v,v;w,u,0)}$. For $u=w=\sigma$ on the left or $v=w=\sigma$ on the right, the square root cancels $1/\sqrt d$ and leaves $\epsilon$.

To evaluate the kernel in these arrows, prime the output rim. Inserting the recouplings at external legs $a$ through $f$ gives the successive factors

$$
\begin{aligned}
 &F(\bar a,\bar g,\bar s;\bar l',\bar l,\bar g'),\qquad
 \overline{F(\bar g',s,h;\bar b,\bar g,h')},\qquad
 \overline{F(s,h,\bar c;i',h',i)},\\
 &F(s,j,\ell_4;i',j',i),\qquad
 \overline{F(\bar k,\bar s,j';e,\bar k',j)},\qquad
 \overline{F(f,\bar k,\bar s;\bar l',\bar l,\bar k')}.
\end{aligned}
$$

Multiply their product by the two vacuum factors $F(\bar g,\bar s,s;\bar g,\bar g',0)F(\bar s,s,j;j,0,j')$. The remaining normalizations multiply to $d_s\sqrt{d_gd_hd_{i'}d_jd_kd_{l'}/(d_{g'}d_{h'}d_i d_{j'}d_{k'}d_l)}$. In particular the last denominator factor is the input $d_l$, as follows from multiplying the individual corners. This gives a second microscopic construction in a specified branching. [Hahn and Wolf, Sec. II and Appendix C](https://doi.org/10.1103/PhysRevB.102.115154) · [Both oriented kernel implementations](../code/ising_ty/microscopic.py)

On the support $D_p=1$, insert two nested loops and resolve $s\otimes t$ into its allowed channels. Fusing the resulting loops into the rim gives $B_p^s B_p^t=\sum_u N_{st}^u B_p^u$, where $N_{st}^u$ is the fusion multiplicity. Reversing a loop takes the adjoint, $(B_p^s)^\dagger=B_p^{\bar s}$. Loops on distinct faces can both be drawn before fusing either into the lattice. Recoupling in the two orders agrees by the pentagon identity. A nonzero move preserves the six valid vertex tests and leaves all other vertices untouched. It follows that the loops commute on distinct faces also with the zero extension, and that all $Q_v$ commute with (1).

## 2. Why an edge-state history can have a phase

Two closed walks on one ordinary hexagon illustrate the microscopic problem. On a $2\times2$ torus, type $t$ in cell $(X,Y)$ has edge index $3(2Y+X)+t$. The types connect the first sublattice in $(X,Y)$ to the second in $(X,Y),(X-1,Y),(X,Y-1)$ respectively. Use rim $(0,4,5,9,10,2)$ and legs $(1,8,3,7,11,6)$ for face 0. A string of twelve digits lists edge labels in index order. In each row of the table the last state returns to the first, and the entries are in traversal order. Use $2=\sigma$ for Ising and $3=\sigma$ for $\mathbb Z_3$, with $\omega=e^{2\pi i/3}$.

| Input, $\epsilon=+1$ | Four successive edge states | Entries of $B_0$ | Product |
|---|---|---|---|
| Ising | $000202220022\to202220220202\to000202220122\to202220220212$ | $(1,1,-1,1)/(4\sqrt2)$ | $-2^{-10}$ |
| $\mathrm{TY}(\mathbb Z_3)$ | $000303330033\to303330330313\to000303330133\to303330330303$ | $(1,\omega,1,1)/(6\sqrt3)$ | $\omega/11664$ |

Substitution in (3) selects $s=\sigma$ at each step because the grades change on all six rim edges. Only this face has that boundary, so summing the plaquettes multiplies each entry by its coupling in $-H$. Vertex terms and $V$ are diagonal. Under $|z\rangle\mapsto e^{i\theta_z}|z\rangle$, each step acquires $e^{i(\theta_z-\theta_{z'})}$, whose product on the walk is one. Even a many-edge diagonal rephasing leaves both obstructions intact. [Ising patch check](../code/tests/test_microscopic.py) · [Complex walk record](../code/ising_ty/results/microscopic.json)

There is a local obstruction for every $d>1$ on the full edge space. Take all six external legs to be $\sigma$. Put Abelian labels $u=(u_1,u_2,u_3)$ on rim edges $1,3,5$, with $\sigma$ on the other three. A $\sigma$ flip takes this to the opposite alternating grade with Abelian labels $v=(v_1,v_2,v_3)$ on edges $2,4,6$. Both patterns satisfy all six corner tests for any $u,v\in A^3$. The first four corner phases in (3) are $\overline{\chi(v_3,u_1)},\overline{\chi(v_1,u_1)},\chi(v_1,u_2),\chi(v_2,u_2)$. The last two corners give $\chi(v_2,u_3),\overline{\chi(v_3,u_3)}$, each with factor $\epsilon/\sqrt d$. Both vacuum factors also give $\epsilon/\sqrt d$, while $R=\sqrt d$. Including the coefficient of $B_p^\sigma$ in (1) yields the block

$$
B_{v,u}=\frac{\chi(v_1,u_2-u_1)\,\chi(v_2,u_2+u_3)\,
                    \overline{\chi(v_3,u_1+u_3)}}{2d^2}.
$$

Choose $a,b$ with $\chi(b,a)\ne1$, possible by nondegeneracy. Restrict the input triples to $0,(0,a,0)$ and the output triples to $0,(b,0,0)$. Three entries have unit phase and the fourth has phase $\chi(b,a)$. Traversing that entry in the forward direction and returning on the other three gives a closed-walk product $\chi(b,a)/(2d^2)^4$. Spectator defects are allowed at finite vertex energy. This argument covers both indicators and uses only one ordinary face with nonzero coupling.

An edge rotation that mixes labels requires a separate test. For Ising, apply the normalized Hadamard to $(0,\psi)$ on every edge and fix $\sigma$. With all external legs still fixed to $\sigma$, the preceding block becomes a binary Fourier sum. Before the rotation its entries read

$$
B_{v,u}=2^{-3}(-1)^{v^{\mathsf T}Mu},\qquad
Mu=(u_1+u_2,u_2+u_3,u_3+u_1)\pmod 2 .
$$

The rotated element between bit triples $i,j$ is $2^{-6}\sum_{u,v}(-1)^{j\cdot v+v^{\mathsf T}Mu+i\cdot u}=2^{-3}\sum_{Mu=j}(-1)^{i\cdot u}$. With rows and columns indexed by $000,011$, the resulting minor is $\tfrac14\left(\begin{smallmatrix}1&1\\1&-1\end{smallmatrix}\right)$. Its four corners give a negative closed walk. All external legs stay fixed under this rotation, and the grade change still selects a single face.

There is also a general restriction on product rotations that preserve every vertex projector. For $d>1$, tracing $Q_v$ over two edges gives eigenvalue $d+1$ for each Abelian label on the third edge ($d$ group-only completions and one $\sigma\sigma$ completion) and $2d$ for $\sigma$. The distinct eigenvalues force each local rotation to preserve the two grades. On three even legs the allowed triples have the form $(a,b,a+b)$. The support of a rotated product ket is a Cartesian product. If that product lies in the allowed triples, fixing any two entries determines the third, so each support is a singleton. Such rotations only permute and rephase the labels. The two witnesses exclude this entire class for their respective models. Rotations that also transform the vertex constraints can change a closed-walk phase, as the Hadamard calculation illustrates. A microscopic walk alone supplies no general no-go theorem for that larger class.

## 3. Conserved characters and the trace of a grade history

Fix the binary eigenvalues $q_v$ of the vertex projectors. Let $G$ be the faces whose six vertices have $q_v=1$. On each $p\in G$, fusion and adjunction make $a\mapsto B_p^a$ a unitary representation of $A$. Its eigenvalues are the characters $\eta_p$ of $A$. The orthogonal projector onto character $\eta_p$ is

$$
\Pi_{p,\eta_p}=\frac1d\sum_{a\in A}\overline{\eta_p(a)}B_p^a .
$$

Indeed on a character $\lambda$ this sum is $d^{-1}\sum_a\overline{\eta_p(a)}\lambda(a)=\delta_{\eta_p,\lambda}$. All these projectors commute with one another. An Abelian loop preserves every edge grade, so they commute also with the grade measurement and with $V(x)$. On a bad face all loops vanish and there is no character to specify. Write $\mathcal H_{x,\eta,q}$ for the subspace with the specified grade, characters and vertex tests, and $m(x,\eta,q)$ for its dimension. These subspaces at fixed $x$ will be called fibers.

Put $P_p=d^{-1}\sum_a B_p^a$ and $T_p=B_p^\sigma/\sqrt d$. Fusion of two $\sigma$ loops gives $T_p^2=P_p$, and $\bar\sigma=\sigma$ gives $T_p^\dagger=T_p$. Equation (1) gives $B_p=(P_p+T_p)/2$. On a good face $P_p$ projects onto the trivial character. For a vector $u$ outside that character, $\|T_pu\|^2=\langle u,P_pu\rangle=0$. On a bad face both terms vanish. The **active faces** are therefore $D=\{p\in G:\eta_p=1\}$, where $1$ denotes the character identically one. There $T_p$ is a unitary involution, and all active $T_p$ commute. Because $a\sigma=\sigma$ and $\sigma\sigma=\oplus_a a$, it sends the entire fiber at $x$ onto the fiber at $x+\partial p$, with $\partial p$ its six rim bits and addition modulo two. This proves constancy of $m$ along each orbit of active flips while allowing it to differ between orbits.

Define $\Gamma_p=J_p/2$ and $C=\sum_vK_vq_v+\sum_{p\in D}\Gamma_p$. On the block labeled by $q,\eta$, $-H=C-V(x)+\sum_{p\in D}\Gamma_pT_p$. To write a discrete SSE, split $V=\sum_b v_b$ and choose $c_b\ge\max_x v_b(x)$. One term suffices for an arbitrary finite-volume potential. Expand the exponential after taking $C-\sum_b c_b$ outside. An ordered sequence of $n$ diagonal insertions and flips, starting at $x_0$, has weight

$$
e^{\beta(C-\sum_b c_b)}\frac{\beta^n}{n!}
\prod_{j\ {\rm diagonal}}\!\big[c_{b_j}-v_{b_j}(x_{j-1})\big]\,
\prod_{j\ {\rm flip}}\Gamma_{p_j}\;\mathcal M .
\tag{4}
$$

Diagonals leave $x_j=x_{j-1}$, and flips add $\partial p_j$. If $x_n\ne x_0$ the trace vanishes. Otherwise let $k_p$ be the parity of the number of flips on $p$, with $k_p=0$ on inactive faces. Then $\sum_p k_p\partial p=0$. At a shared edge the two incident face parities must coincide. Connectivity of the dual graph makes all parities equal. Pair cancellation of the commuting involutions now gives just two traces,

$$
\mathcal M=
\begin{cases}
 m(x_0,\eta,q), & k_p=0\text{ for every }p,\\
 \operatorname{Tr}_{\mathcal H_{x_0,1,1}} W,\quad W=\prod_p T_p,
     & k_p=1\text{ for every }p .
\end{cases}
\tag{5}
$$

The second case requires all faces active, hence every vertex valid. It is the only place where the signs of the $\sigma$ recouplings can survive taking the internal trace. The polynomial evaluation of the first line and the value of the second are derived below.

For ordered flip times $0<t_1<\cdots<t_n<\beta$, summing the diagonal insertions on each interval exponentiates its constant diagonal energy. The continuous-time density, with respect to $\prod_j dt_j$, becomes

$$
e^{\,\beta C-\int_0^\beta V(x(t))\,dt}\,\mathcal M\prod_{j=1}^{n}\Gamma_{p_j}.
\tag{6}
$$

Here $n$ counts flips only. Summing (4) or integrating (6) includes the initial grade and all $q,\eta$. At $\beta=0$ only the empty history contributes and $\sum_{x,\eta,q}m(x,\eta,q)=(d+1)^E$, where $E$ is the number of edges. Equation (6) needs only the values of $V$ on the history, including when finding its maximum for a discrete shift would be expensive.

## 4. Counting a fiber with unresolved vertex defects

Fix $x$. Each of the $E_0$ edges with $x_e=0$ now holds a variable $z_e\in A$. A vertex with two $\sigma$ edges always passes. A vertex with one or three always fails. A conflicting $q_v$ makes $m=0$. The remaining vertices form the set $V_0$ with three Abelian edges. Write $\delta_v(z)$ for their oriented divergence, the sum of outgoing group labels minus incoming ones. The test is $\delta_v=0$ if $q_v=1$ and $\delta_v\ne0$ if $q_v=0$. For example, over $\mathbb Z_3$ the latter test sums both charges $1$ and $2$.

### Abelian loops as shifts and phases

Evaluate (3) with $s=a\in A$. Fusion forces $i'_j=i_j-a$ on even rim edges $1,2,3$, and $i'_j=i_j+a$ on even rim edges $4,5,6$. Odd rim labels remain $\sigma$. All dimension ratios and the two vacuum factors equal one. At a good corner the only possible phase arises when both adjoining rim edges are $\sigma$, in which case the external leg is an even edge. Substitution in the six rows of (3) gives, in order,

$$
\overline{\chi(-a,e_1)},\quad
\overline{\chi(-a,e_2)},\quad
\chi(-a,e_3),\quad
\chi(-a,e_4),\quad
\overline{\chi(e_5,a)},\quad
\chi(e_6,a).
$$

Thus the exponents of $\chi(a,e_j)$ are $(+1,+1,-1,-1,-1,+1)$ at the contributing corners. Every other corner has unit scalar. With external-leg labels drawn from $z$, write the action as

$$
U_p(a)|z\rangle=L_p(a;z)\,|z+t_p(a)\rangle .
\tag{7}
$$

Here $t_p$ is the signed shift above, and $L_p(a;\cdot)$ is the product of the external-leg characters. This is a finite-group version of a shift times a clock. Its dependence on every group variable is explicit, also for nonreal $\chi$.

For $p\in G$ extend (7) as a bare shift and clock on all of $\mathbb C[A^{E_0}]$, then impose the vertex tests by projectors. Each shift has zero divergence at every all-even vertex. Also $U_p(a)U_p(b)=U_p(a+b)$ since the clock sits on external legs disjoint from the rim. For two faces the commutator of bare shifts and clocks is a scalar phase, since translating the argument of a character multiplies it by a constant. To fix that scalar, set every all-even divergence to zero. This nonempty subspace contains the all-zero group labeling. Every face in $G$ has admissible corners there, and its two physical loop insertions commute. Hence the scalar equals one on the entire bare space. This argument permits additional all-even vertex defects in the fiber being counted.

### Trace of the commuting projectors

Nondegeneracy identifies $A$ with its character group by $u\mapsto\chi(u,\cdot)$. At $v\in V_0$ the projector for the binary test has the Fourier expansion

$$
\frac1d\sum_{u\in A}w_v(u)\chi(u,\delta_v(z)),\qquad
w_v(u)=
\begin{cases}
1 & q_v=1,\\
d\,\mathbf1_{u=0}-1 & q_v=0 .
\end{cases}
$$

Indeed the uniform sum of the characters equals $\mathbf1_{\delta_v=0}$. The second line subtracts that projector from the identity. This subtraction is essential when a nonzero divergence has several allowed values.

For $a=(a_p)_{p\in G}$ and $u=(u_v)_{v\in V_0}$, multiply the operators $U_p(a_p)$ and the vertex clocks $Z(u)|z\rangle=\prod_v\chi(u_v,\delta_v(z))|z\rangle$ in one fixed order. The total shift and total clock are sums in $A^{E_0}$ and its character group. Let $R_0$ be the simultaneous kernel of these two homomorphisms. A nonzero shift has no diagonal matrix elements. For zero shift a nontrivial clock has zero trace by character orthogonality. On $R_0$ the product is a scalar $c(a,u)$ times the identity. Expanding all projectors gives exactly

$$
m(x,\eta,q)=d^{\,E_0-|G|-|V_0|}
\sum_{(a,u)\in R_0}
c(a,u)\prod_{p\in G}\overline{\eta_p(a_p)}
       \prod_{v\in V_0}w_v(u_v).
\tag{8}
$$

To compute $c$, start with the all-zero edge labels, apply the operators from right to left, and multiply the phases using the label values *before* each shift. The final labels equal the initial ones on $R_0$. Equivalently, multiplying $(t,L,c)$ by $(t',L',c')$ with the primed map acting first gives $(t+t',LL',cc'L(t'))$. Character phases can be stored as exact rational multiples of $2\pi$. The product is a representation of the parameter group since its generators commute. Consequently $c$ restricts to a character on $R_0$. Though (8) includes subtractions and complex phases, its value is the rank of an orthogonal projector. This deterministic calculation occurs before sampling.

### Why only two group parameters need to be propagated

Set the face parameter to zero off $G$. Adjacent faces translate any shared even edge with opposite signs, so zero total shift equates the two face parameters there. For zero total clock the signed parameters supplied by the two endpoints of each even edge must sum to zero. Nondegeneracy of $\chi$ makes this a group equation. The local form of these equations bounds the kernel size.

1. At an all-even vertex its three incident face parameters have one common value $t$. Its other datum is $u_v$, supplying the clock parameter $\pm u_v$ on each leg, with sign from the divergence. At a two-$\sigma$ vertex, the faces touching the lone even edge have a common parameter $t$. The face between the $\sigma$ edges carries a second parameter $r$ and supplies the endpoint clock $\pm r$ by (7). At an odd-$\sigma$-degree vertex all incident faces are bad, so all their parameters and endpoint clocks are zero.
2. Travel across an even edge. Its two faces give the common $t$ at the far endpoint. Its zero-clock equation fixes the far endpoint's second parameter from the near one, up to the prescribed sign. Travel across a $\sigma$ edge. Both adjacent face values are already shared. At a far two-$\sigma$ vertex one of these is the $t$ next to its even leg, and the other is $r$. A far odd-degree vertex requires both to be zero.
3. Choose one vertex, try its at most $d^2$ initial pairs, and propagate along a spanning tree of the connected honeycomb. Reject inconsistent repeated assignments, nonzero parameters on bad faces, or failed edge equations. Check the remaining edges and all face identifications at the end. Each surviving seed specifies one kernel element, and every kernel element fixes its seed. This proves $|R_0|\le d^2$.

For $N$ cells and fixed $A$, the propagation and (8) take $O(d^2 N)$ group and phase operations with $O(N)$ working group words. The integers being formed have $O(N\log(d+1))$ bits at fixed category. A second implementation can decompose $A=\bigoplus_i\mathbb Z_{d_i}$ and solve the shift and clock congruences by integer Smith normal form. Treating a composite cyclic order as a field would discard solutions.

As an example of the defect sum, take $x=0$ with exactly two invalid vertices. Total divergence vanishes, so their charges are $(a,-a)$ for any of the $d-1$ nonzero $a$. For each choice, group labels on the $E-N_v+1$ edges off a spanning tree are free. The divergence equations determine the tree labels leaf by leaf, and the last equation holds by total charge neutrality. All Abelian loops are pure translations here. Since $G$ is proper, a face chain supported on $G$ with zero boundary must be constant everywhere and vanish off $G$, hence it vanishes everywhere. The $d^{|G|}$ translations therefore act freely. On each orbit the character projector picks one Fourier vector for every $\eta$. This gives $m=(d-1)d^{E-N_v+1-|G|}$ for each assignment of good-face characters. In particular for $\mathbb Z_3$ both assignments $(1,2)$ and $(2,1)$ enter a single binary defect pattern.

There is also a polynomial bit-cost version when the cyclic orders and the character phases on generators are supplied in binary. Along the propagation every vertex parameter is zero or a signed copy of one of the two initial values. Split the seed domain according to which of these two values vanish. On each of the four patterns $\prod_v w_v(u_v)$ is a known integer. Enforce a nonzero seed by subtracting the sum with that seed set to zero. Each resulting domain is a subgroup defined by the edge congruences and optional seed-zero equations. On it $c\prod_p\bar\eta_p$ is a character. Its sum is the subgroup order if it is trivial and zero otherwise. Smith reduction supplies the order and generators, and the multiplication rule after (8) tests triviality on the generators. Only a constant number of subgroup sums are required. This argument computes the rank at **binary** $q$, with no enumeration of assignments of distinct nonzero charges to the defects.

## 5. The all-faces trace on the torus

Here every $q_v=1$ and every $\eta_p$ is trivial. The $\sigma$ edges form closed curves. Adding a face boundary deforms such a configuration locally. The grades modulo these additions are the four classes $w\in H_1(T^2,\mathbb Z_2)$, measured by crossing two independent closed dual cuts. There are $2^{N_p-1}$ grades per class, since the sole relation between the $N_p$ face boundaries is their total sum. Let $m_w$ be the dimension at one grade in this class. The product $W=\prod_p T_p$ preserves that grade and is a Hermitian involution. If $g_w$ denotes its number of $+1$ eigenvalues there, then

$$
\operatorname{Tr}_{\mathcal H_{x,1,1}}W=g_w-(m_w-g_w)=2g_w-m_w .
\tag{9}
$$

Transport by any product of flips intertwines $W$, so a single representative grade suffices in each class.

### Size of the fiber

For $w=0$, choose $x=0$. An admissible Abelian labeling is a divergence-free $A$-valued chain. All clocks in (7) disappear and the face loops add oriented boundaries. A simultaneous invariant wavefunction is constant on each coset of these boundaries. The coset records the two independent $A$ fluxes on the torus, giving $m_0=|H_1(T^2,A)|=d^2$.

For $w\ne0$, choose a representative made of a single essential simple $\sigma$ loop of length $\ell$. To see why one suffices, decompose any trivalent closed grade graph into its disjoint simple loops. A contractible loop has zero homology. Disjoint essential simple curves on a torus share the same primitive integral slope up to sign since their intersection number vanishes. A nonzero mod-two total then contains an odd number of these curves, and one carries the desired class.

There are $E-\ell$ Abelian edges and $N_v-\ell$ vertices at which to impose group conservation, where $N_v$ counts vertices. Each component of the even-edge graph meets the loop. Indeed a path from an off-loop vertex to its first loop vertex travels only on even edges. Take a forest rooted at the loop vertices and solve each off-loop divergence equation for its parent edge, from the leaves inward. The coefficient is $\pm1$, hence invertible for every $A$. There are $d^{E-\ell-(N_v-\ell)}=d^{N_p}$ allowed assignments, using the torus Euler relation.

What fraction can survive the Abelian face projections? Consider the homomorphism taking a face chain over $A$ to its oriented boundary restricted to the even edges. This is the translation part of (7), up to the common choice of boundary orientation. A chain in its kernel has full boundary supported on the single simple loop. Divergence conservation forces a constant oriented coefficient $a$ all around that loop. For primitive slope $(r,s)$ its homology would be $(ra,sa)$. A boundary has zero homology, and there are integers $k,l$ with $kr+ls=1$, so $a=0$. The full boundary therefore vanishes. The face coefficients agree across every edge, and the kernel consists of the $d$ constant face assignments. The translation image has order $d^{N_p-1}$. Its orbits on admissible assignments all have that size because a nonzero translation fixes no assignment. There are consequently $d$ orbits. Within one orbit a single amplitude fixes the rest by (7) up to the specified phases, so at most one independent invariant vector survives. We have obtained $m_w\le d$ for $w\ne0$ without assuming that the stabilizer phases are trivial.

### Counting the fixed vectors of $W$

The operator $W$ does not depend on $V$ or the couplings. To determine $g_w$, set $V=0$ and take all vertex and plaquette couplings positive. The commuting fixed-point projectors then require $Q_v=B_p=1$. Since $B_p=(P_p+T_p)/2$ with $T_p=0$ or an involution on the respective character spaces, $B_p=1$ means $T_p=+1$. Pick the component of a ground vector in one reference grade. Invariance fixes its component in every other grade by transport along a path of flips. Two such paths between the same grades differ by an even use of every face, or by $W$. Consequently transport is consistent exactly on the $W=+1$ subspace. Conversely, transporting any such vector and summing the components over the orbit gives a ground vector. Restriction to the reference grade inverts this construction. Thus $g_w$ equals the number of fixed-point torus ground states with the specified winding.

To count them we use the fixed-point string-net identification of the torus ground space with the torus state space of the Drinfeld center, the theory of bulk anyons. One way to see the counting rule is to cut the torus to an annulus. Annular string configurations modulo local recoupling form an algebra under stacking, with one simple matrix block for each bulk anyon. Closing the annulus identifies the two cyclic orders of a product. In a matrix block, all off-diagonal units are commutators and all diagonal units become equal modulo commutators. Thus closing leaves one independent state per simple anyon. In the solid-torus picture it is represented by that anyon's line along the core. A second line along the core acts by fusion. A line around the meridian takes one complete braid around the core label.

The grading defines an order-two boson $b$ with underlying vacuum string. Passing $b$ through a group string has amplitude $+1$ and through $\sigma$ has amplitude $-1$. The product rule for these signs at a fusion vertex is precisely the grade fusion law. Thus a closed $b$ line measures the product of $(-1)^{x_e}$ on its crossings with the honeycomb, with no change of edge labels. The two winding measurements on the ground space are the core and meridian $b$ lines. They square to one and commute because the crossing of $b$ with itself is trivial. [Levin and Wen](https://doi.org/10.1103/PhysRevB.71.045110) · [Gelaki, Naidu and Nikshych, Secs. 3–4](https://arxiv.org/abs/0905.3117)

The center classification specifies how $b$ acts. Identify a group character with its element of $A$ using $\chi$ and the sign convention for duals. The even labels before imposing the grade symmetry are ordered pairs from $A^2$ with the two coordinates exchanged by that symmetry. The $d$ diagonal pairs each admit two choices of sign, called $X$ below. Each off-diagonal pair and its partner combine to one $Y$. In the odd component there are $d$ choices of a phase function refining the bicharacter. Its value on $a+b$ is fixed by its values on $a,b$ and the bicharacter, so the ratio of any two choices is an ordinary character. Each admits two choices of a square root in the rule for moving the string through $\sigma$, giving the labels $Z$. The indicator changes the square under that root. Both choices exist for either indicator. Fusion with $b$ reverses the sign choice on a fixed label and preserves the unique lift of a paired label. [Gelaki, Naidu and Nikshych, Proposition 4.1](https://arxiv.org/pdf/0905.3117#page=16)

| Bulk anyons | Number | Dimension | Core $b$ fusion | Meridian $b$ eigenvalue |
|---|---:|---:|---|---:|
| $X$ | $2d$ | $1$ | swaps the two lifts | $+1$ |
| $Y$ | $c=d(d-1)/2$ | $2$ | fixes each label | $+1$ |
| $Z$ | $2d$ | $\sqrt d$ | swaps the two lifts | $-1$ |

The unrestricted torus ground-space dimension is $4d+c$. Parallel core lines multiply with the fusion multiplicities, so a fixed label contributes $+1$ to the core trace. Exactly the $c$ labels $Y$ are fixed. The meridian trace is $2d+c-2d=c$. The trace of the product is also $c$, since all fixed labels have positive meridian sign. For desired core and meridian signs $s_1,s_2$, multiply the two binary projectors $(1+s_\mu b_\mu)/2$ and take the trace. This gives

$$
g_w=\frac{4d+c+c(s_1+s_2+s_1s_2)}{4}
=\begin{cases}
d(d+1)/2 & (s_1,s_2)=(+,+),\\
d & \text{otherwise}.
\end{cases}
$$

In every nontrivial class, $d=g_w\le m_w\le d$ fixes the previously undetermined rank. Substituting these ranks into (9) completes the trace calculation.

| Spatial winding $w$ | $m_w$ | $g_w$ | Number of $W=-1$ eigenvalues | $\operatorname{Tr} W$ per grade |
|---|---:|---:|---:|---:|
| $0$ | $d^2$ | $d(d+1)/2$ | $d(d-1)/2$ | $+d$ |
| Each $w\ne0$ | $d$ | $d$ | $0$ | $+d$ |

The microscopic negative eigenvalues in the first row contribute to the physical trace with their correct signs. Their net trace with the positive eigenvalues is $+d$ even there. This establishes nonnegativity of (4) and (6) at finite volume for both indicators. In particular, $\mathrm{SU}(2)_2$, the $\mathbb Z_2$ input with $\epsilon=-1$, has trace $+2$ in each sector.

**Orders beyond finite-group twisted doubles.** The odd central objects $Z$ have underlying string a single $\sigma$, so their bulk quantum dimension is $\sqrt d$. This step matters because the microscopic string labels and the simple bulk anyons are different sets. In a finite-group twisted double $\mathcal D^\omega(G_{\!f})$, a simple anyon consists of a flux conjugacy class $[g]$ and an irreducible projective representation $\pi$ of its centralizer. Each flux in $[g]$ carries a copy of the representation space. Its quantum dimension is $|[g]|\dim\pi$, an integer even for a nontrivial cocycle. A braided equivalence preserves quantum dimensions. Hence nonsquare $d$, including $2,3,5,6$, excludes equivalence of the TY **bulk order** to every finite-group twisted double. The integrality test alone leaves square $d$ undecided. [Gelaki, Naidu and Nikshych, Sec. 4](https://arxiv.org/abs/0905.3117) · [Ostrik, Sec. 3](https://arxiv.org/abs/math/0202130)

## 6. A permutation basis and its locality

Choose a reference grade in an orbit. At that grade the bare face translations partition the allowed group assignments into orbits. Apply $\prod_{p\in G}\Pi_{p,\eta_p}$ to one ket from each orbit. If a translation stabilizer acts on the ket with a phase different from $\prod_p\eta_p(a_p)$, the character sum kills it. Otherwise the projected ket has a nonzero amplitude at the starting label, with the other amplitudes in the orbit fixed by (7). Normalizing one survivor per orbit gives an orthonormal basis of the fiber, since different orbits have disjoint support.

For a proper active set, each grade is reached from the reference by a unique subset of face flips. Transport this basis by that product of $T_p$'s. In the transported basis an active $T_p$ flips the grade with amplitude one and keeps the internal index. If all faces are active, omit a reference face $p_*$ from transport. A flip of $p_*$ has the same action on grades as the product of all other faces, and acts on the reference fiber in addition by $W$. At $w\ne0$, $W$ is the identity by the preceding count. At $w=0$, pair each minus eigenvector $u_-$ of $W$ with one plus eigenvector $u_+$. In the basis $(u_++u_-)/\sqrt2,(u_+-u_-)/\sqrt2$, $W$ exchanges the two kets. The $d$ surplus plus eigenvectors are fixed points. Thus the exceptional face acts by a permutation with $d$ fixed points and $d(d-1)/2$ transpositions. Tracing that permutation recovers (5). A simulation only needs the counts and grade flips.

There is a direct locality test for this change of basis when $d>1$. A basis ket with $x=0$, $q=\eta=1$ is already a coherent superposition of conserved $A$ currents invariant under *every* Abelian plaquette shift. Choose a nonzero $a\in A$ and a character $\lambda$ with $\lambda(a)\ne1$. On this grade let one loop operator add $a$ along a closed primitive lattice cycle, and another multiply by $\lambda$ of the oriented current through a dual cycle crossing it once. The two operators commute up to $\lambda(a)$ or its inverse, so the ket cannot be an eigenvector of both. For at least one loop operator $U$, $|\langle U\rangle|<1$. Choose two homologous parallel copies $U_1,U_2$ separated by a distance of order $L$. Their ratio acts as the identity on the ket. For shifts it is a product of face boundaries in the intervening strip. For character measurements the enclosed total divergence vanishes, so its character is one. Hence the connected correlation of $U_1^\dagger,U_2$ is $1-|\langle U\rangle|^2>0$. Both operators have extensions supported just on their respective loops in the edge product space.

A bounded-depth, bounded-range local unitary (FDLU) applied to a product ket has exactly factorized expectations for operators whose backward circuit supports are disjoint. The two separated loops have disjoint backward supports for sufficiently large $L$, contradicting the correlation just derived. Thus an FDLU on microscopic product registers cannot implement this permutation basis, even with product ancillas. If sector indices are kept as external labels, the construction is a blockwise change of coordinates. It supplies no locality-preserving automorphism of the full edge-operator algebra and asserts no universal obstruction to other sign-free representations. The $d=1$ case has no internal Abelian current to encode. In particular its trivial associator already permits microscopic permutation flips.

## 7. Measuring observables and sampling across sectors

A sample from (6) records $q,\eta,x_0$ and the ordered flips. Write $\overline f=\beta^{-1}\int_0^\beta f(x(t))\,dt$ and let $n_p$ count flips on $p$. For $\beta>0$, rescaling the times to $t_j=\beta u_j$ in (6) gives a factor $\beta^n$ and an exponent $\beta(C-\overline V)$. Taking $-\partial_\beta\log Z$ and $\beta^{-1}\partial_{J_p}\log Z$ respectively gives

$$
\langle H\rangle=\left\langle-C+\overline V-\frac n\beta\right\rangle,\qquad
\langle B_p\rangle=\left\langle\frac{\mathbf1_{p\in D}}2+
                                   \frac{n_p}{\beta J_p}\right\rangle .
\tag{10}
$$

At $J_p=0$ use a marked plaquette insertion or the one-sided derivative. Another $\beta$ derivative, including the derivative of $n/\beta$, gives the total heat capacity $C_V=\beta^2\operatorname{Var}(-C+\overline V-n/\beta)-\langle n\rangle$ in units $k_B=1$. Read $Q_v=q_v$ directly. An Abelian loop $B_p^a$ has estimator $\eta_p(a)$ on a good face and zero on a bad face. Its Hermitian combinations are measured by taking the real or imaginary part. The string density is $\langle\overline{x_e}\rangle$. Grade correlations are products of occupations at the specified edges and times. The probability that two occupied edges belong to the same loop follows by tracing their connected component when all occupied vertices have degree two.

The winding signs are $(-1)^{\sum_{e\pitchfork\gamma}x_e}$ on specified closed dual cuts $\gamma$. With grade endpoints present, deformations of the cut past an endpoint change this observable, so the cut must be specified. These estimators use the same positive partition-function measure. Correlations may have either sign, and a microscopic operator that changes the conserved labels requires its own insertion matrix elements.

### Finite-temperature updates with vertex and face defects

Within a block one can insert two flips on an active face at independent uniform times or delete an unordered pair of its $n_p$ existing flips. With equal attempt probabilities for the two directions, the insertion ratio is

$$
\frac{(\beta\Gamma_p)^2}{(n_p+1)(n_p+2)}
\exp\!\left[-\int_0^\beta (V(x')-V(x))\,dt\right] .
$$

The factorials count the forward ordered times and reverse choices of kinks. The grade changes only between the two times. The internal multiplicity is the same on both sides. To change a face character, choose a good face with $n_p=0$ and propose another character, for instance $\eta_p\leftrightarrow-\eta_p$ for Ising. Its activity can change without deleting any kinks. For a symmetric selection rule at fixed $q,x_0$, (6) gives the acceptance $\min(1,e^{\beta(C'-C)}m'/m)$. There can be no all-odd history when any face has zero kinks. A proposal giving $m'=0$ is rejected. Cache the ranks by orbit, and for Ising the local character change alters the sign prescribed on one commuting Pauli generator. Relations among generators can forbid a single change, so also propose coordinated character changes. Local updates to starting grades and vertex defects are possible wherever every retained kink still has an active face. Recompute (8) and the potential change for the proposed state. When the set of good faces changes, one simple symmetric implementation attaches a dummy uniform character to each bad face and divides (6) by $d^{N_p-|G|}$ in the enlarged space.

These updates can be made irreducible on the positive support. In the all-odd case remove one flip from each face, proposed with its reverse that inserts one independently timed flip per face. The insertion ratio is $\exp[-\Delta\int V]\,(\mathcal M'/\mathcal M)\prod_p\beta\Gamma_p/(n_p+1)$. After this move all counts are even. Successive pair removals reach an empty string without passing through a zero weight. At zero order a proposal with positive support on every nonempty fiber can change all conserved data. One exact proposal samples each microscopic edge uniformly, reads $x,q,z$, and then samples characters of $A^G$ compatible with $z$. Indeed the diagonal character-projector element at $z$ is $d^{-|G|}\sum_{a:t(a)=0}\overline{\eta(a)}L_a(z)$, where $L_a(z)$ is the phase of the product of the shifts (7) that return to $z$. This phase is a character on the translation kernel. Orthogonality makes the allowed extensions to $A^G$ equiprobable, and their linear congruences can be solved by Smith reduction. Averaging over $z$ gives proposal probability $m/(d+1)^E$. The Metropolis ratio for this refresh then contains only the change of $\exp[\beta(C-V(x_0))]$. Reversing the removal sequence produces any desired positive history in open neighborhoods of its flip times. For production runs the local character and defect moves operate at finite expansion order. Temperature exchange can carry these sectors between replicas. Visiting an empty history at low temperature is only a support argument.

### Cluster sampling for ordinary string tension

For $V=-\sum_e h_e(-1)^{x_e}$, choose a representative grade $x^*$ in a flip orbit. Set $\xi_e=(-1)^{x_e^*}$ and put a spin $s_p=\pm1$ at each face. Each flip changes only $s_p$. On an edge separating $p,p'$ this gives

$$
(-1)^{x_e}=\xi_e s_p s_{p'} .
\tag{11}
$$

If $D$ is proper, pin the spins on inactive faces to $+1$. Independence of the remaining face boundaries makes (11) one-to-one on that orbit. The spins have periodic time boundary conditions and multiplicity $m$. If all faces are active, choose one spatial seam $\xi(w)$ for each $w$. The two spin lifts related by global reversal represent the same initial grade. Individual spin histories may close periodically ($t=0$), or close up to global reversal ($t=1$), since only their bonds measure grades. By (5) and (9), the spin trace at seam $(w,t)$ carries the prefactor

$$
\frac{1}{2}\begin{cases}m_w & t=0,\\ d & t=1.\end{cases}
\qquad s_p(\beta)=(-1)^t s_p(0).
\tag{12}
$$

The factor of two removes the two starting lifts. In the Ising example the completely untwisted trace has twice the weight per spin configuration of each of the seven other choices. Missing this factor changes finite-size thermal averages.

Equation (11) permits a continuous-time cluster update. To obtain the conditional rules, expand the transverse term as $\Gamma_p X_p=\Gamma_p(I+X_p)-\Gamma_p I$, with $X_p$ the spin-flip matrix. The entries of $I+X_p$ are all one. Keep a cut at every existing spin flip, and place extra cuts at rate $\Gamma_p$ on the active worldlines. Equal spins can occur across a cut, and unequal spins require one. Likewise $h_e\xi_e s_p s_{p'}=-|h_e|+2|h_e|\mathbf1_{\xi_e s_p s_{p'}=\operatorname{sgn} h_e}$. Put bridges at rate $2|h_e|$ on satisfied bonds. Each bridge fixes the relative sign of its incident segments. Uncut segments and the time seam also impose sign relations.

Given the cuts and bridges, a connected component of consistent relations has two colorings, or one if a spin is pinned. A contradictory cycle has none. Test these relations for all four spatial seams and both time seams in the fully active block, sample a consistent seam with probability proportional to (12) times its number of colorings, and assign each free component a random sign. Discard the bridges and keep the cuts at which the recolored spin actually flips. These two conditional draws give detailed balance for the same joint weight and can change spatial winding and time parity in one sweep. For extra grade interactions one may accept this cluster proposal with $\min(1,\exp[-\Delta\int V_{\rm extra}])$. Local block moves and cluster recoloring avoid independent proposals for the whole operator string. Polynomial work per weight and per sweep supplies no general bound on the number of sweeps for an independent sample.

## 8. String condensation and comparison with earlier mappings

At the commuting fixed point the bulk order is $\mathcal Z(\mathrm{TY})$. A large positive uniform $h$ selects $x=0$. Projecting (1) there eliminates the single $\sigma$ flip and leaves $B_p=P_p/2$ to first order in $J_p$. The vertex test imposes conservation of an $A$ current and $P_p$ averages over its oriented plaquette shifts. These are the untwisted $\mathcal D(A)$ dynamics for positive vertex coupling. In Ising the large-tension phase is the toric code (TC). In the all-active zero-winding sector the interpolating grade Hamiltonian is the triangular-lattice ferromagnetic transverse-field Ising model, with exchange $h$ and transverse field $J/2$ for uniform $J$. The physical order parameter of this dual Ising model is defined up to a global spin reversal. Its even moments follow from (11).

Along this ferromagnetic line, one can establish which block contains the ground state for $K_v,J_p>0$. A proper orbit is a signed Ising model with pinned inactive spins and constant $-C$. Embed a trial vector by adding the pinned $Z$-spin states. Restoring the missing transverse fields has zero expectation on these pins. In the common $X$ basis the fields are diagonal, and a bond $Z_pZ_{p'}$ interchanges a pair of basis vectors. Taking absolute values of all trial coefficients and choosing every bond ferromagnetic can only lower this bond energy, since $\operatorname{Re}(\pm u^*v)\le |u||v|$. The same bound applies to an all-active spatial seam or a restriction to a spin-reversal parity. Thus every orbit energy is bounded below by the fully periodic Ising ground energy minus its $C$. The fully periodic ferromagnet with positive transverse fields has a unique positive ground vector in the $Z$ basis (the spin-flip graph is connected). This vector is even under global reversal. The $g_0>0$ reference vectors with $W=+1$ realize that parity, and the all-active, vertex-valid block also maximizes $C$. It therefore attains the lower bound. The other blocks retain thermal weight at finite $\beta$.

Burnell, Simon and Slingerland derived the low-energy Potts dynamics of achiral simple-current condensation. In the vertex-admissible low-energy subspace they label the surviving flux configurations relative to a chosen topological state and impose total flux neutrality. Their Eqs. (16), (25)–(32) give the order-two Ising mapping with the other excitations held gapped. This identifies the condensation mechanism and its critical degrees of freedom. The finite-$K_v$ Gibbs trace also sums vertex defects and all allowed face characters, whose entropies depend on the grade through (8). [Burnell, Simon and Slingerland, Phys. Rev. B **84**, 125434 (2011)](https://doi.org/10.1103/PhysRevB.84.125434) · [arXiv:1104.1701](https://arxiv.org/abs/1104.1701)

Schulz and Burnell followed the relative signs of plaquette processes in their projected Ising dimer description. Appendix E shows why returning the $\sigma$ pattern by even local flips gives constructive interference and extends the argument beyond the dimer limit on their line $J_e^\sigma=0$ in the absence of $\sigma$ fluxes. Their projected sector has $B_p^\psi=+1$. They also identified a product covering the torus that can change the internal topological state, and set it aside in the thermodynamic discussion. Equation (9) evaluates the finite-volume counterpart for the Hamiltonian (1). A covering process preserves the spatial homology of the $\sigma$ pattern, can act nontrivially *within* its fiber, and contributes $+d$ to its trace. Equations (6) and (8) further include sectors with arbitrary vertex defects, negative indicator, and complex odd-order recoupling phases. [Schulz and Burnell, Phys. Rev. B **94**, 165110 (2016)](https://doi.org/10.1103/PhysRevB.94.165110) · [arXiv:1510.08104, Appendix E](https://arxiv.org/pdf/1510.08104#page=21)

## 9. Numerical benchmarks

All couplings below use uniform $J=1$, $K_v=K$, and $V=-h\sum_e(-1)^{x_e}$. Exact diagonalization (ED) acts on the microscopic edge labels. The reduced calculation uses grade flips and internal multiplicities. Parentheses on Monte Carlo estimates give one statistical standard error in the last digits.

### Oriented plaquettes for $\mathbb Z_3$ and $\mathrm{SU}(2)_2$

For the first input use $\chi(a,b)=e^{2\pi iab/3}$ and $\epsilon=+1$. For the second use $\chi(a,b)=(-1)^{ab}$ and $\epsilon=-1$. The table lists the reported maximum absolute *entries* of $B_p-B_p^\dagger$, $B_p^2-B_p$ and $[B_p,B_{p'}]$ for distinct faces. These are floating-point residuals. The multiplicities of $-\sum_p B_p$ are in increasing energy order from $-N_p$ to zero in the vertex-admissible space.

| Input | Torus | Admissible / full dimension | Energy multiplicities | Hermiticity | Idempotency | Commutator |
|---|---|---:|---|---:|---:|---:|
| $\mathbb Z_3,+$ | $1\times1$ | 18 / 64 | 15, 3 | $2.20\times10^{-15}$ | $1.19\times10^{-15}$ | no pair |
| $\mathbb Z_3,+$ | $1\times2$ | 90 / 4,096 | 15, 6, 69 | $4.63\times10^{-16}$ | $2.65\times10^{-16}$ | $2.47\times10^{-16}$ |
| $\mathbb Z_2,-$ | $1\times2$ | 36 / 729 | 9, 2, 25 | $3.06\times10^{-16}$ | $1.12\times10^{-16}$ | $5.56\times10^{-17}$ |
| $\mathbb Z_2,-$ | $2\times2$ | 528 / 531,441 | 9, 4, 150, 196, 169 | $1.67\times10^{-16}$ | $5.56\times10^{-17}$ | $8.33\times10^{-17}$ |

The thin tori in the table have folded faces. Their operators were formed by refinement. Insert a vacuum link with embedding $I_0$, then project the new face $r$ with $B_r$. Only the vacuum insertion restores the new link to vacuum, hence $I_0^\dagger B_r I_0=I/\mathcal D^2$ and $\mathcal D B_r I_0$ is an isometry. Compress the other fine-face loop $B_p^s$ through it to get $\mathcal D^2 I_0^\dagger B_p^s B_r I_0$. This explains how the strip checks relate to the ordinary-hexagon kernel used in the proof. [Microscopic matrices and refinement](../code/ising_ty/microscopic.py)

Direct traces on each grade with $q=\eta=1$ give the following integers. In the table $m_w$ is also denoted $m_a$ when the two spatial winding bits are called $a=(a_x,a_y)$.

| Input | $(m_{00},\operatorname{Tr}W)$ | $(m_{10},\operatorname{Tr}W)$ | $(m_{01},\operatorname{Tr}W)$ | $(m_{11},\operatorname{Tr}W)$ | Torus ground-state degeneracy |
|---|---:|---:|---:|---:|---:|
| $\mathrm{TY}(\mathbb Z_3,\chi,+1)$ | $(9,3)$ | $(3,3)$ | $(3,3)$ | $(3,3)$ | $6+3+3+3=15$ |
| $\mathrm{SU}(2)_2$ | $(4,2)$ | $(2,2)$ | $(2,2)$ | $(2,2)$ | $3+2+2+2=9$ |

The integer check represents a fourth root of $d$ and a primitive character root in the prime field of order 1201, inverting that root for conjugate characters. It evaluates the projector and involution traces on each measured grade. The magnitudes of those integer traces are bounded by a fiber dimension below half the prime, so their residues identify them uniquely. The last column sums $(m_w+\operatorname{Tr}W)/2$ over the four spatial windings. [Microscopic results](../code/ising_ty/results/microscopic.json) · [Exact residue calculation](../code/ising_ty/verify.py)

At $(\beta,h,K)=(0.45,0.14,0.38)$ the $1\times2$ **full-space** partition functions agree to an absolute difference below $10^{-12}$ in each model.

| Input | Microscopic ED | Positive series |
|---|---:|---:|
| $\mathbb Z_3,+$ | 6149.768612484771 | 6149.7686124847705 |
| $\mathbb Z_2,-$ | 1115.5466604872076 | 1115.5466604872083 |

On the ordinary $2\times2$ $\mathrm{SU}(2)_2$ torus at the same couplings, $Z=1181811.91557876764765\ldots$. At this magnitude binary64 spacing exceeds $10^{-12}$. A diagonal similarity makes $400(-H)$ integral on each microscopic block. The exact integer traces through order 44 agree with those of the reduced Hamiltonian. Bounding the two exponential-series tails then gives $|Z_{\rm micro}-Z_{\rm reduced}|<5.08\times10^{-24}$. [Full-space calculation](../code/ising_ty/thermal.py) · [Moment certificate](../code/ising_ty/results/precision.json)

### Benchmark A. Full doubled Ising trace at finite vertex energy

With $\epsilon=+1$ the $2\times2$ torus has $3^{12}=531{,}441$ product states, of which 528 satisfy every vertex. ED includes all product states. It diagonalizes connected blocks on which a plaquette acts and sums the remaining diagonal Boltzmann weights. Independently, the SSE proposes a starting fiber with its multiplicity and a bound on the Boltzmann weight, then generates Poisson flips. Rejection enforces grade closure, corrects the bound to the time-integrated potential, and supplies the factor $d/m_w$ for odd parity. This independent-history scheme is feasible on this small torus. Each parameter point pools 4,718,592 accepted independent histories. The table uses total energy and heat capacity, the average $\langle(-1)^{x_e}\rangle$ per edge, and the average $\langle B_p\rangle$ per face.

| $(\beta,h,K)$ | Method | $\langle H\rangle$ | $\langle(-1)^{x_e}\rangle$ | $\langle B_p\rangle$ | $C_V$ |
|---|---|---:|---:|---:|---:|
| $(0.7,0.21,0.75)$ | ED | $-4.059248$ | 0.426191 | 0.0106773 | 0.885055 |
| | SSE | $-4.05814(63)$ | 0.42602(14) | 0.010724(36) | 0.88528(87) |
| $(1.4,0.11,1.4)$ | ED | $-13.236174$ | 0.253133 | 0.540919 | 9.753534 |
| | SSE | $-13.2357(10)$ | 0.25314(17) | 0.54091(18) | 9.7561(84) |
| $(2.1,0.12,1.4)$ | ED | $-14.817490$ | 0.306323 | 0.797153 | 3.903909 |
| | SSE | $-14.81703(58)$ | 0.30626(18) | 0.79708(16) | 3.9049(57) |

All 12 pooled comparisons are within $1.76$ standard errors of ED. The sign of every sampled history is exactly $+1$ by (5). At the first point the measured probability of satisfying every vertex is only 0.01855. Omitting defects there would discard most of the thermal ensemble. [Full trace, independent samples and pooled errors](../code/ising_ty/results/full_trace.json) · [Exact moment checks](../code/ising_ty/results/benchmark_moments.json)

### Benchmark B. Doubled Ising to toric code in the fully active block

The continuous-time cluster runs on $L=6,8,12,16$ impose $q_v=1$ and trivial $\eta_p$ everywhere and use $\beta J=2L$. They sample all eight spacetime twists with (12). The Binder cumulant used for the crossing analysis is conditioned on zero *spatial* winding, keeping both time twists. With $M=N_p^{-1}\sum_p s_p$ on a time slice, $U_4=1-\langle M^4\rangle/(3\langle M^2\rangle^2)$. Both powers are invariant under the global spin choice. A joint fit of $U_4$ to a quadratic function of $(h-h_c)L^{1/\nu}$ with an additive $L^{-0.83}$ correction gives $h_c$ and $\nu$. At this $h_c$, $\langle M^2\rangle_{w=0}\propto L^{-2\beta_{\rm mag}/\nu}$ gives the magnetization exponent ratio. The estimates are

$$
h_c/J=0.10482(5),\qquad \nu=0.651(14),\qquad \beta_{\rm mag}/\nu=0.516(6).
$$

The quoted uncertainties are statistical. Adjacent-size crossings drift from $0.10569(9)$ to $0.10499(5)$ in units of $J$. Fit variations indicate about $10^{-4}$ precision for $h_c/J$ across the available sizes. These results are consistent with the $(2+1)$-dimensional Ising transition. [Scaling fits and sensitivity checks](../code/ising_ty/results/scaling_analysis.json) · [transition.png](../code/ising_ty/results/transition.png)

Spatial winding measures the cost of a $\sigma$ string spanning the torus. At $L=16$, $h/J=0.12$ and $\beta J=32$, direct cluster counts gave no nonzero spatial winding in 24,576 samples. The probability was resolved by measuring free-energy differences between fixed spatial sectors at neighboring fields, retaining the time-twist weights. Anchoring their odds to the directly sampled ensemble at $h/J=0.106$ and using the rotational equivalence of the three nonzero windings gives $P(w\ne0)=1.41(17)\times10^{-11}$. This is a finite-volume sector-ratio estimate in the projected ensemble. [Sector ratios and uncertainties](../code/ising_ty/results/rare_winding.csv)
