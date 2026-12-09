import KnuthStolarsky
import Mathlib.Tactic.NormNum

-- Consequence of the external general theorem, not an XILONAI proof.
theorem xilon_nine_step_bound {n r : Nat} {a : Nat → Nat}
    (chain : KS.Endpoint.SiteChain n r a)
    (small : r - n.log2 = 9) :
    KS.Propagation.population n ≤ 512 := by
  have bound := KS.population_le_small_steps chain
  rw [small] at bound
  norm_num at bound
  exact bound

#print axioms KS.knuth_stolarsky
#print axioms KS.population_le_small_steps
#print axioms xilon_nine_step_bound
