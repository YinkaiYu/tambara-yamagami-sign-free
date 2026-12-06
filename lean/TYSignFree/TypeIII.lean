import TYSignFree.Cochains

namespace TY.Torus.TypeIII

abbrev G := Fin 2 × Fin 2 × Fin 2

private instance finiteForall (p : G → Prop) [DecidablePred p] : Decidable (∀ x, p x) :=
  decidable_of_iff (∀ i j k : Fin 2, p (i,j,k))
    ⟨fun h ⟨i,j,k⟩ => h i j k, fun h i j k => h (i,j,k)⟩

instance : GroupLike G where
  mul a b := (a.1+b.1, a.2.1+b.2.1, a.2.2+b.2.2)
  ofNat := (0,0,0)
  inv := id
  assoc := by decide
  one_mul := by decide
  mul_one := by decide
  inv_mul := by decide
  mul_inv := by decide

inductive Sign where | pos | neg deriving DecidableEq, Repr

private def times : Sign → Sign → Sign
  | .pos, t => t
  | .neg, .pos => .neg
  | .neg, .neg => .pos

instance : CommGroupLike Sign where
  mul := times
  ofNat := .pos
  inv := id
  assoc x y z := by cases x <;> cases y <;> cases z <;> rfl
  one_mul x := by cases x <;> rfl
  mul_one x := by cases x <;> rfl
  inv_mul x := by cases x <;> rfl
  mul_inv x := by cases x <;> rfl
  comm x y := by cases x <;> cases y <;> rfl

def omegaIII (g h k : G) : Sign :=
  if g.1 = 1 ∧ h.2.1 = 1 ∧ k.2.2 = 1 then .neg else .pos

theorem normalized : ∀ x y : G,
    omegaIII 1 x y = 1 ∧ omegaIII x 1 y = 1 ∧ omegaIII x y 1 = 1 := by decide

set_option maxRecDepth 8192 in
theorem cocycle : ∀ a b c d : G, differential omegaIII a b c d = 1 := by decide

def twist : Cocycle3 G Sign := ⟨omegaIII, normalized, cocycle⟩

/-- Ordinary cofactor expansion along the first row, evaluated in F₂. -/
def determinant (a b c : G) : Fin 2 :=
  a.1 * (b.2.1*c.2.2 - b.2.2*c.2.1) - a.2.1 * (b.1*c.2.2 - b.2.2*c.1)
    + a.2.2 * (b.1*c.2.1 - b.2.1*c.1)

theorem determinant_phase : ∀ a b c : G, holonomy omegaIII a b c =
    (if determinant a b c = 1 then Sign.neg else Sign.pos) := by decide

theorem basis_witness : holonomy omegaIII (1,0,0) (0,1,0) (0,0,1) = .neg := by decide

def elements : List G :=
  (List.finRange 2).flatMap fun i =>
    (List.finRange 2).flatMap fun j => (List.finRange 2).map fun k => (i,j,k)

def pairs : List (G × G) := elements.flatMap fun a => elements.map (a, ·)

def triples : List (G × G × G) := pairs.flatMap fun (a,b) => elements.map (a,b, ·)

def anomalous (p : G × G) := elements.any fun c => holonomy omegaIII p.1 p.2 c == .neg

set_option maxRecDepth 8192 in
theorem enumeration : elements.Nodup ∧ (∀ a : G, a ∈ elements) ∧
    (∀ a b : G, a*b = b*a) ∧ pairs.length = 64 ∧ triples.length = 512 := by decide

set_option maxRecDepth 8192 in
theorem negative_triples :
    triples.countP (fun (a,b,c) => holonomy omegaIII a b c == .neg) = 168 := by decide

theorem anomalous_pairs : pairs.countP anomalous = 42 := by decide

theorem regular_pairs : pairs.countP (fun p => !anomalous p) = 22 := by decide

/-- The normalized commuting-triple trace on T³ gives the twisted torus GSD. -/
def traceSum : Int := (triples.map fun (a,b,c) =>
  if holonomy omegaIII a b c = .neg then (-1 : Int) else 1).sum

set_option maxRecDepth 8192 in
theorem torus_gsd : traceSum = 176 ∧ traceSum / elements.length = 22 ∧
    (triples.length / elements.length : Nat) = 64 ∧ (22 : Nat) < 64 := by decide

end TY.Torus.TypeIII
