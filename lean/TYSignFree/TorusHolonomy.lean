import TYSignFree.Cochains
import TYSignFree.Character
import TYSignFree.TypeIII

namespace TY.Torus
open Lean.Grind

structure Enumeration (G : Type u) where
  elems : List G
  nodup : elems.Nodup
  complete : ∀ g, g ∈ elems

variable {G : Type u} [GroupLike G] [DecidableEq G]

instance (a b : G) : Decidable (Commutes a b) := inferInstanceAs (Decidable (a*b = b*a))

def commutingPairs (F : Enumeration G) : List (G × G) :=
  (F.elems.flatMap fun a => F.elems.map (a, ·)).filter fun (a,b) => decide (Commutes a b)

theorem mem_pairs (F : Enumeration G) (a b : G) :
    (a,b) ∈ commutingPairs F ↔ Commutes a b := by
  simp [commutingPairs, F.complete]

def centralizerList (F : Enumeration G) (a b : G) :=
  F.elems.filter fun x => decide (Commutes a x ∧ Commutes b x)

theorem mem_centralizer (F : Enumeration G) (a b x : G) :
    x ∈ centralizerList F a b ↔ Commutes a x ∧ Commutes b x := by
  simp [centralizerList, F.complete]

def centralizer (F : Enumeration G) (a b : G) : FiniteSubgroup G where
  elems := centralizerList F a b
  nodup := F.nodup.filter _
  identity := (mem_centralizer ..).mpr (by simp [Commutes])
  product := fun hx hy => by
    rw [mem_centralizer] at hx hy ⊢
    exact ⟨commutes_mul hx.1 hy.1, commutes_mul hx.2 hy.2⟩
  inverse := fun hx => by
    rw [mem_centralizer] at hx ⊢
    exact ⟨commutes_inv hx.1, commutes_inv hx.2⟩

private def grouped (fiber : I → List A) (rows : List I) : List (I × A) :=
  rows.flatMap fun i => (fiber i).map (i, ·)

private theorem grouped_nodup (rows : List I) (fiber : I → List A) (hr : rows.Nodup)
    (hf : ∀ i, (fiber i).Nodup) : (grouped fiber rows).Nodup := by
  apply List.pairwise_flatMap.mpr
  constructor
  · intro i _
    exact (hf i).map _ fun _ _ ne eq => ne (congrArg Prod.snd eq)
  · apply hr.imp
    intro i j ne x hx y hy eq
    obtain ⟨a,_,rfl⟩ := List.mem_map.mp hx
    obtain ⟨b,_,rfl⟩ := List.mem_map.mp hy
    exact ne (congrArg Prod.fst eq)

theorem pairs_nodup (F : Enumeration G) : (commutingPairs F).Nodup :=
  (grouped_nodup F.elems (fun _ => F.elems) F.nodup (fun _ => F.nodup)).filter _

def commutingTriples (F : Enumeration G) : List ((G × G) × G) :=
  grouped (fun (a,b) => centralizerList F a b) (commutingPairs F)

theorem triples_nodup (F : Enumeration G) : (commutingTriples F).Nodup :=
  grouped_nodup _ _ (pairs_nodup F) fun (a,b) => (centralizer F a b).nodup

theorem mem_triples (F : Enumeration G) (a b c : G) :
    ((a,b),c) ∈ commutingTriples F ↔ Commutes a b ∧ Commutes a c ∧ Commutes b c := by
  simp [commutingTriples, grouped, List.mem_flatMap, mem_pairs, mem_centralizer]

/-- A faithful realization of the phases in the multiplicative units of R.
The product and unit laws imply that every image has a multiplicative inverse. -/
structure PhaseEmbedding (U : Type v) [CommGroupLike U] (R : Type w) [CommRing R] where
  val : U → R
  one : val 1 = 1
  mul : ∀ x y, val (x*y) = val x * val y
  reflects_one : ∀ {x}, val x = 1 → x = 1

private theorem sum_append {R : Type w} [CommRing R] (f : A → R) (l m : List A) :
    sumOver f (l ++ m) = sumOver f l + sumOver f m := by
  induction l with
  | nil => simp [sumOver, CommRing.zero_add]
  | cons x l ih => simp [sumOver, ih, CommRing.add_assoc]

