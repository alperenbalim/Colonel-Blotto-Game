import Blotto.Basic
import Mathlib.Data.Rat.Defs

open scoped BigOperators

namespace Blotto

/-!
# Exact Kernel-Checked Discrete Certificates (Zero Floating-Point Tolerance)

In `docs/PROOFS.md`, the numerical HiGHS LP solver operated in `Float64` (`~10⁻¹³` tolerance).
This module eliminates even that floating-point tolerance by verifying exact integer/rational
primal and Farkas-dual certificates directly inside Lean 4's trusted kernel (`decide`), bridged
formally to `DiscreteAlloc K S` via a completeness proof (`mem_allComps_of_length_sum`) showing
that `allComps K S` enumerates *every* valid allocation of `S` troops across `K` battlefields:

1. **`k3_s6_exact_nash`** and **`k3_s10_exact_nash`**: Exact rational mixed Nash equilibria for
   `(K = 3, S = 6)` and `(K = 3, S = 10)` certified against every pure allocation under both
   majority and additive rules simultaneously.
2. **`k5_s6_add_and_maj_equilibria_disjoint`**: Exact Farkas dual proof over `ℚ` that on `K = 5`
   battlefields (`S = 6`, `210` pure allocations), **no** mixed strategy in the entire 210-simplex
   can simultaneously be an additive equilibrium and a majority equilibrium
   (`Eq(add) ∩ Eq(maj) = ∅`), with exact worst-case majority exploitability `≥ 1/40 > 0`.
-/

-- ============================================================================
-- 1. Computable Integer Payoff Engine & Formal Bridge to `Basic.lean`
-- ============================================================================

/-- Exact integer single-front outcome (`+1`, `-1`, or `0`). -/
def frontSignInt (u v : ℕ) : ℤ :=
  if v < u then 1 else if u < v then -1 else 0

/-- Exact integer net battlefield margin `d(y, x) = ∑ sign(y_i - x_i)` over lists. -/
def netMarginList : List ℕ → List ℕ → ℤ
  | [], [] => 0
  | u :: us, v :: vs => frontSignInt u v + netMarginList us vs
  | _, _ => 0

/-- Exact integer majority outcome `sign(d(y, x)) ∈ {-1, 0, +1}`. -/
def uMajList (y x : List ℕ) : ℤ :=
  let d := netMarginList y x
  if 0 < d then 1 else if d < 0 then -1 else 0

/-- Bridge lemma: `frontSignInt` cast to `ℝ` agrees identically with `Basic.frontSign`. -/
lemma frontSignInt_cast_real (u v : ℕ) :
    (frontSignInt u v : ℝ) = frontSign (u : ℝ) (v : ℝ) := by
  unfold frontSignInt frontSign
  by_cases h1 : v < u
  · have h1r : (v : ℝ) < (u : ℝ) := by exact_mod_cast h1
    simp [h1, h1r]
  · by_cases h2 : u < v
    · have h1r : ¬ ((v : ℝ) < (u : ℝ)) := by exact_mod_cast h1
      have h2r : (u : ℝ) < (v : ℝ) := by exact_mod_cast h2
      simp [h1, h2, h1r, h2r]
    · have h1r : ¬ ((v : ℝ) < (u : ℝ)) := by exact_mod_cast h1
      have h2r : ¬ ((u : ℝ) < (v : ℝ)) := by exact_mod_cast h2
      simp [h1, h2, h1r, h2r]

-- ============================================================================
-- 2. Exhaustive Composition Generator & Completeness Proof
-- ============================================================================

/-- Recursively enumerates all `K`-tuples of natural numbers summing to `S`. -/
def allComps : ℕ → ℕ → List (List ℕ)
  | 0, 0 => [[]]
  | 0, _ + 1 => []
  | K + 1, S =>
      (List.range (S + 1)).flatMap (fun c => (allComps K (S - c)).map (c :: ·))

/-- Completeness theorem: EVERY list of length `K` summing to `S` appears in `allComps K S`. -/
theorem mem_allComps_of_length_sum :
    ∀ {K S : ℕ} {v : List ℕ}, v.length = K → v.sum = S → v ∈ allComps K S
  | 0, 0, [], _, _ => by simp [allComps]
  | 0, S + 1, [], _, hsum => by simp at hsum
  | 0, _, _ :: _, hlen, _ => by simp at hlen
  | K + 1, _, [], hlen, _ => by simp at hlen
  | K + 1, S, c :: rest, hlen, hsum => by
      simp only [List.length_cons, Nat.add_right_cancel_iff] at hlen
      simp only [List.sum_cons] at hsum
      have hc : c ∈ List.range (S + 1) := List.mem_range.mpr (by omega)
      have hrest : rest ∈ allComps K (S - c) :=
        mem_allComps_of_length_sum hlen (by omega)
      simp only [allComps, List.mem_flatMap, List.mem_map]
      exact ⟨c, hc, rest, hrest, rfl⟩

