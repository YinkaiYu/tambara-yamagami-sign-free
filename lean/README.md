# Lean verification of Tambara–Yamagami string-net traces

The all-faces trace is exactly `+d` for every positive group order, both Frobenius–Schur indicators and all four torus windings. The torus holonomy proof also covers non-Abelian finite groups. For the type-III twist of `(ℤ₂)³`, Lean evaluates the signed trace as `344 − 168 = 176`, giving a torus ground-state degeneracy (GSD) of `176 / 8 = 22`.

## Reproduce the verification

From this directory in WSL Ubuntu, with the pinned toolchain installed, run

```bash
export PATH="$HOME/.elan/bin:$PATH"
lake clean && lake build
```

From PowerShell at the repository root, the equivalent command is

```powershell
wsl -d Ubuntu bash -lc 'export PATH="$HOME/.elan/bin:$PATH"; cd lean && lake clean && lake build'
```

The package uses Lean 4.20.0 and Lake 5.0.0 with no external packages. The default target builds all proofs with warnings treated as errors. The clean build printed axiom dependencies for all 69 public theorems. Across the report the only dependencies are Lean’s standard `propext`, `Quot.sound` and `Classical.choice`. The finite type-III checks use kernel reduction through `decide` and depend only on `propext`. The saved log contains the combined standard output and standard error of `lake build`. [Audit source](TYSignFree/VerifyAxioms.lean) · [Clean build output](verification.log)

## TY projector and positive SSE

The symbols below use the winding convention `0 ↦ +1` and `1 ↦ −1`. The center classification supplies the three multiplicities `(2d, c, 2d)` and the action of the two grading lines. These data agree for both indicators. Lean expands the signed joint-projector trace from that table. The torus fiber ranks and the identification of the projector rank with the positive eigenspace of the global flip are the physical inputs to the trace calculation. [Research derivation, §§3–6](../notes/01_tambara_yamagami_positive_sse.md) · [TY proof](TYSignFree/TambaraYamagami.lean)

| Result | Lean symbol |
| --- | --- |
| Unordered pairs obey `2c + d = d²`, including `d = 1` | `TY.SSE.cycle_count` |
| Joint core and meridian projector with its four signed traces | `TY.SSE.projector_trace` |
| Zero winding gives `4g = 4d + 4c` and `2g = d(d+1)`. Each other winding gives `g = d` | `TY.SSE.zero_winding_projector`, `TY.SSE.nonzero_winding_projector` |
| Eq. (9). In every sector `g ≤ m` and the signed integer trace `2g − m = d > 0` | `TY.SSE.all_faces_trace` |
| A permutation with `d` fixed labels and `c` disjoint Boolean pairs. Each pair contributes one eigenvalue of either sign | `TY.SSE.permutation_blocks`, `TY.SSE.permutation_trace` |
| Face parity equals the flip count modulo two. A word of commuting involutions reduces to the product on the odd faces | `TY.SSE.parity_counts`, `TY.SSE.word_by_parity` |
| Vanishing boundary parity on each shared edge forces constant parity on a connected dual graph | `TY.SSE.connected_parity`, `TY.SSE.closed_history_weights` |
| Eq. (5). The ordered word has trace `m ≥ 0` for even histories and `d > 0` for odd histories | `TY.SSE.closed_word_trace` |
| A nonsquare order excludes an integer square root and a dimension of the form `classSize × repDim`. Orders 2, 3, 5 and 6 are nonsquares | `TY.SSE.nonsquare_no_integer_dimension`, `TY.SSE.nonsquare_tqd_dimension`, `TY.SSE.nonsquare_examples` |
| Diagonal phases telescope on an open walk and preserve the product on a closed walk. The native four-edge phase `χ(b,a) ≠ 1` survives every rephasing | `TY.Walk.weight_rephase`, `TY.Walk.closed_rephase`, `TY.SSE.native_four_step` |

In the ordered-word theorem, the trace functional is evaluated on a chosen grade fiber. Its value at the identity is the dimension of that fiber. Only the all-odd branch uses the spectrum of the all-faces operator. The four-step obstruction takes the four transition phases of the native plaquette minor as input. [Ordered products](TYSignFree/FlipWord.lean) · [Walk products](TYSignFree/Walk.lean)

## Local indistinguishability and Hen’s criterion

| Result | Lean symbol |
| --- | --- |
| Proposition 1. The mapped states have unit norm, lie in the projector range, and distinguish a local observable. Scalar compression then forces `1 = c = 0` | `TY.diagonalization_no_go` |
| Theorem 1. Two paths with common endpoints have the same phase when every closed walk has phase one | `TY.Walk.path_independence` |
| Theorem 1. Trivial closed phases are equivalent to one vertex rephasing that trivializes every edge | `TY.Walk.hen_criterion` |

