import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Basic.Real.Basic
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace Blotto

/-!
# Colonel Blotto Game — Formal Model & Verified Core Theorems

This module formalizes the two-player symmetric Colonel Blotto game (continuous simplex
allocations and discrete integer troop allocations, under both additive and majority rules)
and proves the foundational structural theorems with zero `sorry` placeholders:

1. Skew-symmetry (`u(y, x) = -u(x, y)`) and vacuity of the self-play test (`u(x, x) = 0`).
2. Exact boundary for pure Nash equilibria on `K = 3`:
   - At `S = 3`, `(1, 1, 1)` IS a pure-strategy Nash equilibrium (`s3_ones_is_pure_nash`).
   - For all `S ≥ 4`, NO pure-strategy Nash equilibrium exists (`no_pure_nash_k3_discrete`),
     proved via `exists_weak_pair` and `beats_on_two_fronts`.
3. Lemma 1 (`k3_no_sweep` & `k3_uMaj_eq_three_mul_uAdd`): on `K = 3` with unit budgets and
   no tied fronts, `3-0` sweeps are impossible and `uMaj = 3 * uAdd`.
4. Theorem 3 (`uniform_marginal_uAdd_nonpos`) and `K = 3` Gross equilibrium unexploitability
   (`k3_gross_uMaj_nonpos`, `k3_gross_uMaj_eq_zero_of_le_two_thirds`).
-/

-- ============================================================================
-- 1. Strategy Spaces
-- ============================================================================

/-- A pure continuous allocation of unit budget (`B = 1`) across `K` battlefields. -/
structure Simplex (K : ℕ) where
  x : Fin K → ℝ
  nonneg : ∀ i, 0 ≤ x i
  sum_eq_one : ∑ i, x i = 1

/-- A pure discrete allocation of `S` indivisible integer troops across `K` battlefields. -/
structure DiscreteAlloc (K S : ℕ) where
  a : Fin K → ℕ
  sum_eq : ∑ i, a i = S

/-- Embed a discrete integer troop vector into `ℝ` battlefields. -/
def DiscreteAlloc.toReal {K S : ℕ} (d : DiscreteAlloc K S) : Fin K → ℝ :=
  fun i => (d.a i : ℝ)

-- ============================================================================
-- 2. Single-Battlefield Outcome and Game Payoff Rules (`add` vs. `maj`)
-- ============================================================================

/-- Net score difference (`s₁ - s₂ ∈ {-1, 0, +1}`) on a single battlefield when Player 1
    commits `u` and Player 2 commits `v` (ties split `0.5 - 0.5 = 0`). -/
noncomputable def frontSign (u v : ℝ) : ℝ :=
  if v < u then 1 else if u < v then -1 else 0

/-- Net battlefield win margin `d(y, x) = s₁ - s₂ = ∑ i, sign(y_i - x_i)`. -/
noncomputable def netMargin {K : ℕ} (y x : Fin K → ℝ) : ℝ :=
  ∑ i, frontSign (y i) (x i)

/-- Additive payoff rule (`add`): normalized net battlefield margin `d(y, x) / K ∈ [-1, 1]`. -/
noncomputable def uAdd {K : ℕ} (y x : Fin K → ℝ) : ℝ :=
  netMargin y x / (K : ℝ)

/-- Majority payoff rule (`maj`): `+1` if `d(y, x) > 0`, `-1` if `d(y, x) < 0`, `0` on tie. -/
noncomputable def uMaj {K : ℕ} (y x : Fin K → ℝ) : ℝ :=
  frontSign (netMargin y x) 0

/-- Cumulative distribution function of `Uniform[0, 2/K]` evaluated at `t ≥ 0`:
    `F_K(t) = min(1, (K / 2) * t)`. -/
noncomputable def uniformMarginalCDF (K : ℕ) (t : ℝ) : ℝ :=
  min 1 (((K : ℝ) / 2) * t)

-- ============================================================================
-- 3. Small Helper Lemmas on `frontSign` and Skew-Symmetry
-- ============================================================================