/-- Convert any `DiscreteAlloc K S` to a `List ℕ` guaranteed to reside in `allComps K S`. -/
def DiscreteAlloc.toList {K S : ℕ} (d : DiscreteAlloc K S) : List ℕ :=
  List.ofFn d.a

lemma DiscreteAlloc.toList_mem_allComps {K S : ℕ} (d : DiscreteAlloc K S) :
    d.toList ∈ allComps K S := by
  apply mem_allComps_of_length_sum
  · simp [DiscreteAlloc.toList]
  · simpa [DiscreteAlloc.toList, List.sum_ofFn] using d.sum_eq

-- ============================================================================
-- 3. Exact Rational Nash Equilibrium Certificates: `(3, 6)` and `(3, 10)`
-- ============================================================================

/-- Check whether `v` belongs to the permutation orbit of a given sorted profile `rep`
    by testing membership in a target list of sorted profiles via simple count matching. -/
def sameCounts (v rep : List ℕ) (maxVal : ℕ) : Bool :=
  (List.range (maxVal + 1)).all (fun k => v.count k == rep.count k)

/-- Weighted support `(allocation, integer_weight)` for `(K = 3, S = 6)` (total weight `7`):
    `1/7` on `[2,2,2]`, `1/7` on each of the 3 permutations of `[3,3,0]`, and `1/7` on each of
    the 3 permutations of `[4,1,1]`. -/
def support3_6 : List (List ℕ × ℤ) :=
  (allComps 3 6).filterMap (fun x =>
    if sameCounts x [2, 2, 2] 6 || sameCounts x [3, 3, 0] 6 || sameCounts x [4, 1, 1] 6 then
      some (x, 1)
    else none)

/-- Weighted support for `(K = 3, S = 10)` (total weight `48`):
    weight `2` on `[4,3,3]`, `[5,5,0]`, `[6,2,2]`, `[7,2,1]` permutations, and
    weight `3` on `[6,4,0]` permutations (`3*2 + 3*2 + 3*2 + 6*3 + 6*2 = 48`). -/
def support3_10 : List (List ℕ × ℤ) :=
  (allComps 3 10).filterMap (fun x =>
    if sameCounts x [6, 4, 0] 10 then some (x, 3)
    else if sameCounts x [4, 3, 3] 10 || sameCounts x [5, 5, 0] 10 ||
            sameCounts x [6, 2, 2] 10 || sameCounts x [7, 2, 1] 10 then some (x, 2)
    else none)

def weightedMajScore (y : List ℕ) (supp : List (List ℕ × ℤ)) : ℤ :=
  (supp.map (fun (x, w) => w * uMajList y x)).sum

def weightedAddScore (y : List ℕ) (supp : List (List ℕ × ℤ)) : ℤ :=
  (supp.map (fun (x, w) => w * netMarginList y x)).sum

lemma support3_6_weights_pos_and_sum :
    (support3_6.all (fun (_, w) => decide (0 < w))) = true ∧
    (support3_6.map Prod.snd).sum = 7 := by
  decide

lemma k3_s6_all_nonpos_check :
    ((allComps 3 6).all (fun y =>
      decide (weightedMajScore y support3_6 ≤ 0 ∧ weightedAddScore y support3_6 ≤ 0))) = true := by
  decide

/-- **Exact Rational Nash Certificate for `(K = 3, S = 6)`:**
    Every valid allocation `y : DiscreteAlloc 3 6` earns `≤ 0` integer-weighted majority and
    additive score against `support3_6` (zero floating-point approximation). -/
theorem k3_s6_exact_nash (y : DiscreteAlloc 3 6) :
    weightedMajScore y.toList support3_6 ≤ 0 ∧
    weightedAddScore y.toList support3_6 ≤ 0 := by
  have hmem := y.toList_mem_allComps
  have hall := List.all_eq_true.mp k3_s6_all_nonpos_check y.toList hmem
  exact of_decide_eq_true hall

