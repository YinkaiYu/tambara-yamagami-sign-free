import TYSignFree.Algebra

namespace TY.Torus
variable {G : Type u} [GroupLike G] {U : Type v} [CommGroupLike U]

def Commutes (a b : G) := a*b = b*a

theorem commutes_mul {a x y : G} (hx : Commutes a x) (hy : Commutes a y) :
    Commutes a (x*y) := by
  change a*(x*y) = (x*y)*a
  rw [← GroupLike.assoc, hx, GroupLike.assoc, hy, GroupLike.assoc]

theorem commutes_inv {a x : G} (h : Commutes a x) : Commutes a x⁻¹ := by
  have he : x⁻¹ * (a*x) = x⁻¹ * (x*a) := congrArg (x⁻¹ * ·) h
  rw [inv_left_mul] at he
  have := congrArg (· * x⁻¹) he
  simpa only [GroupLike.assoc, GroupLike.mul_inv, GroupLike.mul_one] using this.symm

abbrev Cochain₂ (G : Type u) (U : Type v) := G → G → U
abbrev Cochain₃ (G : Type u) (U : Type v) := G → G → G → U

def coboundary (η : Cochain₂ G U) (x y z : G) : U :=
  η y z * (η (x*y) z)⁻¹ * η x (y*z) * (η x y)⁻¹

def differential (ω : Cochain₃ G U) (a b c d : G) : U :=
  ω b c d * (ω (a*b) c d)⁻¹ * ω a (b*c) d * (ω a b (c*d))⁻¹ * ω a b c

structure Cocycle3 (G : Type u) [GroupLike G] (U : Type v) [CommGroupLike U] where
  val : Cochain₃ G U
  normalized : ∀ x y, val 1 x y = 1 ∧ val x 1 y = 1 ∧ val x y 1 = 1
  closed : ∀ a b c d, differential val a b c d = 1

def slant (ω : Cochain₃ G U) (a x y : G) : U :=
  ω a x y * ω x y a * (ω x a y)⁻¹

def holonomy (ω : Cochain₃ G U) (a b c : G) : U :=
  (ω a b c * ω b c a * ω c a b) * (ω b a c * ω a c b * ω c b a)⁻¹

