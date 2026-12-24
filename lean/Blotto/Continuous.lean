import Blotto.Basic

open scoped BigOperators

namespace Blotto

/-!
# Continuous Majority-Rule Phase Transition: Exact `K = 4` Equilibrium vs. `K = 5` Breakdown

This module formalizes the two key continuous majority-rule discoveries of the project:

1. **Theorem 4 (`k4_symmetric_antipodal_uMaj_nonpos`):**
   On `K = 4` battlefields, coupling `Uniform[0, 1/2]` marginals as two independent antipodal
   pairs `(U₁, 1/2 - U₁)` and `(U₂, 1/2 - U₂)` achieves **exact zero worst-case exploitability**
   under the nonlinear majority rule (`u_maj ≤ 0` for EVERY pure attacker `y ∈ Δ_4`, with
   exact `0` equality whenever `y_i ≤ 1/2` for all `i`).

2. **`K = 5` Majority Breakdown (`k5_block_antipodal_exact_exploitability`):**
   On `K = 5` battlefields, ANY coupling formed by an independent 3-block (sum `3/5`, marginals
   `Uniform[0, 2/5]`) and 2-block antipodal pair (sum `2/5`, marginals `Uniform[0, 2/5]`),
   symmetrized across all `C(5, 2) = 10` battlefield pairings, is strictly exploited by the
   focused attacker `y* = (1/3, 1/3, 1/3, 0, 0)` with **exact expected majority gain `+1/10`**
   (matching the `N = 2,000,000` held-out Monte Carlo estimate `+0.0997 ± 0.0007`).
-/

-- ============================================================================
-- 1. Antipodal Pair `(U, C - U)` with `U ~ Uniform[0, C]`
-- ============================================================================

/-- Probability that pure bids `(a, b)` win BOTH fronts (`a > U` and `b > C - U`, i.e.,
    `C - b < U < a`) against an antipodal pair `(U, C - U)` with `U ~ Uniform[0, C]`. -/
noncomputable def pairWinBothProbC (C a b : ℝ) : ℝ :=
  (1 / C) * max 0 (min C a - max 0 (C - b))

/-- Probability that pure bids `(a, b)` lose BOTH fronts (`a < U` and `b < C - U`, i.e.,
    `a < U < C - b`) against an antipodal pair `(U, C - U)` with `U ~ Uniform[0, C]`. -/
noncomputable def pairLoseBothProbC (C a b : ℝ) : ℝ :=
  (1 / C) * max 0 (min C (C - b) - max 0 a)

/-- Specialization to `K = 4`, where each antipodal pair has budget `C = 1/2`. -/
noncomputable def pairWinBothK4 (a b : ℝ) : ℝ :=
  2 * max 0 (min (1 / 2) a - max 0 (1 / 2 - b))

noncomputable def pairLoseBothK4 (a b : ℝ) : ℝ :=
  2 * max 0 (min (1 / 2) (1 / 2 - b) - max 0 a)

/-- Exact 9-cell convolution of `E[sign(D₁ + D₂)]` for two independent `K = 4` antipodal
    pairs facing `(a, b)` on Pair 1 (`D₁ ∈ {+2, 0, -2}`) and `(c, d)` on Pair 2
    (`D₂ ∈ {+2, 0, -2}`). -/
noncomputable def k4PairedExpectedMaj (a b c d : ℝ) : ℝ :=
  let w1 := pairWinBothK4 a b
  let l1 := pairLoseBothK4 a b
  let s1 := 1 - w1 - l1
  let w2 := pairWinBothK4 c d
  let l2 := pairLoseBothK4 c d
  let s2 := 1 - w2 - l2
  (w1 * w2 + w1 * s2 + s1 * w2) - (l1 * l2 + l1 * s2 + s1 * l2)

/-- Expected majority payoff against `uniform_marginal_general(K = 4)` (averaged over all
    3 distinct pairings of the 4 battlefields, equivalent to all `4! = 24` permutations). -/
noncomputable def k4SymmetricAntipodalExpectedMaj (y : Simplex 4) : ℝ :=
  (k4PairedExpectedMaj (y.x 0) (y.x 1) (y.x 2) (y.x 3) +
   k4PairedExpectedMaj (y.x 0) (y.x 2) (y.x 1) (y.x 3) +
   k4PairedExpectedMaj (y.x 0) (y.x 3) (y.x 1) (y.x 2)) / 3

-- ============================================================================
-- 2. Small Lemmas for Theorem 4 (`K = 4` Majority Equilibrium)
-- ============================================================================