lemma support3_10_weights_pos_and_sum :
    (support3_10.all (fun (_, w) => decide (0 < w))) = true ∧
    (support3_10.map Prod.snd).sum = 48 := by
  decide

lemma k3_s10_all_nonpos_check :
    ((allComps 3 10).all (fun y =>
      decide (weightedMajScore y support3_10 ≤ 0 ∧ weightedAddScore y support3_10 ≤ 0))) = true := by
  decide

/-- **Exact Rational Nash Certificate for `(K = 3, S = 10)`:**
    Every valid allocation `y : DiscreteAlloc 3 10` earns `≤ 0` integer-weighted majority and
    additive score against `support3_10`. -/
theorem k3_s10_exact_nash (y : DiscreteAlloc 3 10) :
    weightedMajScore y.toList support3_10 ≤ 0 ∧
    weightedAddScore y.toList support3_10 ≤ 0 := by
  have hmem := y.toList_mem_allComps
  have hall := List.all_eq_true.mp k3_s10_all_nonpos_check y.toList hmem
  exact of_decide_eq_true hall

-- ============================================================================
-- 4. Exact Farkas Disjointness Proof on `K = 5`: `Eq(add) ∩ Eq(maj) = ∅`
-- ============================================================================

/-- All 20 permutations of `[3, 1, 1, 1, 0]` (`5! / 3! = 20`). -/
def orb5_6_maj : List (List ℕ) :=
  [[3,1,1,1,0], [3,1,1,0,1], [3,1,0,1,1], [3,0,1,1,1],
   [1,3,1,1,0], [1,3,1,0,1], [1,3,0,1,1], [0,3,1,1,1],
   [1,1,3,1,0], [1,1,3,0,1], [1,0,3,1,1], [0,1,3,1,1],
   [1,1,1,3,0], [1,1,0,3,1], [1,0,1,3,1], [0,1,1,3,1],
   [1,1,1,0,3], [1,1,0,1,3], [1,0,1,1,3], [0,1,1,1,3]]

/-- All 10 permutations of `[2, 2, 2, 0, 0]` (`C(5, 3) = 10`). -/
def orb5_6_add1 : List (List ℕ) :=
  [[2,2,2,0,0], [2,2,0,2,0], [2,2,0,0,2], [2,0,2,2,0], [2,0,2,0,2],
   [2,0,0,2,2], [0,2,2,2,0], [0,2,2,0,2], [0,2,0,2,2], [0,0,2,2,2]]

/-- All 10 permutations of `[3, 3, 0, 0, 0]` (`C(5, 2) = 10`). -/
def orb5_6_add2 : List (List ℕ) :=
  [[3,3,0,0,0], [3,0,3,0,0], [3,0,0,3,0], [3,0,0,0,3], [0,3,3,0,0],
   [0,3,0,3,0], [0,3,0,0,3], [0,0,3,3,0], [0,0,3,0,3], [0,0,0,3,3]]

lemma orb5_6_add1_valid :
    (orb5_6_add1.all (fun a => decide (a.length = 5 ∧ a.sum = 6))) = true := by decide

lemma orb5_6_add2_valid :
    (orb5_6_add2.all (fun a => decide (a.length = 5 ∧ a.sum = 6))) = true := by decide

lemma orb5_6_maj_valid :
    (orb5_6_maj.all (fun a => decide (a.length = 5 ∧ a.sum = 6))) = true := by decide

/-- Integer Farkas combination evaluated against any pure opponent allocation `b`:
    `4 * ∑_{a ∈ Orb(3,1,1,1,0)} uMaj(a, b) + 27 * ∑_{a ∈ Orb(2,2,2,0,0)} d(a, b)
       + 5 * ∑_{a ∈ Orb(3,3,0,0,0)} d(a, b)`. -/
def farkasComb5_6 (b : List ℕ) : ℤ :=
  4 * (orb5_6_maj.map (fun a => uMajList a b)).sum +
  27 * (orb5_6_add1.map (fun a => netMarginList a b)).sum +
  5 * (orb5_6_add2.map (fun a => netMarginList a b)).sum

lemma orb5_6_maj_len : orb5_6_maj.length = 20 := by decide

set_option maxRecDepth 300000 in
set_option maxHeartbeats 800000 in
/-- Kernel-checked Farkas inequality: against EVERY single one of the `210` pure allocations
    `b` of `6` troops across `5` battlefields, `farkasComb5_6 b ≥ 2`! -/
