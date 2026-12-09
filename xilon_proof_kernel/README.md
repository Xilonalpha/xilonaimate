# Relative-exponent proof kernel

This checker validates a proof tree for a specified graph, rise schedule
and terminal binary-weight threshold. It is independent of the affine
cell search in `xilon_commute`: it builds arithmetic from its own
doubling-run and exponent-gap variables and does not run Z3. The included
three-leaf pilot excludes weight 3 for the two-pure-step profile with
rise bits 0 and 1. It is **not** a certificate for any one of the
2,448 open eleven-operation graphs, much less all nine-small-step chains.
No graph exclusion is counted from this pilot.

## What the proof must certify

1. **Coverage.** A tree splits an integer affine form (F) into
   (F\ge0) and (-F-1\ge0). Both children are compulsory and their
   union covers the parent region, including unbounded shifts.
2. **Diophantine bounds.** A recorded nonnegative integer combination
   of known inequalities must derive the stated bound. An optional
   exact divisibility check permits division of all variable
   coefficients and flooring the constant. With integer variables
   this is a sound rounding cut. A constant negative row proves an
   empty region.
3. **Block arithmetic.** A weight or sign leaf must list every
   exponent form of the independently reconstructed polynomial in
   some order. Adjacent small gaps require both affine bounds for the
   stated exact value. Every large gap requires a proved separation.
   The checker computes each block's carries with exact integer
   arithmetic. A positive sum's digit weights add over separated
   blocks; a signed sum takes the sign of its highest nonzero block.
4. **Sign witnesses.** A sign-envelope leaf proves an upper exponent
   bound on each positive term and a lower exponent bound on each
   negative term. Exact block arithmetic computes the resulting
   sign. A contradiction with the required order or leading level is
   accepted only with the appropriate strictness.

Let (M) be the sum of absolute coefficients. With a separated gap
greater than (\lceil\log_2 M\rceil), every lower term together has
absolute value strictly less than the smallest power in the upper
block. A carry cannot cross this gap for a nonnegative sum. For a signed
sum, a nonzero upper block dominates the lower part even after internal
cancellation. This is the reason no numerical truncation of shifts is
required in the checker.

The checker builds the normalized expressions from the current reduced
peak's level. If an operand uses the latest reduced source, that
source's larger copy must be the full peak: two smaller copies cannot
produce a strict increase. If both operands are older, the preceding
doubling run must be empty. For a pure latest-source operation, the
other copy cannot also be the peak, since the operation would then be
one of the consecutive doublings removed by the reduction. These are
necessary constraints, not assumptions that every solution is realizable.

## Reproduce the pilot

From the repository root:

```sh
python3 xilon_proof_kernel/check.py xilon_proof_kernel/pilot_certificate.json
(cd xilon_proof_kernel && python3 -m unittest -v test_kernel)
```

The generator `build_pilot.py` is optional and is not imported by the
checker. For the pilot, split independently on each of the two pure
gaps being at least two. Each such branch has normalized product at
most ( (1+1/2)(1+1/4)=15/8<2 ), incompatible with the required
final rise. Both gaps must therefore be one, and the remaining product
is the integer 9 up to a binary shift, of weight two. This gives
a separate elementary verification of the pilot. Tests also reject
a missing half of a split, an invalid gap proof, omitted terms, a
wrong target and invalid integer rounding.

The checker verifies coverage of any accepted certificate tree for its
given graph. It does not **generate** complete trees across the recorded
graphs. The next step is to translate shared invalid-prefix regions into
these certificates, cache them by the colored prefix, and validate a
branch-closure strategy for a whole remaining graph.

## Method references

- [Neill Clift, *The Crouton Algorithm for Optimal Addition Chains*](https://additionchains.com/crouton.pdf): vector suffixes and exact lower-bound search for addition chains.
- [Cheung, Gleixner and Steffy, *Verifying Integer Programming Results*](https://arxiv.org/abs/1611.08832): independently checkable proof records and exact linear inferences.
- [Chvátal, *Edmonds polytopes and a hierarchy of combinatorial problems*](https://doi.org/10.1016/0012-365X(73)90167-2): exact integer-rounding cuts.

See [structural symmetries](SYMMETRIES.md) and [coverage audit](COVERAGE.md)
for independent work on graph families and on the limits of the
current inventory. The reported external proof of the general
conjecture is a separate verification question, not an XILONAI claim.