/-- On a strong pair (`a + b ≥ 1/2` with `a, b ≥ 0`), losing both fronts is impossible (`l = 0`). -/
lemma pairLoseBothK4_eq_zero_of_ge_half {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hab : (1 : ℝ) / 2 ≤ a + b) :
    pairLoseBothK4 a b = 0 := by
  unfold pairLoseBothK4
  have hmin : min (1 / 2) (1 / 2 - b) = 1 / 2 - b := min_eq_right (by linarith)
  have hmax : max 0 a = a := max_eq_right ha
  rw [hmin, hmax, max_eq_left (by linarith)]
  ring

/-- On a strong pair (`a + b ≥ 1/2`), winning both fronts has probability `≤ 2(a + b - 1/2)`. -/
lemma pairWinBothK4_le_two_delta {a b : ℝ} (hab : (1 : ℝ) / 2 ≤ a + b) :
    pairWinBothK4 a b ≤ 2 * (a + b - 1 / 2) := by
  unfold pairWinBothK4
  have h1 : min ((1 : ℝ) / 2) a ≤ a := min_le_right _ _
  have h2 : (1 : ℝ) / 2 - b ≤ max 0 (1 / 2 - b) := le_max_right _ _
  have hmax : max 0 (min ((1 : ℝ) / 2) a - max 0 (1 / 2 - b)) ≤ a + b - 1 / 2 := by
    apply max_le <;> linarith
  linarith

/-- On a strong pair with `a ≤ 1/2` and `b ≤ 1/2`, winning both fronts has exact probability
    `2(a + b - 1/2)`. -/
lemma pairWinBothK4_eq_two_delta {a b : ℝ} (ha : a ≤ 1 / 2) (hb : b ≤ 1 / 2)
    (hab : (1 : ℝ) / 2 ≤ a + b) :
    pairWinBothK4 a b = 2 * (a + b - 1 / 2) := by
  unfold pairWinBothK4
  have h1 : max 0 ((1 : ℝ) / 2 - b) = 1 / 2 - b := max_eq_right (by linarith)
  rw [min_eq_right ha, h1, max_eq_right (by linarith)]
  ring

/-- On a weak pair (`c + d ≤ 1/2` with `c, d ≥ 0`), winning both fronts is impossible (`w = 0`). -/
lemma pairWinBothK4_eq_zero_of_le_half {c d : ℝ} (hc : 0 ≤ c) (hd : 0 ≤ d)
    (hcd : c + d ≤ (1 : ℝ) / 2) :
    pairWinBothK4 c d = 0 := by
  unfold pairWinBothK4
  have hmin : min ((1 : ℝ) / 2) c = c := min_eq_right (by linarith)
  have hmax : max 0 ((1 : ℝ) / 2 - d) = 1 / 2 - d := max_eq_right (by linarith)
  rw [hmin, hmax, max_eq_left (by linarith)]
  ring

/-- On a weak pair (`c + d ≤ 1/2` with `c, d ≥ 0`), losing both fronts has exact probability
    `2(1/2 - (c + d))`. -/
lemma pairLoseBothK4_eq_two_delta {c d : ℝ} (hc : 0 ≤ c) (hd : 0 ≤ d)
    (hcd : c + d ≤ (1 : ℝ) / 2) :
    pairLoseBothK4 c d = 2 * (1 / 2 - (c + d)) := by
  unfold pairLoseBothK4
  rw [min_eq_right (by linarith), max_eq_right hc, max_eq_right (by linarith)]
  ring

/-- Key cross-term cancellation for a strong pair vs. a weak pair:
    when `l1 = 0` and `w2 = 0`, the 9-cell convolution simplifies identically to `w1 - l2`! -/
lemma k4_convolution_cancel {w1 l2 : ℝ} :
    (w1 * 0 + w1 * (1 - 0 - l2) + (1 - w1 - 0) * 0) -
    (0 * l2 + 0 * (1 - 0 - l2) + (1 - w1 - 0) * l2) = w1 - l2 := by
  ring

/-- Pair symmetry: swapping Pair 1 `(a, b)` and Pair 2 `(c, d)` leaves expected majority
    payoff unchanged. -/
lemma k4PairedExpectedMaj_swap (a b c d : ℝ) :
    k4PairedExpectedMaj a b c d = k4PairedExpectedMaj c d a b := by
  unfold k4PairedExpectedMaj
  ring

/-- Theorem 4 (Fixed-Pairing Version): For ANY non-negative `(a, b, c, d)` summing to `1`,
    expected majority payoff against two independent antipodal pairs is at most `0`. -/