Proposition 1 starts at the operator compression supplied by local indistinguishability and the two separating expectations supplied by a putative product-basis diagonalizer. The pairing needs scalar homogeneity in its second argument. Hen’s proof chooses one root per reachability class and proves that transport from it is path independent. An edge carries its operator label, so two parallel transitions may have different phases. [Proposition 1 and Theorem 1](../notes/02_beyond_fdlu_framework_and_boundaries.md) · [Lean proof](TYSignFree/NoGoAndHen.lean)

## Torus holonomy of a twisted quantum double

`TY.Torus.Cocycle3` packages a normalized inhomogeneous 3-cocycle. The six factors of `TY.Torus.holonomy` have the orientations of the cube triangulation. The algebraic identities apply to arbitrary Abelian phase groups. [Lemma 1 and Theorem 2](../notes/02_beyond_fdlu_framework_and_boundaries.md) · [Cochain definitions and proofs](TYSignFree/Cochains.lean)

| Result | Lean symbol |
| --- | --- |
| Lemma 1. A 2-cochain coboundary is closed and multiplying by it preserves commuting-triple holonomy | `TY.Torus.coboundary_closed`, `TY.Torus.cohomology_invariance` |
| Each transposition inverts the phase, cyclic permutations preserve it, and every repeated argument gives one | `TY.Torus.swap_first`, `TY.Torus.swap_last`, `TY.Torus.swap_outer`, `TY.Torus.cyclic`, `TY.Torus.alternating` |
| Slant-product commutator formula and the 2-cocycle equation on the centralizer | `TY.Torus.slant_identity`, `TY.Torus.slant_cocycle` |
| The phase is a character of the common centralizer and is multiplicative in each slot on its domain | `TY.Torus.character_one`, `TY.Torus.character_mul`, `TY.Torus.character_mul_first`, `TY.Torus.character_mul_middle` |
| Theorem 2. A commuting triple has unit phase exactly when its two slant factors agree | `TY.Torus.regular_iff` |
| Translation permutes a finite subgroup. A nontrivial character sums to zero | `TY.Torus.shift_permutation`, `TY.Torus.character_orthogonality` |
| The list used for the trace contains every commuting triple exactly once | `TY.Torus.mem_triples`, `TY.Torus.triples_nodup` |
| The signed sum counts triples belonging to regular pairs. It equals the number of commuting triples exactly when all phases are one | `TY.Torus.torus_trace_count`, `TY.Torus.sharp_equivalence` |
| With the twisted and untwisted torus state-sum identifications, GSD equality is equivalent to trivial holonomy. One anomalous triple implies a strict GSD decrease | `TY.Torus.gsd_comparison` |

For a commuting pair `(a,b)`, the proof of character multiplicativity lets both factors range independently over its common centralizer. Orthogonality uses cancellation by a nonzero element in the coefficient domain, in any characteristic. For the sharp comparison, `TY.Torus.PhaseEmbedding` realizes the phases faithfully in a characteristic-zero domain, so two distinct natural counts remain distinct in that domain. These hypotheses cover complex or cyclotomic coefficients. The GSD corollary takes the two state-sum formulas multiplied by the common positive group order as input. [Finite-group orthogonality](TYSignFree/Character.lean) · [Sharp equivalence and GSD](TYSignFree/TorusHolonomy.lean)

## Type-III witness

The example uses three `Fin 2` coordinates, componentwise addition and exact signs. The determinant is computed independently by the ordinary cofactor expansion over the two-element field. [Definitions and exhaustive proofs](TYSignFree/TypeIII.lean)

| Kernel check | Lean symbol |
| --- | --- |
| Normalization and the 3-cocycle equation on all 4,096 quadruples | `TY.Torus.TypeIII.normalized`, `TY.Torus.TypeIII.cocycle` |
| The phase is `(−1)^det` on all 512 triples. The three coordinate generators give a negative triple | `TY.Torus.TypeIII.determinant_phase`, `TY.Torus.TypeIII.basis_witness` |
| The enumeration covers the group, all elements commute, and there are 64 pairs and 512 triples | `TY.Torus.TypeIII.enumeration` |
| 168 negative triples, 42 anomalous pairs and 22 regular pairs | `TY.Torus.TypeIII.negative_triples`, `TY.Torus.TypeIII.anomalous_pairs`, `TY.Torus.TypeIII.regular_pairs` |
| Signed trace 176, twisted GSD 22 and untwisted GSD 64 | `TY.Torus.TypeIII.torus_gsd` |
