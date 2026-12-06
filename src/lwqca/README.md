# `src/lwqca/` — Modular Physics Library Architecture

This package provides clean, typed, unit-tested building blocks shared across all numerical experiments and analytical verifications.

## Planned Submodules (Built Incrementally via Tracks T2–T6)

- `lwqca.lattices` — Periodic honeycomb, triangular, and 3D cubic torus geometry with deterministic vertex/edge/plaquette indexing and explicit orientation conventions.
- `lwqca.categories` — Unitary Fusion Category (UFC) data containers ($N_{ab}^c$, quantum dimensions $d_a$, unitary $F$-symbols, pentagon-equation self-checker) and finite-group 3-cocycle data ($\mathbb{Z}_2$, $S_3$, $\mathrm{Rep}(S_3)$, $\mathrm{Ising}$, $\mathrm{Fib}$).
- `lwqca.models` — Sparse/dense exact Hamiltonian builders ($A_v$, $B_p$, perturbations) on full $\mathcal{H}_{\text{full}}$ and constrained string-net $\mathcal{H}_{A_v=1}$ subspaces.
- `lwqca.diagnostics` — Stoquasticity checkers, **Hen geometric-phase / shortest negative SSE cycle finder**, exact average sign $\langle \text{sign} \rangle_{\text{abs}}$, and modular/degeneracy spectrum checks.
- `lwqca.qca` — Explicit computable transformations: Shackleton diagonal gauged-SPT phases, Morita / non-Abelian Fourier intertwiners (Track T3), 2D bosonization maps (Track T4), and 3D Clifford QCA tableau conjugation (Track T5).
- `lwqca.sse` — Sign-problem-free Stochastic Series Expansion samplers, loop/cluster updates, jackknife/binning error analysis, and ED cross-check hooks.

## Engineering Rules
1. Every $F$-symbol or cocycle table must include an automated **pentagon / cocycle consistency test** in `tests/`.
2. Never hard-code paths or seeds inside library code; pass explicit `np.random.Generator` / `SeedSequence` objects from `experiments/`.
3. Keep matrix-building functions pure and reusable across `tests/` and `experiments/`.
