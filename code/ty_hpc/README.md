# Continuous-time Tambara–Yamagami samplers

Build both standalone executables from this directory with `python build.py`. The build uses `g++ -O3 -std=c++17`, accepts `--cxx` or the `CXX` environment variable, and appends `.exe` on Windows. Both solvers use $J=1$ and normalized imaginary time $0\le u<1$.

```sh
./ty_projected_sse --L 6 --d 3 --beta 8 --h -0.45 --therm 2000 --sweeps 32768 --bins 64 --seed 19 --dump-clock clock.csv --out projected.json
./ty_fullspace_sse --L 2 --d 3 --beta 1.4 --Kv 0.75 --h -0.21 --replicas 4 --therm 4096 --sweeps 131072 --bins 64 --seed 19 --out full.json
```

Both accept `--L` (at least 2), `--d`, `--beta`, `--h`, `--therm`, `--sweeps`, `--bins`, `--seed` and `--out`. The default output is JSON on stdout. Each observable has a companion `_se` field from deleting consecutive measurement bins. `--sweeps` counts measurements after thermalization. Bin lengths differ by at most one. A conditional estimate with zero denominator is JSON `null`. A delete-bin denominator of zero likewise makes its error `null`.

## Projected ensemble

Here every vertex passes and every face character is trivial. Any integer group order $d\ge2$ supplies the appropriate trace multiplicities. The triangular bonds, winding bits and indexing follow `ising_ty/cluster.cpp`. `--fixed-space 0|1|2|3` fixes the spatial winding. Winding 1 means $(w_x,w_y)=(1,0)$. Independently, `--fixed-time 0|1` fixes the temporal boundary to periodic or antiperiodic. Both default to unrestricted (`-1`). For example, `--fixed-space 0 --fixed-time 0` samples the ordinary periodic spin trace in zero spatial winding.

For $h<0$ and $3\mid L$, the initial slice has spin $+1$ on the $x-y=0\pmod 3$ sublattice and $-1$ on the other two. Other sizes start from a checkerboard and undergo one ordered sweep of strictly energy-lowering single-spin flips using the initial spatial seam. For $h\ge0$ the spins start aligned. An antiperiodic start includes one physical kink per site at $u_i=(i+1/2)/L^2$.

On an up-triangle let $n_s$ count satisfied AFM bonds. Flat spatial seams imply $n_s=0$ or 2. Over duration $\Delta$, the interaction weight is
$$
e^{-3K\Delta}\left[1+\tfrac12(e^{4K\Delta}-1)n_s\right].
$$
The first term leaves the segments free. Either satisfied bond can carry the second term, imposing one opposite-spin constraint. Up-triangles partition the bonds. The graph tests spatial and temporal seam bits together with an always-set fourth bit for that opposite-spin constraint.

Each sweep also makes a heat-bath draw immediately after placing the transverse cuts. When every worldline has a cut, reversing the last segment on every line switches the time boundary. Each cut has unit matrix element for either pair of spins, so the eight image weights depend only on the integrated bond action and the trace factor of Eq. (12). If a line has no cut, its time boundary is fixed. The heat bath and cluster recoloring both respect the requested sector restrictions. The solver averages the seam indicators over the heat-bath probabilities. Spin moments use the measured zero-spatial-winding histories.

`--slice average` (default) integrates each instantaneous moment over the trajectory. `--slice initial` measures the same moments at $u=0$. For $3\mid L$, the complex order parameter uses $(x-y)\bmod3$. An exactly zero complex magnetization contributes zero to the angular harmonic, corresponding to a uniform angular average at the origin. `--dump-clock PATH` saves one **initial-slice** complex magnetization per measured $w=0$ history, with columns `sweep,w,t,Re_mK,Im_mK`. Clock observables require a commensurate lattice. The clock Binder denominator is $2\langle |m_K|^2\rangle^2$, and the FM denominator is $3\langle M^2\rangle^2$.

### Parallel tempering in inverse temperature

