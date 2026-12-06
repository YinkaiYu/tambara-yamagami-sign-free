import TYSignFree.Algebra

namespace TY.Torus
open Lean.Grind

/-- A finite subgroup enumerated once. The carrier can be a proper subgroup of G. -/
structure FiniteSubgroup (G : Type u) [GroupLike G] where
  elems : List G
  nodup : elems.Nodup
  identity : 1 ∈ elems
  product : ∀ {x y}, x ∈ elems → y ∈ elems → x*y ∈ elems
  inverse : ∀ {x}, x ∈ elems → x⁻¹ ∈ elems

private theorem count_nodup {G : Type u} [DecidableEq G] (x : G) (l : List G)
    (h : l.Nodup) : l.count x = if x ∈ l then 1 else 0 := by
  induction l with
  | nil => simp
  | cons a l ih =>
    obtain ⟨ha, ht⟩ := List.nodup_cons.mp h
    by_cases eq : a = x
    · subst a; simp [List.count_eq_zero_of_not_mem ha]
    · simp [List.count_cons, beq_iff_eq, eq, Ne.symm eq, ih ht]

theorem shift_permutation {G : Type u} [GroupLike G] (H : FiniteSubgroup G)
    {t : G} (ht : t ∈ H.elems) : (H.elems.map (t * ·)).Perm H.elems := by
  classical
  have nodup : (H.elems.map (t * ·)).Nodup :=
    H.nodup.map _ fun x y h eq => h (by simpa only [inv_left_mul] using congrArg (t⁻¹ * ·) eq)
  apply List.perm_iff_count.mpr
  intro x
  have mem : x ∈ H.elems.map (t * ·) ↔ x ∈ H.elems := by
    constructor
    · intro h; obtain ⟨y,hy,rfl⟩ := List.mem_map.mp h
      exact H.product ht hy
    · intro h
      exact List.mem_map.mpr ⟨t⁻¹*x, H.product (H.inverse ht) h,
        by rw [← GroupLike.assoc, GroupLike.mul_inv, GroupLike.one_mul]⟩
  rw [count_nodup _ _ nodup, count_nodup _ _ H.nodup]
  simp only [mem]

/-- A sum indexed by a list, with the ordinary addition in the coefficient ring. -/
def sumOver {R : Type v} [CommRing R] (f : α → R) : List α → R
  | [] => 0
  | x :: xs => f x + sumOver f xs

theorem sum_perm {R : Type v} [CommRing R] (f : α → R) {xs ys : List α}
    (perm : xs.Perm ys) : sumOver f xs = sumOver f ys := by
  induction perm with
  | nil => rfl
  | cons _ _ ih => simp only [sumOver, ih]
  | swap => exact CommRing.add_left_comm .. 
  | trans _ _ ih₁ ih₂ => exact ih₁.trans ih₂

/-- Orthogonality works in every characteristic. The cancellation hypothesis is
multiplicative cancellation by a nonzero element of the coefficient domain. -/
theorem character_orthogonality {G : Type u} [GroupLike G] {R : Type v} [CommRing R]
    (cancel : ∀ a b s : R, s ≠ 0 → a*s = b*s → a = b)
    (H : FiniteSubgroup G) (χ : G → R)
    (hom : ∀ x ∈ H.elems, ∀ y ∈ H.elems, χ (x*y) = χ x * χ y)
    (nontrivial : ∃ t ∈ H.elems, χ t ≠ 1) : sumOver χ H.elems = 0 := by
  obtain ⟨t,ht,hχ⟩ := nontrivial
  have factor (l : List G) (mem : ∀ x ∈ l, x ∈ H.elems) :
      sumOver χ (l.map (t * ·)) = χ t * sumOver χ l := by
    induction l with
    | nil => simp [sumOver, CommRing.mul_zero]
    | cons a l ih =>
      simp only [List.map_cons, sumOver, CommRing.left_distrib, hom t ht a (mem a (by simp))]
      rw [ih (fun x hx => mem x (by simp [hx]))]
  have h := (factor H.elems (fun _ h => h)).symm.trans (sum_perm χ (shift_permutation H ht))
  by_cases zero : sumOver χ H.elems = 0
  · exact zero
  · exact False.elim (hχ (cancel _ _ _ zero (h.trans (CommRing.one_mul _).symm)))

end TY.Torus
