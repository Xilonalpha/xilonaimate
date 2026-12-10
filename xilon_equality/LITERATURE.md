# Literature audit, 10 December 2026

**Question.** Uniform structural characterization of sharp equality
and small absolute deficit $2^s-\nu(n)$, not verification of the
inequality or enumeration at a fixed $s$. Also distinguish endpoint
classification from classification of all optimal chains, which is a
stronger demand.

| Primary source | What it establishes or records | What not to infer |
|---|---|---|
| [Thurber, *The Scholz–Brauer problem on addition chains* (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf) | Exact addition-carry identity; restates Knuth's four binary families for weight four and two small steps (Theorem C); proves the three-small-step upper bound. | Neither the carry identity nor the four-bit classification is new. |
| [Flammenkamp's reduced three-small-step data](https://additionchains.com/3.txt) and [Clift's enumeration account](https://additionchains.com/SmallStepEnumeration.html) | Endpoint catalog for $s\le3$, including extremal rows. | A list of endpoint sets is not a classification of every predecessor history. |
| Clift's [four-small-step](https://www.additionchains.com/FourSmallStep.html) and [five-small-step](https://www.additionchains.com/FiveSmallStep.html) catalogs | Explicit computational endpoint catalogs at fixed $s$; the latter includes weights 32, 31 and 30. | Do not advertise novelty for raw small-$s$ enumeration or count convex entries as individual integers/chains. |
| [Thurber and Clift, *Addition chains, vector chains, and efficient computation* (2021)](https://doi.org/10.1016/j.disc.2020.112200) | Tight search/pruning and reduction methods for minimal-chain computation, with references to prior work. | Computing sample optimal chains is useful for checks, not a uniform characterization. |
| [Clift's public Lean theorem](https://raw.githubusercontent.com/NeillClift/knuth-stolarsky/main/KnuthStolarsky.lean), [proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md), [manuscript](https://github.com/NeillClift/knuth-stolarsky/blob/main/manuscript/KS-Full-Proof.pdf) | Unrestricted universal inequality. The guide reduces a minimal *strict violation* to special forms and checks obstruction traces. Public [Lean CI](https://github.com/NeillClift/knuth-stolarsky/actions/runs/48423127548) passed for the December 9 publication commit. | A counterexample minimizer is not an extremizer. The obstruction traces are not a list of equality cases. No classifier for equality or near equality was located in those materials. |
| [Altman, *Internal structure of addition chains: Well-ordering*](https://www.sciencedirect.com/science/article/am/pii/S0304397517308666) | Studies real defect $\ell(n)-\log_2 n$ and stability under doubling. | That defect is not the fixed absolute Hamming deficit $2^s-\nu(n)$. |
| [Masierak, *Effective Stabilization of Shortest Addition Chains under Repeated Doubling*](https://arxiv.org/abs/2611.37265) | Effective bounds for delayed stabilization by repeated doubling; points to the small-$s$ catalogs. | Equality in a stabilization-delay bound is not general Knuth–Stolarsky saturation. |

Within the sources audited I did not locate a uniform unrestricted
structural characterization of sharp equality and small absolute
deficit. A negative search result is **not** a priority claim.
In particular, the product-class proofs should be compared with work
on distinct subset sums and binary carry propagation before claiming
originality. Also, although appending a literal doubling can preserve
an attained small-step budget, dividing an arbitrary even extremizer
by two is not a valid general reduction: see [Clift's discussion of
$\ell(2n)\le\ell(n)$](https://additionchains.com/).