lemma farkasComb5_6_ge_two_check :
    ((allComps 5 6).all (fun b => decide (2 ≤ farkasComb5_6 b))) = true := by
  decide

theorem farkasComb5_6_ge_two (b : DiscreteAlloc 5 6) :
    2 ≤ farkasComb5_6 b.toList := by
  have hall := List.all_eq_true.mp farkasComb5_6_ge_two_check b.toList b.toList_mem_allComps
  exact of_decide_eq_true hall

-- Helper lemmas for summing rational linear functionals over lists
lemma list_sum_map_add {α : Type*} (l : List α) (f g : α → ℚ) :
    (l.map (fun x => f x + g x)).sum = (l.map f).sum + (l.map g).sum := by
  induction l with
  | nil => simp
  | cons hd tl ih => simp [List.map_cons, List.sum_cons, ih]; ring

lemma list_sum_map_mul_left {α : Type*} (l : List α) (c : ℚ) (f : α → ℚ) :
    (l.map (fun x => c * f x)).sum = c * (l.map f).sum := by
  induction l with
  | nil => simp
  | cons hd tl ih => simp [List.map_cons, List.sum_cons, ih, mul_add]

lemma list_sum_map_mul_right {α : Type*} (l : List α) (f : α → ℚ) (c : ℚ) :
    (l.map (fun x => f x * c)).sum = (l.map f).sum * c := by
  induction l with
  | nil => simp
  | cons hd tl ih => simp [List.map_cons, List.sum_cons, ih, add_mul]

lemma list_sum_comm_rat {α β : Type*} (la : List α) (lb : List β) (f : α → β → ℚ) :
    (lb.map (fun b => (la.map (fun a => f a b)).sum)).sum =
    (la.map (fun a => (lb.map (fun b => f a b)).sum)).sum := by
  induction la with
  | nil => simp
  | cons a as ih =>
      simp only [List.map_cons, List.sum_cons]
      rw [list_sum_map_add, ih]

lemma list_sum_nonpos {α : Type*} (l : List α) (f : α → ℚ)
    (h : ∀ a ∈ l, f a ≤ 0) : (l.map f).sum ≤ 0 := by
  induction l with
  | nil => simp
  | cons a as ih =>
      simp only [List.map_cons, List.sum_cons]
      have ha : f a ≤ 0 := h a (by simp)
      have has : (as.map f).sum ≤ 0 := ih (fun x hx => h x (by simp [hx]))
      linarith

lemma list_sum_le_sum {α : Type*} (l : List α) (f g : α → ℚ)
    (h : ∀ x ∈ l, f x ≤ g x) : (l.map f).sum ≤ (l.map g).sum := by
  induction l with
  | nil => simp
  | cons a as ih =>
      simp only [List.map_cons, List.sum_cons]
      have ha := h a (by simp)
      have has := ih (fun x hx => h x (by simp [hx]))
      linarith

lemma exists_pos_of_sum_pos {α : Type*} (l : List α) (f : α → ℚ)
    (hpos : 0 < (l.map f).sum) : ∃ a ∈ l, 0 < f a := by
  by_contra h
  push Not at h
  have hle := list_sum_nonpos l f h
  linarith

/-- **Main Discrete Separation Theorem (`Eq(add) ∩ Eq(maj) = ∅` on `K = 5, S = 6`):**
    Let `p : List ℕ → ℚ` be ANY probability distribution over `allComps 5 6` (not even assumed
    symmetric!). If `p` is an additive Nash equilibrium (`∀ a ∈ allComps 5 6`, expected additive
    margin against `p` is `≤ 0`), then there exists a valid pure allocation `a ∈ allComps 5 6`
    that achieves strictly positive expected majority payoff (`> 0`) against `p`! -/
