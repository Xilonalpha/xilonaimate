# Audit and reproduction of the sharp-quarter note

*Internal verification, 10 December 2026. A second mathematical
reviewer has not yet signed off. This is not a Lean formalization.*

| Proof component | Check |
| --- | --- |
| Exact carry budget | Explicit operands replayed; outgoing carries are counted directly and independently checked against the change in Hamming weight. |
| Strict prefix and mantissa split | Re-audited the first-mismatch inequalities, including the exceptional antepenultimate departure at t=4. Runs over distinct products check the resulting restrictions; these runs are bounded, not a proof of exhaustivity. |
| Strict-prefix upper bound | Checked the two- and four-block cases separately, including the removed core factor, both removed outer factors, and the zero-gap carry boundary in the constructions. |
| Exact-three-quarter obstruction | Checked that phase t-1 being saturated forces any stale small step to occur at phase t. Checked that repeated gaps must include the last factor and that equal labelled choices would create a second overlap. The shared-core numerical probes supplement, but do not replace, the proof. |
| All constructive gaps | Replayed labelled chains for every allowed gap at t=4..7, and computed independent integer checks for the formulas for multiple phases. The symbolic parameters at t=100 are not a materialized chain or an exhaustive computation. |

Run, from the repository root:

    python3 xilon_equality/quarter_note_audit.py

This pins the sources and expected results by SHA-256, replays
six previous deterministic suites, and adds exact-rational
checks of the strict inequalities and a direct dense-integer
check of the constructive endpoint formulas. No theorem about
the global population bound is loaded or assumed.

## Literature scope

* [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
  supplies the carry identity and records Knuth's low-phase
  work; we do not claim those methods or classifications.
* [Clift (2011)](https://link.springer.com/article/10.1007/s00607-010-0118-8)
  and [Thurber–Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200)
  are work on structural graphs and efficient chain enumeration,
  overlapping in setup and computational methods but not cited
  as asserting the sharp interval in the note.
* [Flammenkamp's catalog of chain material](https://wwwhomes.uni-bielefeld.de/achim/addition_chain.html)
  and Clift's [four](https://additionchains.com/FourSmallStep.html)
  and [five](https://www.additionchains.com/FiveSmallStep.html)
  small-step catalogs are primary sources for fixed phases.
  No exhaustive labelled-graph crosswalk with those files
  has yet been performed. Individual examples are not claimed new.
* The scope of Clift's [formal proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md)
  is the population inequality via strict counterexamples.
  [Clift's note on exact Scholz–Brauer equality](https://www.additionchains.com/ExactScholzBrauer.pdf)
  addresses a different equality: relating the minimum chain
  lengths of an exponent and its corresponding Mersenne number.

Search covered exact and near binary-weight equality, small-step
enumeration, and carry/leading-gap formulations on 10 December 2026.
It did not identify an equivalent uniform attainable-gap result
in the checked sources. That is a scoped negative finding, not a
claim that no prior result exists. A catalog crosswalk, a deeper
archive search, and an independent mathematical review remain the
publication gates.