`--pt-replicas R` runs $R$ replicas sequentially on one core (default 1). For $R>1$, the geometric ladder runs from a positive `--pt-beta-min` (default 1.2) to an equal or larger `--beta`, inclusive. Each sweep advances every replica once. The sampler measures the target immediately after its cluster update, then proposes exchanges first on even and then on odd links. The clock dump and both seam estimators refer to that same target update.

Write $Z_e(u)=\xi_e(w)s_i(u)s_j(u)$ and $\bar E=-h\int_0^1\sum_e Z_e(u)\,du$. Starting with the signed bond sum at $u=0$, a kink at $u$ adds $-2(1-u)\sum_{e\ni i} Z_e(u^-)$ to the integral. Updating six bonds per kink gives $O(L^2+n)$ work for $n$ sorted physical kinks. At fixed history the temperature dependence is $\beta^n\exp[\beta(\Gamma L^2-\bar E)]$. Exchanging histories $a,b$ leaves the product of their trace multiplicities, the transverse matrix elements $\Gamma^{n_a+n_b}$ and the constant shift unchanged. The log of the exchanged weight divided by the original weight is

$$
\begin{aligned}
\log\frac{W_{\rm exchanged}}{W_{\rm original}}
 &= (n_b-n_a)\log(\beta_a/\beta_b)
    -\beta_a\bar E_b-\beta_b\bar E_a+\beta_a\bar E_a+\beta_b\bar E_b \\
 &= (n_b-n_a)\log(\beta_a/\beta_b)+(\beta_a-\beta_b)(\bar E_a-\bar E_b).
\end{aligned}
$$

For $R>1$, `pt_swap_rate` is the accepted fraction across all links during measurement. Fields such as `pt_swap_rate_0_1` give each link's fraction. `sampled_P_w00` and `sampled_P_t1_given_w0` use the actual cold-sector visits. A small positive heat-bath probability can coexist with zero visits in a finite run. Check the cold links and these visit fractions when assessing mixing. At the hot endpoint a temporal switch still requires a cut on every worldline. On the first sweep from an empty kink list, independent Poisson cuts give this event probability $(1-e^{-\beta\Gamma})^{L^2}$, about $1.69\times10^{-50}$ at $\beta=1.2$, $L=12$.

For example, at $L=12$, $d=2$, $h=-0.32$, a 12-replica ladder from 1.2 to 24 accepted 524 of 45,056 exchanges in 4,096 measurements after 1,000 thermalization sweeps (seed 1). The five coldest links accepted zero exchanges and the target stayed in $(w,t)=(0,0)$. With 64 replicas and the same sweep budget, the target visited $w\ne0$ in 354 measurements. Both runs recorded zero target visits to $(w,t)=(0,1)$. Temporal-sector equilibration at these parameters remains unverified.

## Full product space

The cyclic inputs have $d=2,3$, $\chi(a,b)=\exp(2\pi iab/d)$ and positive indicator. `--Kv` is the uniform vertex coupling. With `--replicas R` (default 4) and `--pt-power s` (default 1), the ladder is $\beta_r=\beta[r/(R-1)]^s$ for $R>1$. A single replica runs at the target beta. Only the target contributes physical measurements. The output includes the ladder in `pt_betas` and the measurement-period acceptance on each link in fields such as `pt_swap_rate_0_1`. A power above one places more replicas near zero. `--init alternating` starts even-indexed replicas from random microscopic labels and odd-indexed replicas from $x=0$, $q=1$, $\eta=0$. `--init random` and `--init valid` apply the respective start to all replicas. At $\beta_0=0$ each local sweep draws an independent infinite-temperature history.

### Full-space updates and detailed balance

Let $G$ contain the faces whose six vertices pass, $B=L^2-|G|$, and $D=\{p\in G:\eta_p=0\}$. A history has $n_p$ kinks on face $p$, $n=\sum_p n_p$, and diagonal contribution $A=K_v\sum_v q_v+|D|/2+h\,\overline{\sum_e(-1)^{x_e}}$. In ordered, normalized times its weight is
$$
 W_\beta=(\beta\Gamma)^n e^{\beta A}\,T\,d^{-B}.
