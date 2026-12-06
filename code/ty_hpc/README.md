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

The cyclic inputs have $d=2,3$, $\chi(a,b)=\exp(2\pi iab/d)$ and positive indicator. `--Kv` is the uniform vertex coupling. `--replicas R` uses $R$ equally spaced inverse temperatures from zero to the requested beta (default 4). A single replica runs at the target beta. Only that beta contributes measurements. At zero expansion order a global proposal draws a uniform microscopic label on each edge, reads its vertex syndrome, and samples a compatible face character. At finite order the sampler updates kink pairs, all-face parity, characters, grades and vertex tests. Bad faces carry dummy characters whose multiplicity cancels in the acceptance ratio. Adjacent-temperature exchanges include the normalized-time Jacobian $\beta^n$.

For Eq. (8), equality of the two face shifts on each even edge and cancellation of its endpoint clocks give signed modular equalities. A spanning forest propagates each variable as a signed seed. The anchored component and inconsistent sign cycles over `Z3` force the corresponding seed to zero. At most two independent seeds survive. On their kernel the phase is a character. For a free component containing $k$ failed all-even vertex tests, the zero seed contributes $(d-1)^k$. Summing the nonzero seeds gives an additional $(-1)^k c$, where $c=d-1$ for a trivial character and $c=-1$ otherwise. This yields an exact factored integer in $O(d^2 N)$ group operations, including unresolved nonzero vertex charges. Metropolis ratios use logarithms of the positive factors. `--cache-size` limits the number of cached exact sector ranks and their logarithms (default 50000, zero disables caching).

To query exact decimal ranks, run `ty_fullspace_sse --L 2 --d 3 --rank-input -` or supply an input file. Each line contains three digit strings `x eta q` in increasing microscopic index order (index zero first). Their lengths are $3L^2,L^2,2L^2$. A character digit $k$ stands for $a\mapsto\exp(2\pi i k a/d)$, with zero the trivial character. Character digits on bad faces are ignored.

Both solvers use the physical kink count $n$ after the auxiliary cuts and bridges have been discarded. With active-face set $D$, the energy estimator is
$$
E=-K_v\sum_v q_v-|D|/2-h\,\overline{\sum_e(-1)^{x_e}}-n/\beta .
$$
The projected Hamiltonian omits the vertex term. Both heat capacities use $[\beta^2\operatorname{Var}(E)-\langle n\rangle]/L^2$.

## Verification

From `code/`, run `uv run pytest tests/test_ty_hpc.py` with `OPENBLAS_NUM_THREADS=1`. The tests exhaust the signed triangle cycles, check character-resolved integer ranks, compare both slice estimators with the projected spin ED, and compare the full-space chains against microscopic Hamiltonians for both signs of tension. Projected ED checks include a six-temperature ladder at $L=3$, $h=-0.32$ for $d=2,3$, and traces with fixed temporal parity. The full $2\times2$ traces cover $3^{12}$ Ising and $4^{12}$ cyclic order-three product states. The ED comparisons use eight independent chains for each unrestricted projected parameter point.

