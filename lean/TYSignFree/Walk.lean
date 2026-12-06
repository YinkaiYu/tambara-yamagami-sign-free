import TYSignFree.Algebra

namespace TY

/-- Edges carry data so parallel operator-labelled transitions remain distinct. -/
inductive Walk {V : Type u} (E : V → V → Type v) : V → V → Type (max u v) where
  | nil (x : V) : Walk E x x
  | step {x y z : V} : Walk E x y → E y z → Walk E x z

namespace Walk
variable {V : Type u} {E : V → V → Type v} {U : Type w} [CommGroupLike U]
variable {r s t : V}

def append (p : Walk E r s) : {t : V} → Walk E s t → Walk E r t
  | _, .nil _ => p
  | _, .step q e => .step (append p q) e

def reverse (rev : ∀ {x y}, E x y → E y x) : {s : V} → Walk E r s → Walk E s r
  | _, .nil _ => .nil r
  | _, .step p e => append (.step (.nil _) (rev e)) (reverse rev p)

abbrev PhaseMap (E : V → V → Type v) (U : Type w) := ∀ {x y}, E x y → U

def weight (φ : PhaseMap E U) : {s : V} → Walk E r s → U
  | _, .nil _ => 1
  | _, .step p e => φ e * weight φ p

theorem weight_append (φ : PhaseMap E U) (p : Walk E r s) (q : Walk E s t) :
    weight φ (append p q) = weight φ q * weight φ p := by
  induction q with
  | nil => simp [append, weight]
  | step q e ih => simp only [append, weight, ih, GroupLike.assoc]

theorem weight_reverse (φ : PhaseMap E U) (rev : ∀ {x y}, E x y → E y x)
    (h : ∀ {x y} (e : E x y), φ (rev e) = (φ e)⁻¹) (p : Walk E r s) :
    weight φ (reverse rev p) = (weight φ p)⁻¹ := by
  induction p with
  | nil => simp only [reverse, weight]; phase
  | step p e ih =>
    rw [reverse, weight_append, ih]
    simp only [weight, h, GroupLike.mul_one]
    phase

def rephase (θ : V → U) (φ : PhaseMap E U) : PhaseMap E U :=
  fun {x y} e => (θ y)⁻¹ * φ e * θ x

theorem weight_rephase (θ : V → U) (φ : PhaseMap E U) (p : Walk E r s) :
    weight (rephase (E := E) θ φ) p = (θ s)⁻¹ * weight φ p * θ r := by
  induction p with
  | nil => simp [weight]
  | step p e ih => simp only [weight, rephase, ih]; phase

theorem closed_rephase (θ : V → U) (φ : PhaseMap E U) (p : Walk E r r) :
    weight (rephase (E := E) θ φ) p = weight φ p := by
  rw [weight_rephase]; phase

end Walk
end TY
