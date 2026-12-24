import Blotto.Basic
import Blotto.Continuous
import Blotto.Discrete

/-!
# Final Axiom Audit (`#print axioms`)

Verifies that every main theorem across `Basic`, `Continuous`, and `Discrete` relies strictly on
standard Lean 4 foundational axioms (`propext`, `Classical.choice`, `Quot.sound`,
`Lean.ofReduceBool`) and NEVER on `sorryAx`.
-/

#print axioms Blotto.uMaj_antisymm
#print axioms Blotto.uMaj_self_zero
#print axioms Blotto.s3_ones_is_pure_nash
#print axioms Blotto.no_pure_nash_k3_discrete
#print axioms Blotto.k3_no_sweep
#print axioms Blotto.k3_uMaj_eq_three_mul_uAdd
#print axioms Blotto.uniform_marginal_uAdd_nonpos
#print axioms Blotto.k3_gross_uMaj_nonpos
#print axioms Blotto.k3_gross_uMaj_eq_zero_of_le_two_thirds
#print axioms Blotto.k4_symmetric_antipodal_uMaj_nonpos
#print axioms Blotto.k5_three_block_disjoint_ge_third
#print axioms Blotto.k5_block_antipodal_exact_exploitability
#print axioms Blotto.mem_allComps_of_length_sum
#print axioms Blotto.k3_s6_exact_nash
#print axioms Blotto.k3_s10_exact_nash
#print axioms Blotto.k5_s6_add_and_maj_equilibria_disjoint
