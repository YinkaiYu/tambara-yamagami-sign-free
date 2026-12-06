import TYSignFree.Algebra

namespace TY.SSE
variable {P : Type u} [DecidableEq P] {H : Type v} [GroupLike H]

/-- Ordered product of face flips. Operators can act on the whole grade orbit. -/
def flipProduct (T : P → H) : List P → H
  | [] => 1
  | x :: xs => T x * flipProduct T xs

def flipParity : List P → P → Bool
  | [], _ => false
  | x :: xs, q => if q = x then !(flipParity xs q) else flipParity xs q

theorem parity_counts (xs : List P) (p : P) :
    flipParity xs p = decide (xs.count p % 2 = 1) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    by_cases h : x = p
    · subst x
      simp only [flipParity, if_pos rfl, List.count_cons_self, ih]
      by_cases odd : xs.count p % 2 = 1
      · have even : (xs.count p + 1) % 2 ≠ 1 := by omega
        simp [odd, even]
      · have next : (xs.count p + 1) % 2 = 1 := by omega
        simp [odd, next]
    · simp [flipParity, List.count_cons, h, Ne.symm h, ih]

def selectedProduct (T : P → H) (k : P → Bool) : List P → H
  | [] => 1
  | x :: xs => (if k x then T x else 1) * selectedProduct T k xs

omit [DecidableEq P] in
theorem selected_congr (T : P → H) {k l : P → Bool} (xs : List P)
    (agree : ∀ p ∈ xs, k p = l p) : selectedProduct T k xs = selectedProduct T l xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [selectedProduct, agree x (by simp), ih (fun p hp => agree p (by simp [hp]))]

private theorem toggle_product (T : P → H) (invol : ∀ p, T p * T p = 1)
    (comm : ∀ p q, T p * T q = T q * T p) (p : P) (k : P → Bool) (xs : List P)
    (nd : xs.Nodup) (mem : p ∈ xs) :
    T p * selectedProduct T k xs =
      selectedProduct T (fun q => if q = p then !(k q) else k q) xs := by
  induction xs with
  | nil => simp at mem
  | cons x xs ih =>
    obtain ⟨fresh, nd⟩ := List.nodup_cons.mp nd
    by_cases h : x = p
    · subst x
      have tail := selected_congr T (k := fun q => if q = p then !(k q) else k q)
        (l := k) xs (fun q hq => if_neg (fun (eq : q = p) => fresh (eq ▸ hq)))
      cases hk : k p <;> simp [selectedProduct, hk, tail, ← GroupLike.assoc, invol]
    · have tail := ih nd ((List.mem_cons.mp mem).resolve_left (Ne.symm h))
      simp only [selectedProduct, if_neg h]
      cases hk : k x with
      | false => simpa using tail
      | true => simpa only [if_pos rfl] using
          (calc T p * (T x * selectedProduct T k xs) =
                    T x * (T p * selectedProduct T k xs) := by
                      rw [← GroupLike.assoc, comm p x, GroupLike.assoc]
                _ = _ := congrArg (T x * ·) tail)

theorem word_by_parity (T : P → H) (invol : ∀ p, T p * T p = 1)
    (comm : ∀ p q, T p * T q = T q * T p) (faces : List P) (nd : faces.Nodup)
    (xs : List P) (active : ∀ p ∈ xs, p ∈ faces) :
    flipProduct T xs = selectedProduct T (flipParity xs) faces := by
  induction xs with
  | nil => induction faces with
           | nil => rfl
           | cons p ps ih =>
             simp only [selectedProduct, flipParity, Bool.false_eq_true, if_false, GroupLike.one_mul]
             exact ih (List.nodup_cons.mp nd).2 (by simp)
  | cons x xs ih =>
    rw [flipProduct, ih (fun p hp => active p (by simp [hp]))]
    exact toggle_product T invol comm x (flipParity xs) faces nd (active x (by simp))

omit [DecidableEq P] in
theorem selected_even (T : P → H) (faces : List P) :
    selectedProduct T (fun _ => false) faces = 1 := by
  induction faces with
  | nil => rfl
  | cons p ps ih => simp [selectedProduct, ih]

omit [DecidableEq P] in
theorem selected_odd (T : P → H) (faces : List P) :
    selectedProduct T (fun _ => true) faces = flipProduct T faces := by
  induction faces with
  | nil => rfl
  | cons p ps ih => simp [selectedProduct, flipProduct, ih]

end TY.SSE