private theorem sum_map {R : Type w} [CommRing R] (f : B → R) (g : A → B) (l : List A) :
    sumOver f (l.map g) = sumOver (fun x => f (g x)) l := by
  induction l with
  | nil => rfl
  | cons x l ih => simp [sumOver, ih]

private theorem sum_ones {R : Type w} [CommRing R] (f : A → R) (l : List A)
    (h : ∀ x ∈ l, f x = 1) : sumOver f l = (l.length : R) := by
  induction l with
  | nil => exact CommRing.natCast_zero.symm
  | cons x l ih =>
    rw [sumOver, h x (by simp), ih (fun y hy => h y (by simp [hy])), List.length_cons,
      CommRing.natCast_succ, CommRing.add_comm]

/-- Every regular row contributes its full length. An anomalous row contributes zero
and omits a positive number of triples. The natural k records their exact total. -/
private theorem count_regular_terms {R : Type w} [CommRing R] (rows : List I)
    (fiber : I → List A) (f : I → A → R)
    (orth : ∀ i ∈ rows, (∃ x ∈ fiber i, f i x ≠ 1) → sumOver (f i) (fiber i) = 0) :
    ∃ k : Nat, sumOver (fun (i,x) => f i x) (grouped fiber rows) = (k : R) ∧
      k ≤ (grouped fiber rows).length ∧
      (k = (grouped fiber rows).length ↔ ∀ i ∈ rows, ∀ x ∈ fiber i, f i x = 1) := by
  classical
  induction rows with
  | nil => exact ⟨0, CommRing.natCast_zero.symm, Nat.zero_le _, by simp [grouped]⟩
  | cons i rows ih =>
    obtain ⟨k,hs,hle,heq⟩ := ih (fun j hj => orth j (by simp [hj]))
    have addRow : grouped fiber (i::rows) =
        (fiber i).map (i, ·) ++ grouped fiber rows := rfl
    simp only [addRow, sum_append, sum_map, hs, List.length_append, List.length_map,
      List.forall_mem_cons]
    by_cases good : ∀ x ∈ fiber i, f i x = 1
    · refine ⟨(fiber i).length + k, ?_, by omega, ?_⟩
      · rw [sum_ones _ _ good, CommRing.natCast_add]
      · constructor
        · intro h; exact ⟨good, heq.mp (by omega)⟩
        · intro h; have := heq.mpr h.2; omega
    · have bad : ∃ x ∈ fiber i, f i x ≠ 1 := by
        exact Classical.byContradiction fun h => good (fun x hx => Classical.byContradiction
          fun hn => h ⟨x,hx,hn⟩)
      have pos := List.length_pos_iff_exists_mem.mpr (show ∃ x, x ∈ fiber i from
        bad.elim fun x hx => ⟨x, hx.1⟩)
      refine ⟨k, ?_, by omega, ?_⟩
      · rw [orth i (by simp) bad, CommRing.zero_add]
      · simp only [good, false_and, iff_false]; omega

