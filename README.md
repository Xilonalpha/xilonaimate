# XILONAI: A partial result at nine small steps

**Research snapshot · 9 December 2026 · Xilonalpha**

XILONAI studies the Knuth–Stolarsky conjecture for addition chains. We prove a sharp 512-bit bound at nine effective small steps for a family of products of binary binomials. We also maintain a reproducible ledger for a separate, restricted search over reduced graphs. **The unrestricted nine-small-step case is not settled by this project.**

## The theorem
For positive integers $r_1,\ldots,r_m$, let $P=\prod_i(1+2^{r_i})$ and $R=\sum_i r_i$. Define $s^*=m+R-\lfloor\log_2 P\rfloor$ and let $v(P)$ count binary 1s. If $0\le s^*\le9$, then $v(P)\le2^{s^*}$.
For positive integers (r_1,ldots,r_m), let (P=prod_i(1+2^{r_i})), (R=sum_i r_i), and (s^*=m+R-lfloorlog_2 Pfloor). Write (v(P)) for the number of 1s in the binary expansion. If (0le s^*le9), then (v(P)le2^{s^*}).
The certificate accounts for arbitrarily large exponents: a monotone upper bound on the normalized product rules out an entire infinite tail at each branch. The verifier uses exact rational arithmetic and does not import the generator or invoke an SMT solver. The case $s^*=9$ has 1,272 certificate nodes. Equality is attained by $P=2^{512}-1=\prod_{j=0}^{8}(1+2^{2^j})$.
The certificate accounts for arbitrarily large exponents: a monotone upper bound on the normalized product rules out an entire infinite tail at each branch. The verifier uses exact rational arithmetic and does not import the generator or invoke an SMT solver. The case (s^*=9) has 1,272 certificate nodes. Equality is attained by (P=2^{512}-1=prod_{j=0}^{8}(1+2^{2^j})).

## Graph search: a separate result

Within an inventory of 30,639 reduced configurations with **11 operations after deleting consecutive doublings**, the checkpoint records **9,426 exclusions without assuming Clift's reported check through eight**, leaving **21,213**. Under that separate premise, another 485 are excluded, leaving 20,728. The input inventory comes from a historical filter pipeline; the tally is not a census of all nine-small-step chains. A feasible relaxed instance is not a counterexample; a timed-out run is not an exclusion.

## Prior work and attribution

* Neill Clift, [Addition Chains](https://additionchains.com/): background and reported computational check through eight small steps.
* Neill Clift, [2023 formulation of the binary-product subproblem](https://mathoverflow.net/questions/456657/can-the-ideas-of-convex-optimization-be-used-to-prove-a-bound).
* Edward G. Thurber, [The Scholz–Brauer problem on addition chains](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf), Pacific J. Math. 49 (1973): 229–242.

This is a research note with computational certificates, not a peer-reviewed publication or a confirmed priority claim.