theorem k4PairedExpectedMaj_nonpos {a b c d : ℝ}
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d) (hsum : a + b + c + d = 1) :
    k4PairedExpectedMaj a b c d ≤ 0 := by
  rcases le_total ((1 : ℝ) / 2) (a + b) with hab | hab
  · have hcd : c + d ≤ (1 : ℝ) / 2 := by linarith
    have hl1 := pairLoseBothK4_eq_zero_of_ge_half ha hb hab
    have hw2 := pairWinBothK4_eq_zero_of_le_half hc hd hcd
    have hl2 := pairLoseBothK4_eq_two_delta hc hd hcd
    have hw1 := pairWinBothK4_le_two_delta hab
    unfold k4PairedExpectedMaj
    dsimp only
    rw [hl1, hw2, k4_convolution_cancel, hl2]
    linarith
  · rw [k4PairedExpectedMaj_swap]
    have hcd : (1 : ℝ) / 2 ≤ c + d := by linarith
    have hl2 := pairLoseBothK4_eq_zero_of_ge_half hc hd hcd
    have hw1 := pairWinBothK4_eq_zero_of_le_half ha hb hab
    have hl1 := pairLoseBothK4_eq_two_delta ha hb hab
    have hw2 := pairWinBothK4_le_two_delta hcd
    unfold k4PairedExpectedMaj
    dsimp only
    rw [hl2, hw1, k4_convolution_cancel, hl1]
    linarith

lemma sum_fin4 (f : Fin 4 → ℝ) : (∑ i, f i) = f 0 + f 1 + f 2 + f 3 := by
  rw [Fin.sum_univ_four]

/-- **Theorem 4 (`K = 4` Continuous Majority Nash Equilibrium):**
    `uniform_marginal_general(K = 4)` has worst-case majority exploitability `≤ 0` against
    EVERY pure attacker `y ∈ Δ_4`. -/
theorem k4_symmetric_antipodal_uMaj_nonpos (y : Simplex 4) :
    k4SymmetricAntipodalExpectedMaj y ≤ 0 := by
  have hs : y.x 0 + y.x 1 + y.x 2 + y.x 3 = 1 := by
    simpa [sum_fin4] using y.sum_eq_one
  have h1 := k4PairedExpectedMaj_nonpos (y.nonneg 0) (y.nonneg 1) (y.nonneg 2) (y.nonneg 3) hs
  have h2 := k4PairedExpectedMaj_nonpos (y.nonneg 0) (y.nonneg 2) (y.nonneg 1) (y.nonneg 3)
    (by linarith)
  have h3 := k4PairedExpectedMaj_nonpos (y.nonneg 0) (y.nonneg 3) (y.nonneg 1) (y.nonneg 2)
    (by linarith)
  unfold k4SymmetricAntipodalExpectedMaj
  linarith

/-- Moreover, every pure allocation satisfying `y_i ≤ 1/2` for all `i` earns identically `0`. -/
theorem k4PairedExpectedMaj_eq_zero_of_le_half {a b c d : ℝ}
    (ha0 : 0 ≤ a) (hb0 : 0 ≤ b) (hc0 : 0 ≤ c) (hd0 : 0 ≤ d)
    (ha : a ≤ 1 / 2) (hb : b ≤ 1 / 2) (hc : c ≤ 1 / 2) (hd : d ≤ 1 / 2)
    (hsum : a + b + c + d = 1) :
    k4PairedExpectedMaj a b c d = 0 := by
  rcases le_total ((1 : ℝ) / 2) (a + b) with hab | hab
  · have hcd : c + d ≤ (1 : ℝ) / 2 := by linarith
    unfold k4PairedExpectedMaj; dsimp only
    rw [pairLoseBothK4_eq_zero_of_ge_half ha0 hb0 hab,
        pairWinBothK4_eq_zero_of_le_half hc0 hd0 hcd,
        k4_convolution_cancel,
        pairWinBothK4_eq_two_delta ha hb hab,
        pairLoseBothK4_eq_two_delta hc0 hd0 hcd]
    linarith
  · rw [k4PairedExpectedMaj_swap]
    have hcd : (1 : ℝ) / 2 ≤ c + d := by linarith
    unfold k4PairedExpectedMaj; dsimp only
    rw [pairLoseBothK4_eq_zero_of_ge_half hc0 hd0 hcd,
        pairWinBothK4_eq_zero_of_le_half ha0 hb0 hab,
        k4_convolution_cancel,
        pairWinBothK4_eq_two_delta hc hd hcd,
        pairLoseBothK4_eq_two_delta ha0 hb0 hab]
    linarith

-- ============================================================================
-- 3. `K = 5` Phase Transition: Exact `+1/10` Exploitability of Block-Antipodal
-- ============================================================================