omit [GroupLike G] in
theorem slant_identity (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω a b c = slant ω a b c * (slant ω a c b)⁻¹ := by
  unfold holonomy slant
  phase

omit [GroupLike G] in
theorem swap_first (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω b a c = (holonomy ω a b c)⁻¹ := by unfold holonomy; phase

omit [GroupLike G] in
theorem swap_last (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω a c b = (holonomy ω a b c)⁻¹ := by unfold holonomy; phase

omit [GroupLike G] in
theorem swap_outer (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω c b a = (holonomy ω a b c)⁻¹ := by unfold holonomy; phase

omit [GroupLike G] in
theorem cyclic (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω a b c = holonomy ω b c a := by unfold holonomy; phase

omit [GroupLike G] in
theorem alternating (ω : Cochain₃ G U) (a c : G) : holonomy ω a a c = 1 ∧
    holonomy ω a c a = 1 ∧ holonomy ω c a a = 1 := by
  unfold holonomy
  exact ⟨by phase, by phase, by phase⟩

theorem cohomology_invariance (ω : Cochain₃ G U) (η : Cochain₂ G U) {a b c : G}
    (hab : Commutes a b) (hac : Commutes a c) (hbc : Commutes b c) :
    holonomy (fun x y z => ω x y z * coboundary η x y z) a b c = holonomy ω a b c := by
  unfold Commutes at hab hac hbc
  unfold holonomy coboundary
  simp only [hab, hac, hbc]
  phase

theorem coboundary_closed (η : Cochain₂ G U) (a b c d : G) :
    differential (coboundary η) a b c d = 1 := by
  unfold differential coboundary
  simp only [GroupLike.assoc]
  phase

/-- Insert a in the four possible positions of the 3-cocycle equation.
Only a has to commute with the three arguments. -/
theorem slant_cocycle (ω : Cocycle3 G U) {a x y z : G}
    (hx : Commutes a x) (hy : Commutes a y) (hz : Commutes a z) :
    coboundary (slant ω.val a) x y z = 1 := by
  unfold Commutes at hx hy hz
  calc
    coboundary (slant ω.val a) x y z = (differential ω.val a x y z)⁻¹ * differential ω.val x a y z *
        (differential ω.val x y a z)⁻¹ * differential ω.val x y z a := by
      unfold coboundary slant differential
      simp only [hx, hy, hz]
      phase
    _ = 1 := by simp only [ω.closed]; phase

/-- The temporal holonomies x and y may fail to commute with each other. -/
theorem character_mul (ω : Cocycle3 G U) {a b x y : G} (hab : Commutes a b)
    (hax : Commutes a x) (hbx : Commutes b x) (hay : Commutes a y) (hby : Commutes b y) :
    holonomy ω.val a b (x*y) = holonomy ω.val a b x * holonomy ω.val a b y := by
  let β := slant ω.val a
  have h : (holonomy ω.val a b (x*y)) * (holonomy ω.val a b x * holonomy ω.val a b y)⁻¹ = 1 := by
    calc
      _ = coboundary β b x y * (coboundary β x b y)⁻¹ * coboundary β x y b := by
        unfold Commutes at hbx hby
        simp only [slant_identity, coboundary, β, hbx, hby]
        phase
      _ = 1 := by
        rw [slant_cocycle ω hab hax hay, slant_cocycle ω hax hab hay, slant_cocycle ω hax hay hab]
        phase
  calc
    _ = (holonomy ω.val a b (x*y) * (holonomy ω.val a b x * holonomy ω.val a b y)⁻¹)
        * (holonomy ω.val a b x * holonomy ω.val a b y) := by phase
    _ = _ := by rw [h, GroupLike.one_mul]

theorem character_one (ω : Cocycle3 G U) (a b : G) : holonomy ω.val a b 1 = 1 := by
  unfold holonomy
  have norm := ω.normalized
  simp only [(norm a b).1, (norm a b).2.1, (norm a b).2.2,
    (norm b a).1, (norm b a).2.1, (norm b a).2.2]
  phase

theorem character_mul_first (ω : Cocycle3 G U) {x y b c : G} (hbc : Commutes b c)
    (hbx : Commutes b x) (hcx : Commutes c x) (hby : Commutes b y) (hcy : Commutes c y) :
    holonomy ω.val (x*y) b c = holonomy ω.val x b c * holonomy ω.val y b c := by
  rw [cyclic ω.val (x*y) b c, cyclic ω.val x b c, cyclic ω.val y b c]
  exact character_mul ω hbc hbx hcx hby hcy

theorem character_mul_middle (ω : Cocycle3 G U) {a x y c : G} (hca : Commutes c a)
    (hcx : Commutes c x) (hax : Commutes a x) (hcy : Commutes c y) (hay : Commutes a y) :
    holonomy ω.val a (x*y) c = holonomy ω.val a x c * holonomy ω.val a y c := by
  rw [← cyclic ω.val c a (x*y), ← cyclic ω.val c a x, ← cyclic ω.val c a y]
  exact character_mul ω hca hcx hax hcy hay

omit [GroupLike G] in
theorem regular_iff (ω : Cochain₃ G U) (a b c : G) :
    holonomy ω a b c = 1 ↔ slant ω a b c = slant ω a c b := by
  rw [slant_identity]
  constructor
  · intro h
    calc
      _ = (slant ω a b c * (slant ω a c b)⁻¹) * slant ω a c b := by phase
      _ = _ := by rw [h, GroupLike.one_mul]
  · intro h; rw [h, GroupLike.mul_inv]

end TY.Torus