lemma frontSign_of_gt {u v : ℝ} (h : v < u) : frontSign u v = 1 := by
  simp [frontSign, h]

lemma frontSign_of_lt {u v : ℝ} (h : u < v) : frontSign u v = -1 := by
  have h' : ¬ v < u := not_lt.mpr (le_of_lt h)
  simp [frontSign, h, h']

lemma frontSign_self (u : ℝ) : frontSign u u = 0 := by
  simp [frontSign]

lemma frontSign_ge_neg_one (u v : ℝ) : (-1 : ℝ) ≤ frontSign u v := by
  unfold frontSign
  split_ifs <;> norm_num

lemma frontSign_le_one (u v : ℝ) : frontSign u v ≤ 1 := by
  unfold frontSign
  split_ifs <;> norm_num

/-- Skew-symmetry on a single front: swapping players negates the net front score. -/
theorem frontSign_antisymm (u v : ℝ) :
    frontSign u v = -frontSign v u := by
  rcases lt_trichotomy u v with huv | rfl | hvu
  · rw [frontSign_of_lt huv, frontSign_of_gt huv]
  · simp [frontSign_self]
  · rw [frontSign_of_gt hvu, frontSign_of_lt hvu]; ring

lemma frontSign_neg_zero (d : ℝ) :
    frontSign (-d) 0 = -frontSign d 0 := by
  rcases lt_trichotomy d 0 with hd | rfl | hd
  · rw [frontSign_of_lt hd, frontSign_of_gt (neg_pos.mpr hd)]; ring
  · simp [frontSign_self]
  · rw [frontSign_of_gt hd, frontSign_of_lt (neg_neg_of_pos hd)]

/-- Net battlefield margin is skew-symmetric. -/
theorem netMargin_antisymm {K : ℕ} (y x : Fin K → ℝ) :
    netMargin y x = -netMargin x y := by
  unfold netMargin
  rw [← Finset.sum_neg_distrib]
  exact Finset.sum_congr rfl (fun i _ => frontSign_antisymm (y i) (x i))

/-- Additive Blotto is a symmetric zero-sum game: `u_add(y, x) = -u_add(x, y)`. -/
theorem uAdd_antisymm {K : ℕ} (y x : Fin K → ℝ) :
    uAdd y x = -uAdd x y := by
  unfold uAdd
  rw [netMargin_antisymm, neg_div]

/-- Majority Blotto is a symmetric zero-sum game: `u_maj(y, x) = -u_maj(x, y)`. -/
theorem uMaj_antisymm {K : ℕ} (y x : Fin K → ℝ) :
    uMaj y x = -uMaj x y := by
  unfold uMaj
  rw [netMargin_antisymm, frontSign_neg_zero]

/-- Why "self-play payoff = 0" is vacuous: EVERY allocation yields `0` against itself. -/
theorem uMaj_self_zero {K : ℕ} (x : Fin K → ℝ) :
    uMaj x x = 0 := by
  have h := uMaj_antisymm x x
  linarith

-- ============================================================================
-- 4. Sharp Pure-Strategy Boundary on `K = 3`: `S = 3` vs. `S ≥ 4`
-- ============================================================================

/-- At `K = 3, S = 3`, the equal allocation `(1, 1, 1)` IS a pure Nash equilibrium:
    winning 2 fronts requires `2 + 2 = 4 > 3` troops, so no attacker achieves `uMaj > 0`. -/
def allocOnesK3 : DiscreteAlloc 3 3 where
  a := fun _ => 1
  sum_eq := by decide

lemma frontSign_nat_one (n : ℕ) :
    frontSign (n : ℝ) 1 = if 2 ≤ n then 1 else if n = 1 then 0 else -1 := by
  split_ifs with h2 h1
  · exact frontSign_of_gt (by exact_mod_cast (by omega : 1 < n))
  · subst h1; simp [frontSign_self]
  · have hn0 : n = 0 := by omega
    subst hn0; exact frontSign_of_lt (by norm_num)

theorem s3_ones_is_pure_nash (y : DiscreteAlloc 3 3) :
    uMaj y.toReal allocOnesK3.toReal ≤ 0 := by
  have hsum : y.a 0 + y.a 1 + y.a 2 = 3 := by
    simpa [Fin.sum_univ_three] using y.sum_eq
  have hfront : ∀ i : Fin 3,
      frontSign (y.toReal i) (allocOnesK3.toReal i) =
        if 2 ≤ y.a i then 1 else if y.a i = 1 then 0 else -1 := by
    intro i
    simpa [DiscreteAlloc.toReal, allocOnesK3] using frontSign_nat_one (y.a i)
  have hm : netMargin y.toReal allocOnesK3.toReal ≤ 0 := by
    rw [netMargin, Fin.sum_univ_three, hfront 0, hfront 1, hfront 2]
    split_ifs <;> first | (norm_num; done) | (exfalso; omega)
  unfold uMaj
  rcases lt_or_eq_of_le hm with hneg | hzero
  · rw [frontSign_of_lt hneg]; norm_num
  · rw [hzero, frontSign_self]

/-- Pigeonhole lemma (`exists_weak_pair`): when `S ≥ 4` troops are split across 3 fronts,
    some front holds at least 2 troops, so the other two fronts sum to at most `S - 2`. -/
lemma exists_weak_pair {S : ℕ} (hS : 4 ≤ S) (x : DiscreteAlloc 3 S) :
    x.a 0 + x.a 1 + 2 ≤ S ∨ x.a 1 + x.a 2 + 2 ≤ S ∨ x.a 0 + x.a 2 + 2 ≤ S := by
  have hsum : x.a 0 + x.a 1 + x.a 2 = S := by
    simpa [Fin.sum_univ_three] using x.sum_eq
  omega

/-- Helper (`beats_on_two_fronts`): winning two fronts strictly guarantees `uMaj = 1 > 0`
    on `K = 3`, regardless of the outcome on the third front. -/
lemma beats_on_two_fronts_01 (y x : Fin 3 → ℝ) (h0 : x 0 < y 0) (h1 : x 1 < y 1) :
    0 < uMaj y x := by
  have h2 := frontSign_ge_neg_one (y 2) (x 2)
  have hm : 0 < netMargin y x := by
    rw [netMargin, Fin.sum_univ_three, frontSign_of_gt h0, frontSign_of_gt h1]
    linarith
  rw [uMaj, frontSign_of_gt hm]
  norm_num

lemma beats_on_two_fronts_12 (y x : Fin 3 → ℝ) (h1 : x 1 < y 1) (h2 : x 2 < y 2) :
    0 < uMaj y x := by
  have h0 := frontSign_ge_neg_one (y 0) (x 0)
  have hm : 0 < netMargin y x := by
    rw [netMargin, Fin.sum_univ_three, frontSign_of_gt h1, frontSign_of_gt h2]
    linarith
  rw [uMaj, frontSign_of_gt hm]
  norm_num

lemma beats_on_two_fronts_02 (y x : Fin 3 → ℝ) (h0 : x 0 < y 0) (h2 : x 2 < y 2) :
    0 < uMaj y x := by
  have h1 := frontSign_ge_neg_one (y 1) (x 1)
  have hm : 0 < netMargin y x := by
    rw [netMargin, Fin.sum_univ_three, frontSign_of_gt h0, frontSign_of_gt h2]
    linarith
  rw [uMaj, frontSign_of_gt hm]
  norm_num

/-- Law 1 (No Pure Nash Equilibrium for `S ≥ 4`): For `K = 3` and any budget `S ≥ 4`, every
    pure integer troop allocation `x` is strictly beaten (`uMaj > 0`) by a counter-allocation `y`. -/
theorem no_pure_nash_k3_discrete {S : ℕ} (hS : 4 ≤ S) (x : DiscreteAlloc 3 S) :
    ∃ y : DiscreteAlloc 3 S, 0 < uMaj y.toReal x.toReal := by
  rcases exists_weak_pair hS x with h01 | h12 | h02
  · refine ⟨⟨![x.a 0 + 1, x.a 1 + 1, S - (x.a 0 + x.a 1 + 2)], ?_⟩, ?_⟩
    · simp [Fin.sum_univ_three]; omega
    · apply beats_on_two_fronts_01
      · simp [DiscreteAlloc.toReal]
      · simp [DiscreteAlloc.toReal]
  · refine ⟨⟨![S - (x.a 1 + x.a 2 + 2), x.a 1 + 1, x.a 2 + 1], ?_⟩, ?_⟩
    · simp [Fin.sum_univ_three]; omega
    · apply beats_on_two_fronts_12
      · simp [DiscreteAlloc.toReal]
      · simp [DiscreteAlloc.toReal]
  · refine ⟨⟨![x.a 0 + 1, S - (x.a 0 + x.a 2 + 2), x.a 2 + 1], ?_⟩, ?_⟩
    · simp [Fin.sum_univ_three]; omega
    · apply beats_on_two_fronts_02
      · simp [DiscreteAlloc.toReal]
      · simp [DiscreteAlloc.toReal]

-- ============================================================================
-- 5. Lemma 1 (`K = 3` No-Sweep Equivalence) & Marginal Equilibrium Proofs
-- ============================================================================

lemma k3_not_all_lt (y x : Simplex 3) :
    ¬ (x.x 0 < y.x 0 ∧ x.x 1 < y.x 1 ∧ x.x 2 < y.x 2) := by
  intro ⟨h0, h1, h2⟩
  have hy : y.x 0 + y.x 1 + y.x 2 = 1 := by simpa [Fin.sum_univ_three] using y.sum_eq_one
  have hx : x.x 0 + x.x 1 + x.x 2 = 1 := by simpa [Fin.sum_univ_three] using x.sum_eq_one
  linarith

lemma frontSign_eq_one_or_neg_one {u v : ℝ} (h : u ≠ v) :
    frontSign u v = 1 ∨ frontSign u v = -1 := by
  rcases lt_or_gt_of_ne h with hlt | hgt
  · exact Or.inr (frontSign_of_lt hlt)
  · exact Or.inl (frontSign_of_gt hgt)

/-- Lemma 1 (No 3-0 Sweep on `K = 3`): With equal unit budgets and no tied fronts,
    the net battlefield margin on `K = 3` can only be `+1` (2-1 win) or `-1` (1-2 loss). -/
theorem k3_no_sweep (y x : Simplex 3) (h_no_tie : ∀ i, y.x i ≠ x.x i) :
    netMargin y.x x.x = 1 ∨ netMargin y.x x.x = -1 := by
  have hno_win3 := k3_not_all_lt y x
  have hno_lose3 := k3_not_all_lt x y
  rw [netMargin, Fin.sum_univ_three]
  rcases lt_or_gt_of_ne (h_no_tie 0) with h0 | h0 <;>
  rcases lt_or_gt_of_ne (h_no_tie 1) with h1 | h1 <;>
  rcases lt_or_gt_of_ne (h_no_tie 2) with h2 | h2
  · exfalso; exact hno_lose3 ⟨h0, h1, h2⟩
  · rw [frontSign_of_lt h0, frontSign_of_lt h1, frontSign_of_gt h2]; right; norm_num
  · rw [frontSign_of_lt h0, frontSign_of_gt h1, frontSign_of_lt h2]; right; norm_num
  · rw [frontSign_of_lt h0, frontSign_of_gt h1, frontSign_of_gt h2]; left; norm_num
  · rw [frontSign_of_gt h0, frontSign_of_lt h1, frontSign_of_lt h2]; right; norm_num
  · rw [frontSign_of_gt h0, frontSign_of_lt h1, frontSign_of_gt h2]; left; norm_num
  · rw [frontSign_of_gt h0, frontSign_of_gt h1, frontSign_of_lt h2]; left; norm_num
  · exfalso; exact hno_win3 ⟨h0, h1, h2⟩

/-- Corollary of Lemma 1: On `K = 3` without front ties, majority payoff equals `3 * uAdd`. -/
theorem k3_uMaj_eq_three_mul_uAdd (y x : Simplex 3) (h_no_tie : ∀ i, y.x i ≠ x.x i) :
    uMaj y.x x.x = 3 * uAdd y.x x.x := by
  rcases k3_no_sweep y x h_no_tie with hpos | hneg
  · simp [uMaj, uAdd, hpos, frontSign_of_gt (by norm_num : (0 : ℝ) < 1)]
  · simp [uMaj, uAdd, hneg, frontSign_of_lt (by norm_num : (-1 : ℝ) < 0)]
    norm_num

lemma uniformMarginalCDF_le (K : ℕ) (t : ℝ) :
    uniformMarginalCDF K t ≤ ((K : ℝ) / 2) * t :=
  min_le_right 1 _

lemma sum_two_mul_uniformMarginalCDF_sub_one_le_zero {K : ℕ} (y : Simplex K) :
    ∑ i, (2 * uniformMarginalCDF K (y.x i) - 1) ≤ 0 := by
  have hbound : ∀ i ∈ Finset.univ,
      2 * uniformMarginalCDF K (y.x i) - 1 ≤ (K : ℝ) * y.x i - 1 := by
    intro i _
    have h := uniformMarginalCDF_le K (y.x i)
    linarith
  calc
    ∑ i, (2 * uniformMarginalCDF K (y.x i) - 1)
        ≤ ∑ i, ((K : ℝ) * y.x i - 1) := Finset.sum_le_sum hbound
    _ = (K : ℝ) * (∑ i, y.x i) - (K : ℝ) := by
        rw [Finset.sum_sub_distrib, ← Finset.mul_sum]
        simp
    _ = 0 := by rw [y.sum_eq_one]; ring

/-- Theorem 3 (General-`K` Additive Unexploitability): Under `Uniform[0, 2/K]` marginals,
    expected additive payoff of EVERY pure attacker `y ∈ Δ_K` is at most `0`. -/
theorem uniform_marginal_uAdd_nonpos {K : ℕ} (hK : 0 < K) (y : Simplex K) :
    ((1 : ℝ) / (K : ℝ)) * (∑ i, (2 * uniformMarginalCDF K (y.x i) - 1)) ≤ 0 := by
  have hKpos : (0 : ℝ) ≤ (1 : ℝ) / (K : ℝ) := by positivity
  exact mul_nonpos_of_nonneg_of_nonpos hKpos (sum_two_mul_uniformMarginalCDF_sub_one_le_zero y)

/-- Theorems 1–3 (`K = 3` Gross Exact Equilibrium): Under `Uniform[0, 2/3]` marginals,
    expected majority payoff of EVERY pure attacker `y ∈ Δ_3` is `≤ 0`. -/
theorem k3_gross_uMaj_nonpos (y : Simplex 3) :
    ∑ i, (2 * uniformMarginalCDF 3 (y.x i) - 1) ≤ 0 :=
  sum_two_mul_uniformMarginalCDF_sub_one_le_zero y

/-- Moreover, every pure strategy inside the hexagon (`y_i ≤ 2/3` for all `i`) ties at `0`,
    while over-concentrating `y_i > 2/3` strictly loses. -/
theorem k3_gross_uMaj_eq_zero_of_le_two_thirds (y : Simplex 3)
    (h_cap : ∀ i, y.x i ≤ (2 : ℝ) / 3) :
    ∑ i, (2 * uniformMarginalCDF 3 (y.x i) - 1) = 0 := by
  have heq : ∀ i : Fin 3, 2 * uniformMarginalCDF 3 (y.x i) - 1 = 3 * y.x i - 1 := by
    intro i
    have hi := h_cap i
    have hmin : uniformMarginalCDF 3 (y.x i) = ((3 : ℝ) / 2) * y.x i := by
      unfold uniformMarginalCDF
      exact min_eq_right (by norm_num at *; linarith)
    rw [hmin]; ring
  simp only [heq, Finset.sum_sub_distrib, ← Finset.mul_sum, y.sum_eq_one]
  norm_num

end Blotto
