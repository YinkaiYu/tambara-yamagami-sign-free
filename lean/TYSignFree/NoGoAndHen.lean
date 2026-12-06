import TYSignFree.Walk

namespace TY

/-- Proposition 1. Only homogeneity in the second slot of the pairing is needed.
The two mapped product states have unit norm. Compression is an operator equality. -/
theorem diagonalization_no_go {S : Type u} {V : Type v} [OfNat S 0] [OfNat S 1] [Mul S]
    (one_ne_zero : (1 : S) ≠ 0) (mul_one : ∀ c : S, c * 1 = c)
    (pair : V → V → S) (scale : S → V → V)
    (homogeneous : ∀ x c y, pair x (scale c y) = c * pair x y)
    (P O : V → V) (s t : V) (c : S)
    (hs : P s = s) (ht : P t = t) (ns : pair s s = 1) (nt : pair t t = 1)
    (separates_s : pair s (P (O (P s))) = 1)
    (separates_t : pair t (P (O (P t))) = 0)
    (compression : ∀ x, P (O (P x)) = scale c (P x)) : False := by
  rw [compression, homogeneous, hs, ns, mul_one] at separates_s
  rw [compression, homogeneous, ht, nt, mul_one] at separates_t
  exact one_ne_zero (separates_s.symm.trans separates_t)

namespace Walk
variable {V : Type u} {E : V → V → Type v} {U : Type w} [CommGroupLike U]

abbrev Reachable (E : V → V → Type v) (x y : V) := Nonempty (Walk E x y)

def components (rev : ∀ {x y}, E x y → E y x) : Setoid V where
  r := Reachable E
  iseqv := ⟨fun x => ⟨.nil x⟩, fun ⟨p⟩ => ⟨p.reverse rev⟩,
    fun ⟨p⟩ ⟨q⟩ => ⟨p.append q⟩⟩

theorem path_independence (φ : PhaseMap E U) (rev : ∀ {x y}, E x y → E y x)
    (hinv : ∀ {x y} (e : E x y), φ (rev e) = (φ e)⁻¹)
    (closed : ∀ x (p : Walk E x x), weight φ p = 1)
    {r x : V} (p q : Walk E r x) : weight φ p = weight φ q := by
  have h := closed r (p.append (q.reverse rev))
  rw [weight_append, weight_reverse φ rev hinv] at h
  calc
    weight φ p = weight φ q * ((weight φ q)⁻¹ * weight φ p) := by phase
    _ = weight φ q := by rw [h, GroupLike.mul_one]

/-- Hen's criterion, including disconnected graphs and parallel edges. -/
theorem hen_criterion (φ : PhaseMap E U) (rev : ∀ {x y}, E x y → E y x)
    (hinv : ∀ {x y} (e : E x y), φ (rev e) = (φ e)⁻¹) :
    (∀ x (p : Walk E x x), weight φ p = 1) ↔
    ∃ d : V → U, ∀ {x y} (e : E x y), rephase (E := E) d φ e = 1 := by
  constructor
  · intro closed
    classical
    let C := components (E := E) rev
    let cls := Quotient.mk C
    let rep (q : Quotient C) := Classical.choose (Quotient.exists_rep q)
    let root (x : V) := rep (cls x)
    have reach (x : V) : Reachable E (root x) x := Quotient.exact (Classical.choose_spec (Quotient.exists_rep (cls x)))
    let path (x : V) := Classical.choice (reach x)
    let d (x : V) := weight φ (path x)
    refine ⟨d, ?_⟩
    intro x y e
    have same : cls x = cls y := Quotient.sound (show Reachable E x y from ⟨.step (.nil x) e⟩)
    have transport {r s : V} (hrs : r = s) (p : Walk E r x) (q : Walk E s y) :
        weight φ q = φ e * weight φ p := by
      subst s
      exact path_independence φ rev hinv closed q (.step p e)
    have edge : d y = φ e * d x := transport (congrArg rep same) (path x) (path y)
    unfold rephase
    rw [edge]
    phase
  · rintro ⟨d, hd⟩ x p
    have unitPath {s t : V} (q : Walk E s t) : weight (rephase (E := E) d φ) q = 1 := by
      induction q with
      | nil => rfl
      | step q e ih => rw [weight, hd e, ih, GroupLike.mul_one]
    rw [← closed_rephase d φ p]
    exact unitPath p

end Walk
end TY
