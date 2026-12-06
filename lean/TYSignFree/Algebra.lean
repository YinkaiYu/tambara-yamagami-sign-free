import Lean

/-! Multiplicative groups and a kernel-checked tactic for rearranging phase factors. -/
namespace TY

class GroupLike (G : Type u) extends Mul G, OfNat G 1 where
  inv : G → G
  assoc (x y z : G) : (x * y) * z = x * (y * z)
  one_mul (x : G) : 1 * x = x
  mul_one (x : G) : x * 1 = x
  inv_mul (x : G) : inv x * x = 1
  mul_inv (x : G) : x * inv x = 1

scoped postfix:max "⁻¹" => GroupLike.inv

class CommGroupLike (U : Type u) extends GroupLike U where
  comm (x y : U) : x * y = y * x

attribute [simp] GroupLike.one_mul GroupLike.mul_one GroupLike.inv_mul GroupLike.mul_inv

theorem inv_left_mul {G : Type u} [GroupLike G] (x y : G) : x⁻¹ * (x * y) = y := by
  rw [← GroupLike.assoc, GroupLike.inv_mul, GroupLike.one_mul]

instance {G : Type u} [GroupLike G] : Std.Associative (α := G) (· * ·) := ⟨GroupLike.assoc⟩
instance {U : Type u} [CommGroupLike U] : Std.Commutative (α := U) (· * ·) := ⟨CommGroupLike.comm⟩

namespace Phase
variable {U : Type u} [CommGroupLike U]

theorem left_comm (a b c : U) : a * (b * c) = b * (a * c) := by
  rw [← GroupLike.assoc, CommGroupLike.comm a b, GroupLike.assoc]

/-- A quotient represented without choosing normal forms for the individual phases. -/
def Fraction (x p n : U) : Prop := x * n = p

theorem atom (x : U) : Fraction x x 1 := GroupLike.mul_one x

theorem product {x y p n q m : U} (hx : Fraction x p n) (hy : Fraction y q m) :
    Fraction (x*y) (p*q) (n*m) := by
  unfold Fraction at *
  rw [← hx, ← hy]
  simp only [GroupLike.assoc, left_comm, CommGroupLike.comm]

theorem inverse {x p n : U} (hx : Fraction x p n) : Fraction x⁻¹ n p := by
  unfold Fraction at *
  rw [← hx, inv_left_mul]

theorem equal {x y p n q m : U} (left : Fraction x p n) (right : Fraction y q m)
    (balance : p*m = q*n) : x = y := by
  unfold Fraction at *
  rw [← left, ← right, GroupLike.assoc, GroupLike.assoc, CommGroupLike.comm m n] at balance
  have h := congrArg (· * (n*m)⁻¹) balance
  simpa only [GroupLike.assoc, GroupLike.mul_inv, GroupLike.mul_one] using h

end Phase

/-- Cross-multiply and sort both products by associativity and commutativity. -/
macro "phase" : tactic => `(tactic|
  (apply Phase.equal
   case left => repeat' first | apply Phase.product | apply Phase.inverse | exact Phase.atom _
   case right => repeat' first | apply Phase.product | apply Phase.inverse | exact Phase.atom _
   case balance => first | rfl | (simp only [GroupLike.one_mul, GroupLike.mul_one] <;> ac_rfl) | ac_rfl))

end TY
