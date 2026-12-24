# Lean 4 Formal Verification (`Blotto`)

Machine-checked formal proofs (Lean `v4.37.1` + `Mathlib4`, **zero `sorry`**, verified solely against the three standard axioms `[propext, Classical.choice, Quot.sound]`) covering the core game-theoretic definitions, continuous equilibria, phase transitions, and exact discrete rational certificates of this repository.

## Modules & Verified Theorems

### 1. [`Blotto/Basic.lean`](Blotto/Basic.lean) — Game Model, Pure-Strategy Threshold & `K = 3` Equivalence
- `frontSign_antisymm`, `netMargin_antisymm`, `uAdd_antisymm`, `uMaj_antisymm` — Skew-symmetry of single-front, additive, and majority payoffs.
- `uMaj_self_zero` — Formal proof that `u_maj(x, x) = 0` for *every* allocation `x`, establishing why self-play `E[u(σ, σ)] = 0` tests cannot certify Nash equilibria.
- `s3_ones_is_pure_nash` & `no_pure_nash_k3_discrete` — Sharp pure-strategy boundary on `K = 3`: at `S = 3`, `(1, 1, 1)` *is* a pure Nash equilibrium, whereas for **all `S ≥ 4`** no pure-strategy Nash equilibrium exists (proved constructively via `exists_weak_pair` and `beats_on_two_fronts_*`).
- `k3_no_sweep` & `k3_uMaj_eq_three_mul_uAdd` — Lemma 1: with equal unit budgets and no tied fronts on `K = 3`, `3-0` sweeps are impossible and `u_maj = 3 * u_add`.
- `uniform_marginal_uAdd_nonpos` — Theorem 3: `Uniform[0, 2/K]` single-front marginals guarantee `≤ 0` expected additive payoff against every pure attacker `y ∈ Δ_K` for all `K > 0`.
- `k3_gross_uMaj_nonpos` & `k3_gross_uMaj_eq_zero_of_le_two_thirds` — Theorems 1–3: unexploitability of Gross's `Uniform[0, 2/3]` equilibrium on `K = 3`.

### 2. [`Blotto/Continuous.lean`](Blotto/Continuous.lean) — `K = 4` Majority Equilibrium & `K = 5` Phase Transition
- `k4PairedExpectedMaj_nonpos` & `k4_symmetric_antipodal_uMaj_nonpos` — **Theorem 4**: On `K = 4` battlefields, two independent antipodal pairs `(U₁, 1/2 - U₁)` and `(U₂, 1/2 - U₂)` achieve exact `0` worst-case exploitability under the nonlinear majority rule via quadratic cross-term cancellation (`k4_convolution_cancel`).
- `k5_three_block_disjoint_ge_third` & `k5_block_antipodal_exact_exploitability` — On `K = 5` battlefields, any `(3-block + 2-block)` coupling of `Uniform[0, 2/5]` marginals is strictly exploited by `y* = (1/3, 1/3, 1/3, 0, 0)` with **exact expected majority gain `+1/10 = +0.1000`** (matching our `N = 2,000,000` held-out Monte Carlo estimate `+0.0997 ± 0.0007`).

### 3. [`Blotto/Discrete.lean`](Blotto/Discrete.lean) — Exact Kernel-Checked Rational & Farkas Certificates
- `mem_allComps_of_length_sum` — Inductive completeness theorem proving `allComps K S` enumerates *every* valid allocation of `S` integer troops across `K` battlefields (`DiscreteAlloc K S`).
- `k3_s6_exact_nash` & `k3_s10_exact_nash` — Exact integer/rational Nash equilibrium certificates for `(K = 3, S = 6)` and `(K = 3, S = 10)` verified across all pure opponent allocations with zero floating-point rounding.
- `k5_s6_add_and_maj_equilibria_disjoint` — Exact Farkas dual proof over `ℚ` across all `210` pure allocations of `(K = 5, S = 6)` proving `Eq(add) ∩ Eq(maj) = ∅`: *every* additive Nash equilibrium (even asymmetric!) suffers worst-case majority exploitability `≥ 1/40 > 0`.

### 4. [`Blotto/AxiomCheck.lean`](Blotto/AxiomCheck.lean) — `#print axioms` Audit
Prints the foundational axioms of all 16 major theorems during `lake build`.

## Building Locally

```powershell
cd lean
lake exe cache get   # downloads precompiled Mathlib .olean cache
lake build           # verifies all proofs and prints axiom audit
```