/-- The trace is the natural count of triples in regular rows, embedded in R. -/
theorem torus_trace_count {U : Type v} [CommGroupLike U] {R : Type w}
    [CommRing R] (cancel : ∀ a b s : R, s ≠ 0 → a*s = b*s → a = b)
    (F : Enumeration G) (ω : Cocycle3 G U) (ι : PhaseEmbedding U R) :
    ∃ k : Nat, sumOver (fun ((a,b),c) => ι.val (holonomy ω.val a b c)) (commutingTriples F) =
        (k : R) ∧ k ≤ (commutingTriples F).length ∧
      (k = (commutingTriples F).length ↔
        ∀ a b c, Commutes a b → Commutes a c → Commutes b c → holonomy ω.val a b c = 1) := by
  let fiber (p : G × G) := centralizerList F p.1 p.2
  let f (p : G × G) (x : G) := ι.val (holonomy ω.val p.1 p.2 x)
  have orth (p : G × G) (hp : p ∈ commutingPairs F) :
      (∃ x ∈ fiber p, f p x ≠ 1) → sumOver (f p) (fiber p) = 0 := by
    obtain ⟨a,b⟩ := p
    apply character_orthogonality cancel (centralizer F a b) (f (a,b))
    intro x hx y hy
    obtain ⟨ax,bx⟩ := (mem_centralizer F a b x).mp hx
    obtain ⟨ay,by'⟩ := (mem_centralizer F a b y).mp hy
    exact (congrArg ι.val (character_mul ω ((mem_pairs F a b).mp hp) ax bx ay by')).trans (ι.mul ..)
  obtain ⟨k,hs,hle,heq⟩ := count_regular_terms (commutingPairs F) fiber f orth
  refine ⟨k,hs,hle,?_⟩
  change k = (grouped fiber (commutingPairs F)).length ↔ _
  rw [heq]
  constructor
  · intro h a b c hab hac hbc
    exact ι.reflects_one (h (a,b) ((mem_pairs ..).mpr hab) c ((mem_centralizer ..).mpr ⟨hac,hbc⟩))
  · intro h ⟨a,b⟩ hp c hc
    obtain ⟨ac,bc⟩ := (mem_centralizer F a b c).mp hc
    exact (congrArg ι.val (h a b c ((mem_pairs ..).mp hp) ac bc)).trans ι.one

/-- The unnormalized torus trace saturates its untwisted value exactly when all
commuting triples have phase one. Characteristic zero makes the count faithful. -/
theorem sharp_equivalence {U : Type v} [CommGroupLike U] {R : Type w}
    [CommRing R] [IsCharP R 0] (cancel : ∀ a b s : R, s ≠ 0 → a*s = b*s → a = b)
    (F : Enumeration G) (ω : Cocycle3 G U) (ι : PhaseEmbedding U R) :
    sumOver (fun ((a,b),c) => ι.val (holonomy ω.val a b c)) (commutingTriples F) =
        ((commutingTriples F).length : R) ↔
      ∀ a b c, Commutes a b → Commutes a c → Commutes b c → holonomy ω.val a b c = 1 := by
  obtain ⟨k,hs,_,heq⟩ := torus_trace_count cancel F ω ι
  simpa only [hs, IsCharP.natCast_ext_iff 0, Nat.mod_zero] using heq

/-- Apply the two torus state-sum formulas, written without division by |G|. -/
theorem gsd_comparison {U : Type v} [CommGroupLike U] {R : Type w}
    [CommRing R] [IsCharP R 0] (cancel : ∀ a b s : R, s ≠ 0 → a*s = b*s → a = b)
    (F : Enumeration G) (ω : Cocycle3 G U) (ι : PhaseEmbedding U R) (twisted untwisted : Nat)
    (twistedSum : sumOver (fun ((a,b),c) => ι.val (holonomy ω.val a b c)) (commutingTriples F)
      = ((F.elems.length * twisted : Nat) : R))
    (untwistedCount : (commutingTriples F).length = F.elems.length * untwisted) :
    (twisted = untwisted ↔
      ∀ a b c, Commutes a b → Commutes a c → Commutes b c → holonomy ω.val a b c = 1) ∧
    ((∃ a b c, Commutes a b ∧ Commutes a c ∧ Commutes b c ∧ holonomy ω.val a b c ≠ 1)
      → twisted < untwisted) := by
  obtain ⟨k,hs,hle,heq⟩ := torus_trace_count cancel F ω ι
  have hk : k = F.elems.length * twisted := by
    simpa only [IsCharP.natCast_ext_iff 0, Nat.mod_zero] using hs.symm.trans twistedSum
  rw [hk, untwistedCount] at hle heq
  have pos := List.length_pos_of_mem (F.complete 1)
  have eqv := (show F.elems.length * twisted = F.elems.length * untwisted ↔ twisted = untwisted
    from ⟨Nat.eq_of_mul_eq_mul_left pos, congrArg (F.elems.length * ·)⟩).symm.trans heq
  refine ⟨eqv, ?_⟩
  rintro ⟨a,b,c,ab,ac,bc,bad⟩
  have ne : twisted ≠ untwisted := fun h => bad (eqv.mp h a b c ab ac bc)
  have le := Nat.le_of_mul_le_mul_left hle pos
  omega

end TY.Torus
