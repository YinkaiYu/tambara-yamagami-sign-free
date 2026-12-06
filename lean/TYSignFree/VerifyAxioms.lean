import TYSignFree.TambaraYamagami
import TYSignFree.NoGoAndHen
import TYSignFree.TorusHolonomy

/-! Kernel dependency report for the complete public theorem index. -/

-- The phase algebra and paths
#print axioms TY.inv_left_mul
#print axioms TY.Phase.left_comm
#print axioms TY.Phase.atom
#print axioms TY.Phase.product
#print axioms TY.Phase.inverse
#print axioms TY.Phase.equal
#print axioms TY.Walk.weight_append
#print axioms TY.Walk.weight_reverse
#print axioms TY.Walk.weight_rephase
#print axioms TY.Walk.closed_rephase

-- Positive TY traces and the native obstruction
#print axioms TY.SSE.cycle_count
#print axioms TY.SSE.projector_trace
#print axioms TY.SSE.zero_winding_projector
#print axioms TY.SSE.nonzero_winding_projector
#print axioms TY.SSE.all_faces_trace
#print axioms TY.SSE.permutation_blocks
#print axioms TY.SSE.permutation_trace
#print axioms TY.SSE.parity_counts
#print axioms TY.SSE.selected_congr
#print axioms TY.SSE.word_by_parity
#print axioms TY.SSE.selected_even
#print axioms TY.SSE.selected_odd
#print axioms TY.SSE.connected_parity
#print axioms TY.SSE.closed_history_weights
#print axioms TY.SSE.closed_word_trace
#print axioms TY.SSE.nonsquare_no_integer_dimension
#print axioms TY.SSE.nonsquare_tqd_dimension
#print axioms TY.SSE.nonsquare_between
#print axioms TY.SSE.nonsquare_examples
#print axioms TY.SSE.native_four_step

-- Local indistinguishability and Hen's criterion
#print axioms TY.diagonalization_no_go
#print axioms TY.Walk.path_independence
#print axioms TY.Walk.hen_criterion

-- The torus character and its finite sum
#print axioms TY.Torus.commutes_mul
#print axioms TY.Torus.commutes_inv
#print axioms TY.Torus.cohomology_invariance
#print axioms TY.Torus.coboundary_closed
#print axioms TY.Torus.swap_first
#print axioms TY.Torus.swap_last
#print axioms TY.Torus.swap_outer
#print axioms TY.Torus.cyclic
#print axioms TY.Torus.alternating
#print axioms TY.Torus.slant_identity
#print axioms TY.Torus.slant_cocycle
#print axioms TY.Torus.character_one
#print axioms TY.Torus.character_mul
#print axioms TY.Torus.character_mul_first
#print axioms TY.Torus.character_mul_middle
#print axioms TY.Torus.regular_iff
#print axioms TY.Torus.shift_permutation
#print axioms TY.Torus.sum_perm
#print axioms TY.Torus.character_orthogonality
#print axioms TY.Torus.mem_pairs
#print axioms TY.Torus.pairs_nodup
#print axioms TY.Torus.mem_centralizer
#print axioms TY.Torus.mem_triples
#print axioms TY.Torus.triples_nodup
#print axioms TY.Torus.torus_trace_count
#print axioms TY.Torus.sharp_equivalence
#print axioms TY.Torus.gsd_comparison

-- Exhaustive type-III example
#print axioms TY.Torus.TypeIII.normalized
#print axioms TY.Torus.TypeIII.cocycle
#print axioms TY.Torus.TypeIII.determinant_phase
#print axioms TY.Torus.TypeIII.basis_witness
#print axioms TY.Torus.TypeIII.enumeration
#print axioms TY.Torus.TypeIII.negative_triples
#print axioms TY.Torus.TypeIII.anomalous_pairs
#print axioms TY.Torus.TypeIII.regular_pairs
#print axioms TY.Torus.TypeIII.torus_gsd