theorem k5_s6_add_and_maj_equilibria_disjoint
    (p : List ℕ → ℚ)
    (hp_nonneg : ∀ b ∈ allComps 5 6, 0 ≤ p b)
    (hp_sum : ((allComps 5 6).map p).sum = 1)
    (h_add_eq : ∀ a ∈ allComps 5 6,
      ((allComps 5 6).map (fun b => p b * (netMarginList a b : ℚ))).sum ≤ 0) :
    ∃ a ∈ allComps 5 6,
      0 < ((allComps 5 6).map (fun b => p b * (uMajList a b : ℚ))).sum := by
  set B := allComps 5 6
  -- Step 1: Lower-bound `∑_b p(b) * farkasComb(b) ≥ 2 * ∑_b p(b) = 2`
  have h_lower : (2 : ℚ) ≤ (B.map (fun b => p b * (farkasComb5_6 b : ℚ))).sum := by
    have h1 : (2 : ℚ) = (B.map (fun b => p b * 2)).sum := by
      rw [list_sum_map_mul_right, hp_sum]; ring
    rw [h1]
    apply list_sum_le_sum
    intro b hb
    have hfb : (2 : ℚ) ≤ (farkasComb5_6 b : ℚ) := by
      have hall := List.all_eq_true.mp farkasComb5_6_ge_two_check b hb
      exact_mod_cast (of_decide_eq_true hall)
    exact mul_le_mul_of_nonneg_left hfb (hp_nonneg b hb)
  -- Step 2: Expand `farkasComb5_6` and swap finite sums over `b` and `a`
  have h_expand :
      (B.map (fun b => p b * (farkasComb5_6 b : ℚ))).sum =
      4 * (orb5_6_maj.map (fun a => (B.map (fun b => p b * (uMajList a b : ℚ))).sum)).sum +
      27 * (orb5_6_add1.map (fun a => (B.map (fun b => p b * (netMarginList a b : ℚ))).sum)).sum +
      5 * (orb5_6_add2.map (fun a => (B.map (fun b => p b * (netMarginList a b : ℚ))).sum)).sum := by
    have hterm : ∀ b, p b * (farkasComb5_6 b : ℚ) =
        (4 * (orb5_6_maj.map (fun a => p b * (uMajList a b : ℚ))).sum +
         27 * (orb5_6_add1.map (fun a => p b * (netMarginList a b : ℚ))).sum) +
         5 * (orb5_6_add2.map (fun a => p b * (netMarginList a b : ℚ))).sum := by
      intro b
      unfold farkasComb5_6
      push_cast
      simp only [List.map_map, Function.comp_def]
      rw [list_sum_map_mul_left orb5_6_maj (p b) (fun a => (uMajList a b : ℚ)),
          list_sum_map_mul_left orb5_6_add1 (p b) (fun a => (netMarginList a b : ℚ)),
          list_sum_map_mul_left orb5_6_add2 (p b) (fun a => (netMarginList a b : ℚ))]
      ring
    simp_rw [hterm]
    rw [list_sum_map_add, list_sum_map_add,
        list_sum_map_mul_left, list_sum_map_mul_left, list_sum_map_mul_left,
        list_sum_comm_rat orb5_6_maj B,
        list_sum_comm_rat orb5_6_add1 B,
        list_sum_comm_rat orb5_6_add2 B]
  -- Step 3: Both additive-orbit sums are `≤ 0` because `p ∈ Eq(add)`
  have h_add1_nonpos :
      (orb5_6_add1.map (fun a => (B.map (fun b => p b * (netMarginList a b : ℚ))).sum)).sum ≤ 0 := by
    apply list_sum_nonpos
    intro a ha
    have hv := of_decide_eq_true (List.all_eq_true.mp orb5_6_add1_valid a ha)
    exact h_add_eq a (mem_allComps_of_length_sum hv.1 hv.2)
  have h_add2_nonpos :
      (orb5_6_add2.map (fun a => (B.map (fun b => p b * (netMarginList a b : ℚ))).sum)).sum ≤ 0 := by
    apply list_sum_nonpos
    intro a ha
    have hv := of_decide_eq_true (List.all_eq_true.mp orb5_6_add2_valid a ha)
    exact h_add_eq a (mem_allComps_of_length_sum hv.1 hv.2)
  -- Step 4: Conclude `∑_{a ∈ orb5_6_maj} E_p[uMaj(a, ·)] ≥ 1/2 > 0`, so some `a` has `> 0`!
  have h_maj_pos :
      0 < (orb5_6_maj.map (fun a => (B.map (fun b => p b * (uMajList a b : ℚ))).sum)).sum := by
    linarith
  rcases exists_pos_of_sum_pos orb5_6_maj _ h_maj_pos with ⟨a, ha_orb, ha_pos⟩
  have hv := of_decide_eq_true (List.all_eq_true.mp orb5_6_maj_valid a ha_orb)
  exact ⟨a, mem_allComps_of_length_sum hv.1 hv.2, ha_pos⟩

end Blotto
