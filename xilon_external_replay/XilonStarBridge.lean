import StarInterval
import Mathlib.Tactic.NormNum

-- Consequence of Clift et al.'s external star theorem.
theorem xilon_star_nine_step_bound (a : Nat → Nat) (r : Nat) (start : a 0 = 1)
    (steps : ∀ i, i < r → ∃ j, j ≤ i ∧ a (i + 1) = a i + a j)
    (small : r - (a r).log2 = 9) :
    KS.Propagation.population (a r) ≤ 512 := by
  have bound := KS.StarInterval.star_population a r start steps
  rw [small] at bound
  norm_num at bound
  exact bound

#print axioms xilon_star_nine_step_bound