$$
Here $T$ is the initial fiber rank for even face parities, and $T=d$ for all-odd parities, which require every face to be active. Summing the $d^B$ assignments on bad faces recovers the physical weight. A sector proposal that leaves the kinks fixed uses the Metropolis ratio $e^{\beta(A'-A)}(T'/T)d^{B-B'}$. Zero-rank proposals and histories with a kink on an inactive face have zero weight. At fixed sector, every dummy digit is independently uniform.

* The joint edge move picks an edge $e=(u,v)$ uniformly and checks that every face incident on $u$ or $v$ is kink-free. This involves four distinct faces at $L=4$. It chooses one of the seven nonzero XOR masks on $(x_e,q_u,q_v)$ uniformly. The mask that flips all three can move a single endpoint or create or heal a pair. The exact rank checks the vertex fusion rules, including charge failures when all three incident grades are zero.
* The two-edge move chooses a vertex and two of its three incident edges uniformly, flips both grades, and toggles the two outer vertex bits. The faces incident on the two outer vertices must be kink-free. The plaquette move flips all six rim grades at fixed $q$ when the chosen face and its distinct rim neighbors are kink-free. Each choice is its own inverse, and all these guards use counts preserved by the proposal.
* In the all-valid sector, a uniformly chosen row or column of the torus also offers a closed zigzag of $2L$ edges. Flipping it at every time slice changes one spatial winding. The active faces and the kink sequence stay fixed. Replaying the kinks from the new initial grade gives the new integrated field and the sector ratio above includes its trace.
* When inserting or removing a kink pair on an active face, either arc between the selected times is chosen with probability $1/2$. The arc crossing the time origin also flips the initial rim. An active face flip maps the two fibers bijectively. The arc probabilities cancel. Two uniform insertion times have density 2 on the ordered triangle, and removing that pair has probability $2/[(n_p+2)(n_p+1)]$. The resulting insertion ratio is $(\beta\Gamma)^2 e^{\beta(A'-A)}/[(n_p+2)(n_p+1)]$.
* A temporal-parity switch requires every face to be active. On each face, with $\lambda=\beta\Gamma$, the proposal inserts a kink with density $\lambda/(\lambda+n_p)$, or removes each existing kink with probability $1/(\lambda+n_p)$. For a birth the CT weight supplies $\lambda$, and for a death it supplies $1/\lambda$. Multiplying by the reverse-to-forward proposal density gives $(\lambda+n_p)/(\lambda+n'_p)$ in either case. The product over faces times $e^{\beta(A'-A)}T'/T$ is the Metropolis ratio.

At zero expansion order, a global proposal draws independent uniform microscopic edge labels and samples a compatible face character. Its proposal weight is proportional to $T d^{-B}$, leaving $e^{\beta(A'-A)}$ in the acceptance ratio. Any positive-weight even history can remove its kinks in pairs. An odd history can first remove one kink from every face. The zero-order draw can reach every positive-rank sector, and the reverse moves can generate its allowed histories. This gives irreducibility at finite beta.

Adjacent-replica exchanges include the normalized-time Jacobian $\beta^n$. An exchange into $\beta=0$ requires an empty kink list. Each sweep chooses with equal probability the complete forward update order or its reverse, including the order of the exchanges. Since each kernel satisfies detailed balance, the reversed product is the adjoint of the forward product, and their equal mixture is reversible.

For Eq. (8), equality of the two face shifts on each even edge and cancellation of its endpoint clocks give signed modular equalities. A spanning forest propagates each variable as a signed seed. The anchored component and inconsistent sign cycles over `Z3` force the corresponding seed to zero. At most two independent seeds survive. On their kernel the phase is a character. For a free component containing $k$ failed all-even vertex tests, the zero seed contributes $(d-1)^k$. Summing the nonzero seeds gives an additional $(-1)^k c$, where $c=d-1$ for a trivial character and $c=-1$ otherwise. This yields an exact factored integer in $O(d^2 N)$ group operations, including unresolved nonzero vertex charges. Metropolis ratios use logarithms of the positive factors. `--cache-size` limits the number of cached exact sector ranks and their logarithms (default 50000, zero disables caching).

To query exact decimal ranks, run `ty_fullspace_sse --L 2 --d 3 --rank-input -` or supply an input file. Each line contains three digit strings `x eta q` in increasing microscopic index order (index zero first). Their lengths are $3L^2,L^2,2L^2$. A character digit $k$ stands for $a\mapsto\exp(2\pi i k a/d)$, with zero the trivial character. Character digits on bad faces are ignored.

Both solvers use the physical kink count $n$ after the auxiliary cuts and bridges have been discarded. With active-face set $D$, the energy estimator is
$$
E=-K_v\sum_v q_v-|D|/2-h\,\overline{\sum_e(-1)^{x_e}}-n/\beta .
$$
The projected Hamiltonian omits the vertex term. Both heat capacities use $[\beta^2\operatorname{Var}(E)-\langle n\rangle]/L^2$.

## Verification

From `code/`, run `uv run pytest tests/test_ty_hpc.py` with `OPENBLAS_NUM_THREADS=1`. The tests exhaust the signed triangle cycles, check character-resolved integer ranks, compare both slice estimators with the projected spin ED, and compare the full-space chains against microscopic Hamiltonians for both signs of tension. Projected ED checks include a six-temperature ladder at $L=3$, $h=-0.32$ for $d=2,3$, and traces with fixed temporal parity. The full $2\times2$ traces cover $3^{12}$ Ising and $4^{12}$ cyclic order-three product states. The ED comparisons use eight independent chains for each unrestricted projected parameter point.

### Full-space defect mixing on the $4\times4$ torus

The six runs below used $d=2$, 24 linearly spaced inverse temperatures, 16,384 thermalization sweeps, and 65,536 measurement sweeps. All replicas started from random microscopic labels for seed 11 and from the all-valid zero grade for seed 29. Each uncertainty is a delete-bin standard error from 64 consecutive bins of 1,024 sweeps. The signed difference is $z=(m_{11}-m_{29})/\sqrt{s_{11}^2+s_{29}^2}$. The last parameter point recorded 13 and 16 target measurements with at least one vertex defect, respectively.

| $K_v$ | $h$ | $\beta$ | Observable | Seed 11 | Seed 29 | $z$ |
|---:|---:|---:|---|---:|---:|---:|
| 3.0 | +0.12 | 2 | `E_per_face` | -6.778900 ± 0.000828 | -6.781713 ± 0.001242 | 1.884 |
| 3.0 | +0.12 | 2 | `Cv_per_face` | 0.836504 ± 0.009025 | 0.855243 ± 0.011780 | -1.263 |
| 3.0 | +0.12 | 2 | `Qv_mean` | 0.99993181 ± 0.00000709 | 0.99992704 ± 0.00000786 | 0.451 |
| 3.0 | +0.12 | 2 | `p_all_valid` | 0.99786377 ± 0.00022167 | 0.99772644 ± 0.00024127 | 0.419 |
| 3.0 | +0.12 | 2 | `Bp_mean` | 0.672536 ± 0.000985 | 0.674855 ± 0.001280 | -1.436 |
| 3.0 | +0.12 | 2 | `sign_x_mean` | 0.296592 ± 0.001666 | 0.298044 ± 0.001832 | -0.586 |
| 0.6 | -0.30 | 3.333 | `E_per_face` | -2.206276 ± 0.001561 | -2.208377 ± 0.001566 | 0.951 |
| 0.6 | -0.30 | 3.333 | `Cv_per_face` | 1.042543 ± 0.019808 | 0.992668 ± 0.016713 | 1.924 |
| 0.6 | -0.30 | 3.333 | `Qv_mean` | 0.99986982 ± 0.00001657 | 0.99988317 ± 0.00001444 | -0.607 |
| 0.6 | -0.30 | 3.333 | `p_all_valid` | 0.99778748 ± 0.00027959 | 0.99810791 ± 0.00022798 | -0.888 |
| 0.6 | -0.30 | 3.333 | `Bp_mean` | 0.817185 ± 0.001944 | 0.819524 ± 0.001911 | -0.858 |
| 0.6 | -0.30 | 3.333 | `sign_x_mean` | -0.210274 ± 0.000562 | -0.209993 ± 0.000495 | -0.376 |
| 1.6 | +0.12 | 3.333 | `E_per_face` | -4.161741 ± 0.001164 | -4.163812 ± 0.001142 | 1.270 |
| 1.6 | +0.12 | 3.333 | `Cv_per_face` | 0.895042 ± 0.015194 | 0.900703 ± 0.015961 | -0.257 |
| 1.6 | +0.12 | 3.333 | `Qv_mean` | 0.99999380 ± 0.00000247 | 0.99999237 ± 0.00000204 | 0.447 |
| 1.6 | +0.12 | 3.333 | `p_all_valid` | 0.99980164 ± 0.00007896 | 0.99975586 ± 0.00006525 | 0.447 |
| 1.6 | +0.12 | 3.333 | `Bp_mean` | 0.824916 ± 0.001681 | 0.829221 ± 0.001626 | -1.841 |
| 1.6 | +0.12 | 3.333 | `sign_x_mean` | 0.380125 ± 0.002118 | 0.373932 ± 0.002215 | 2.020 |

The full-space ED tests at $L=2$ use the same update kernels. The largest absolute discrepancy across their ten observables and both signs of tension was 1.648 standard errors for $d=2$ and 1.971 for $d=3$. To reproduce one of the larger runs from the build directory, use

```sh
./ty_fullspace_sse --L 4 --d 2 --Kv 0.6 --h -0.30 --beta 3.333 --replicas 24 --pt-power 1 --therm 16384 --sweeps 65536 --bins 64 --seed 11 --init random
```

At $K_v=3$ we also measured the weakest of all 23 exchange links for two ladder powers (seed 17, all-valid start, 2,048 thermalization and 8,192 measurement sweeps). For $h=+0.12$, $\beta=2$, raising the power from 1 to 1.5 increased the minimum acceptance from 58.37% to 60.05%. For $h=-0.30$, $\beta=3.333$, it increased from 30.21% to 44.27%.

At the negative-field point, an additional linear-ladder run from random microscopic labels (seed 11, same sweep budget) recorded all vertices valid in all 8,192 target measurements. This establishes access from a defect-rich start. The defect probability at that coupling is unresolved at this sample size.

The target diagnostics `kinks_per_face`, `p_face_no_kinks`, and `p_edge_neighborhood_no_kinks` measure $\langle n\rangle/L^2$, the fraction of faces with no kinks, and the fraction of edges on which the joint move passes its kink guard. The last fraction includes proposals that the subsequent rank or Metropolis test may reject.

The following wall times include thermalization and measurement on a Ryzen 5 9600X with the two seeds running concurrently. Each pair of numbers lists seed 11 first.

| $K_v,h,\beta$ | Wall time (s) | Kinks per face | Fraction of kink-free faces | Fraction of kink-free edge neighborhoods |
|---|---:|---:|---:|---:|
| $3,+0.12,2$ | 151.931 / 156.122 | 0.54404 / 0.54656 | 0.74799 / 0.74627 | 0.31676 / 0.31458 |
| $0.6,-0.30,3.333$ | 109.502 / 109.593 | 1.17308 / 1.17604 | 0.50034 / 0.49869 | 0.07287 / 0.07219 |
| $1.6,+0.12,3.333$ | 132.726 / 132.976 | 1.19559 / 1.20749 | 0.49028 / 0.48592 | 0.07741 / 0.07566 |

At $\beta=1$, short seed-11 runs with the same couplings and fields as the latter two rows gave kink-free edge neighborhoods on 98.16% and 91.91% of edges, respectively (2,048 thermalization and 8,192 measurement sweeps). The distribution of kink counts depends on the active faces, temporal parity, and field. These measurements include all three effects.

