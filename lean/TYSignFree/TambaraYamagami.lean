import TYSignFree.Walk
import TYSignFree.FlipWord

namespace TY
namespace SSE

abbrev Winding := Fin 2 × Fin 2

inductive Indicator where | plus | minus

def twoCycles (d : Nat) := d * (d - 1) / 2

/-- The X, Y, Z multiplicities in the center classification, for either indicator. -/
def centerCounts (_ : Indicator) (d : Nat) := (2*d, twoCycles d, 2*d)

def sign (i : Fin 2) : Int := if i = 0 then 1 else -1

/-- Four times the joint projector trace, with its signed meridian and core traces. -/
def projectorNumerator (ε : Indicator) (d : Nat) (w : Winding) : Int :=
  let (x,y,z) := centerCounts ε d
  (x + y + z : Int) + sign w.1 * y + sign w.2 * ((x : Int) + y - z)
    + (sign w.1 * sign w.2) * y

def plusRank (d : Nat) (w : Winding) := if w = (0,0) then d + twoCycles d else d
def fiberRank (d : Nat) (w : Winding) := if w = (0,0) then d*d else d

theorem cycle_count (d : Nat) : 2 * twoCycles d + d = d*d := by
  unfold twoCycles
  induction d with
  | zero => decide
  | succ n ih =>
    simp only [Nat.succ_sub_one, Nat.succ_mul, Nat.mul_succ]
    omega

theorem projector_trace (ε : Indicator) (d : Nat) (w : Winding) :
    projectorNumerator ε d w = 4 * (plusRank d w : Int) := by
  rcases w with ⟨i,j⟩
  have signs (x : Fin 2) : x = 0 ∨ x = 1 := by omega
  rcases signs i with rfl | rfl <;> rcases signs j with rfl | rfl <;>
    simp +decide [projectorNumerator, centerCounts, sign, plusRank] <;> omega

theorem zero_winding_projector (d : Nat) :
    4 * plusRank d (0,0) = 4*d + 4*twoCycles d ∧
    2 * (d + d*(d-1)/2) = d*(d+1) ∧ plusRank d (0,0) = d*(d+1)/2 := by
  have h := cycle_count d
  simp [plusRank, twoCycles, Nat.mul_succ] at *
  omega

theorem nonzero_winding_projector (ε : Indicator) (d : Nat) (w : Winding) (hw : w ≠ (0,0)) :
    plusRank d w = d ∧ projectorNumerator ε d w = 4*(d : Int) := by
  rw [projector_trace]
  simp [plusRank, hw]

theorem all_faces_trace (ε : Indicator) (d : Nat) (hd : 0 < d) (w : Winding) :
    projectorNumerator ε d w = 4*(plusRank d w : Int) ∧
    plusRank d w ≤ fiberRank d w ∧
    2*(plusRank d w : Int) - (fiberRank d w : Int) = (d : Int) ∧ (0 : Int) < d := by
  refine ⟨projector_trace ε d w, ?_⟩
  have h := cycle_count d
  by_cases hw : w = (0,0) <;> simp [plusRank, fiberRank, hw] <;> omega

/-- A concrete permutation model on the eigenvalue blocks of the zero-winding fiber. -/
abbrev PermBasis (d : Nat) := Sum (Fin d) (Fin (twoCycles d) × Bool)

def permute {d : Nat} : PermBasis d → PermBasis d
  | .inl i => .inl i
  | .inr (j,b) => .inr (j,!b)

theorem permutation_blocks {d : Nat} (x : PermBasis d) :
    permute (permute x) = x ∧ (permute x = x ↔ ∃ i : Fin d, x = .inl i) := by
  rcases x with i | ⟨j,b⟩
  · simp [permute]
  · cases b <;> simp [permute]

theorem permutation_trace (d : Nat) :
    fiberRank d (0,0) = d + 2*twoCycles d ∧
    plusRank d (0,0) = d + twoCycles d ∧
    fiberRank d (0,0) - plusRank d (0,0) = twoCycles d ∧
    (d : Int) * 1 + (twoCycles d : Int) * (1 + (-1)) = d := by
  have h := cycle_count d
  simp [fiberRank, plusRank]
  omega

/-- Reachability suffices. Symmetry and absence of self-edges can be imposed freely. -/
theorem connected_parity {n : Nat} {adj : Fin n → Fin n → Prop}
    (connected : ∀ p q, Nonempty (Walk (fun x y => PLift (adj x y)) p q))
    (k : Fin n → Bool) (edge : ∀ p q, adj p q → k p = k q) :
    ∀ p q, k p = k q := by
  intro p q
  obtain ⟨path⟩ := connected p q
  induction path with
  | nil => rfl
  | step _ e ih => exact ih.trans (edge _ _ e.down)

