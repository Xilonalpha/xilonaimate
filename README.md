# XILONAI: A partial result at nine small steps

**Research snapshot · 9 December 2026 · Xilonalpha**

XILONAI studies the Knuth–Stolarsky conjecture for addition chains. We prove a sharp 512-bit bound at nine effective small steps for a family of products of binary binomials. We also maintain a reproducible ledger for a separate, restricted search over reduced graphs. **The unrestricted nine-small-step case is not settled by this project.**

## The theorem
For positive integers $r_1,\ldots,r_m$, let $P=\prod_i(1+2^{r_i})$ and $R=\sum_i r_i$. Define $s^*=m+R-\lfloor\log_2 P\rfloor$ and let $v(P)$ count binary 1s. If $0\le s^*\le9$, then $v(P)\le2^{s^*}$.
The certificate accounts for arbitrarily large exponents: a monotone upper bound on the normalized product rules out an entire infinite tail at each branch. The verifier uses exact rational arithmetic and does not import the generator or invoke an SMT solver. The case $s^*=9$ has 1,272 certificate nodes. Equality is attained by $P=2^{512}-1=\prod_{j=0}^{8}(1+2^{2^j})$.

## Reproduce the theorem

```sh
cd proof
python3 verify_binomial.py
```

Expected: `total_nodes = 1272`, `m11_nodes = 79`, and a positive control with 524 additions, nine small steps, and 512 binary 1s. Use Python 3.10+ without `-O` (the checks use assertions). See the [technical note](proof/NOTE.md) for the argument and [reproduction guide](REPRODUCE.md) for graph results and archived runs.

## Graph search: a separate result

Within an inventory of 30,639 reduced configurations with **11 operations after deleting consecutive doublings**, the checkpoint records **28,189 exclusions without assuming Clift's reported check through eight**, leaving **2,450**. Under that separate premise, another 8 are excluded, leaving 2,442. The input inventory comes from a historical filter pipeline; the tally is not a census of all nine-small-step chains. A feasible relaxed instance is not a counterexample; a timed-out run is not an exclusion.

The tracked class with a three-power factor and a return to the root is closed (**393/393**). The latest checkpoint verifies **8** further configurations using conditional fractional remainders and a wider range of integer-prefix widths. The 2,450 survivors comprise 2,292 latest-operand and 158 other graphs, including 310 with exactly two mixed additions. See [the certificate manifest and replay](xilon_fraction_state/README.md), which also documents a separately tested scoring primitive for relative-exponent blocks.

## Prior work and attribution

* Neill Clift, [Addition Chains](https://additionchains.com/): background and reported computational check through eight small steps.
* Neill Clift, [2023 formulation of the binary-product subproblem](https://mathoverflow.net/questions/456657/can-the-ideas-of-convex-optimization-be-used-to-prove-a-bound).
* Edward G. Thurber, [The Scholz–Brauer problem on addition chains](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf), Pacific J. Math. 49 (1973): 229–242.

This is a research note with computational certificates, not a peer-reviewed publication or a confirmed priority claim.