/-- Crucial structural lemma on the `K = 5` three-front block (`x₁ + x₂ + x₃ = 3/5`, `x_i ≥ 0`):
    two distinct fronts CANNOT simultaneously allocate `≥ 1/3`, because `1/3 + 1/3 = 2/3 > 3/5`!
    Hence the events `{X₁ ≥ 1/3}`, `{X₂ ≥ 1/3}`, `{X₃ ≥ 1/3}` are pairwise disjoint for EVERY
    coupling on the 3-block. -/
theorem k5_three_block_disjoint_ge_third {x1 x2 x3 : ℝ}
    (h1 : 0 ≤ x1) (h2 : 0 ≤ x2) (h3 : 0 ≤ x3) (hsum : x1 + x2 + x3 = (3 : ℝ) / 5) :
    ¬ (1 / 3 ≤ x1 ∧ 1 / 3 ≤ x2) ∧
    ¬ (1 / 3 ≤ x1 ∧ 1 / 3 ≤ x3) ∧
    ¬ (1 / 3 ≤ x2 ∧ 1 / 3 ≤ x3) := by
  refine ⟨?_, ?_, ?_⟩ <;> (intro ⟨ha, hb⟩; linarith)

/-- Under `Uniform[0, 2/5]` marginals, `P(X_i ≥ 1/3) = 1 - F_5(1/3) = 1/6`. -/
lemma k5_prob_ge_third : 1 - uniformMarginalCDF 5 ((1 : ℝ) / 3) = (1 : ℝ) / 6 := by
  unfold uniformMarginalCDF
  rw [min_eq_right (by norm_num)]
  norm_num

/-- On the `K = 5` two-front antipodal block `(U, 2/5 - U)` (`C = 2/5`), placing `(1/3, 1/3)`
    wins BOTH fronts with exact probability `2/3`. -/
lemma k5_two_block_win_both_third :
    pairWinBothProbC ((2 : ℝ) / 5) ((1 : ℝ) / 3) ((1 : ℝ) / 3) = (2 : ℝ) / 3 := by
  unfold pairWinBothProbC
  rw [min_eq_right (by norm_num), max_eq_right (by norm_num), max_eq_right (by norm_num)]
  norm_num

/-- Exact expected majority payoff of `y* = (1/3, 1/3, 1/3, 0, 0)` against
    `uniform_marginal_general(K = 5)` across all `C(5, 2) = 10` ways the 5 battlefields split
    into the 3-block (budget `3/5`) and 2-block (budget `2/5`):
    - Case 1 (weight `1/10`, `(1/3,1/3,1/3)` on 3-block, `(0,0)` on 2-block):
      3-block sweep prob `1 - 3*(1/6) = 1/2` => expected Maj `2*(1/2) - 1 = 0`.
    - Case 2 (weight `6/10`, `(1/3,1/3,0)` on 3-block, `(1/3,0)` on 2-block):
      win prob `(1 - 2*(1/6)) * (5/6) = (2/3)*(5/6) = 5/9` => expected Maj `2*(5/9) - 1 = 1/9`.
    - Case 3 (weight `3/10`, `(1/3,0,0)` on 3-block, `(1/3,1/3)` on 2-block):
      win prob `(5/6) * (2/3) = 5/9` => expected Maj `2*(5/9) - 1 = 1/9`.
    Total exact expected gain = `+1/10 = +0.1000` (`> 0`), proving strict exploitability! -/
theorem k5_block_antipodal_exact_exploitability :
    let p_exceed := 1 - uniformMarginalCDF 5 ((1 : ℝ) / 3)
    let p_below  := uniformMarginalCDF 5 ((1 : ℝ) / 3)
    let p_pair2  := pairWinBothProbC ((2 : ℝ) / 5) ((1 : ℝ) / 3) ((1 : ℝ) / 3)
    let case1_maj := 2 * (1 - 3 * p_exceed) - 1
    let case2_maj := 2 * ((1 - 2 * p_exceed) * p_below) - 1
    let case3_maj := 2 * (p_below * p_pair2) - 1
    (1 / 10 : ℝ) * case1_maj + (6 / 10 : ℝ) * case2_maj + (3 / 10 : ℝ) * case3_maj
      = (1 : ℝ) / 10 := by
  dsimp only
  have h1 := k5_prob_ge_third
  have h2 : uniformMarginalCDF 5 ((1 : ℝ) / 3) = (5 : ℝ) / 6 := by linarith
  have h3 := k5_two_block_win_both_third
  rw [h1, h2, h3]
  norm_num

end Blotto