theorem closed_history_weights {n : Nat} (face : Fin n) {adj : Fin n → Fin n → Prop}
    (connected : ∀ p q, Nonempty (Walk (fun x y => PLift (adj x y)) p q))
    (k : Fin n → Bool) (closed : ∀ p q, adj p q → (k p ^^ k q) = false)
    (ε : Indicator) (d : Nat) (hd : 0 < d) (w : Winding) (m : Nat) :
    ((∀ p, k p = false) ∧ (0 : Int) ≤ m) ∨
    ((∀ p, k p = true) ∧ 2*(plusRank d w : Int) - fiberRank d w = d ∧ (0 : Int) < d) := by
  have edge p q (h : adj p q) : k p = k q := by
    simpa using closed p q h
  have same p := connected_parity connected k edge p face
  cases h : k face with
  | false => exact Or.inl ⟨fun p => (same p).trans h, by omega⟩
  | true => exact Or.inr ⟨fun p => (same p).trans h, (all_faces_trace ε d hd w).2.2⟩

/-- Trace of an actual ordered flip word. The spectral input for the product of all
faces is needed only if every face occurs an odd number of times. -/
theorem closed_word_trace {n : Nat} (face : Fin n) {adj : Fin n → Fin n → Prop}
    (connected : ∀ p q, Nonempty (Walk (fun x y => PLift (adj x y)) p q))
    {H : Type u} [GroupLike H] (T : Fin n → H) (invol : ∀ p, T p * T p = 1)
    (comm : ∀ p q, T p * T q = T q * T p)
    (faces : List (Fin n)) (nd : faces.Nodup) (complete : ∀ p, p ∈ faces)
    (xs : List (Fin n)) (closed : ∀ p q, adj p q → (flipParity xs p ^^ flipParity xs q) = false)
    (ε : Indicator) (d : Nat) (hd : 0 < d) (w : Winding) (m : Nat)
    (tr : H → Int) (idTrace : tr 1 = m)
    (spectrum : (∀ p, flipParity xs p = true) →
      tr (flipProduct T faces) = 2*(plusRank d w : Int) - fiberRank d w) :
    ((∀ p, flipParity xs p = false) ∧ tr (flipProduct T xs) = m ∧ (0 : Int) ≤ m) ∨
    ((∀ p, flipParity xs p = true) ∧ tr (flipProduct T xs) = d ∧ (0 : Int) < d) := by
  rw [word_by_parity T invol comm faces nd xs (fun p _ => complete p)]
  rcases closed_history_weights face connected (flipParity xs) closed ε d hd w m with
    ⟨even,nonneg⟩ | ⟨odd,traceW,pos⟩
  · refine Or.inl ⟨even, ?_, nonneg⟩
    rw [selected_congr T (l := fun _ => false) faces (fun p _ => even p), selected_even, idTrace]
  · refine Or.inr ⟨odd, ?_, pos⟩
    rw [selected_congr T (l := fun _ => true) faces (fun p _ => odd p), selected_odd,
      spectrum odd, traceW]

theorem nonsquare_no_integer_dimension {d : Nat} (h : ¬ ∃ k : Nat, k*k = d) :
    ¬ ∃ n : Int, n*n = d := by
  rintro ⟨n, hn⟩
  exact h ⟨n.natAbs, by simpa only [Int.natAbs_mul, Int.natAbs_natCast] using congrArg Int.natAbs hn⟩

theorem nonsquare_tqd_dimension {d : Nat} (h : ¬ ∃ k : Nat, k*k = d)
    (classSize repDim : Nat) : ((classSize : Int) * repDim) * (classSize * (repDim : Int)) ≠ d :=
  fun eq => nonsquare_no_integer_dimension h ⟨_, eq⟩

theorem nonsquare_between {j d : Nat} (lo : j*j < d) (hi : d < (j+1)*(j+1)) :
    ¬ ∃ k : Nat, k*k = d := by
  rintro ⟨k,rfl⟩
  by_cases h : k ≤ j
  · have := Nat.mul_self_le_mul_self h; omega
  · have := Nat.mul_self_le_mul_self (show j+1 ≤ k by omega); omega

theorem nonsquare_examples :
    (¬ ∃ k : Nat, k*k = 2) ∧ (¬ ∃ k : Nat, k*k = 3) ∧
    (¬ ∃ k : Nat, k*k = 5) ∧ (¬ ∃ k : Nat, k*k = 6) :=
  ⟨nonsquare_between (j := 1) (by decide) (by decide),
   nonsquare_between (j := 1) (by decide) (by decide),
   nonsquare_between (j := 2) (by decide) (by decide),
   nonsquare_between (j := 2) (by decide) (by decide)⟩

/-- The four native transitions in traversal order. Their unit phases are 1, χ(b,a), 1, 1. -/
theorem native_four_step {V : Type u} {E : V → V → Type v} {U : Type w} [CommGroupLike U]
    {A : Type z} (χ : A → A → U) (a b : A) (bad : χ b a ≠ 1)
    (φ : Walk.PhaseMap E U) {i j k l : V}
    (e₁ : E i j) (e₂ : E j k) (e₃ : E k l) (e₄ : E l i)
    (h₁ : φ e₁ = 1) (h₂ : φ e₂ = χ b a) (h₃ : φ e₃ = 1) (h₄ : φ e₄ = 1)
    (θ : V → U) :
    Walk.weight (Walk.rephase (E := E) θ φ)
      (((((Walk.nil i).step e₁).step e₂).step e₃).step e₄) ≠ 1 := by
  rw [Walk.closed_rephase]
  simpa [Walk.weight, h₁, h₂, h₃, h₄] using bad

end SSE
end TY
