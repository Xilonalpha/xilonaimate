# Consecutive-phase operands: classification of large leading gaps

Consider the first rise which is not an immediate doubling in
a labelled chain. Its operands are A from phase t and R from
phase t-1; t counts small steps. Write N=2^t, M=N/2, d=N-weight(B)
for B=A+R, and g=lambda(A)-lambda(R), where lambda is the
leading binary exponent. Normalize both values by the power of
two dividing A (so R may be expressed using relative negative
columns). Let D=2^M-1.

**Theorem.** For t>=3 and d in {0,1}, if g>=M/2+2, then necessarily
g<=M-1, d=0 and the normalized inputs are exactly

    A = D(1+2^h),    R = D 2^(h-g),    h >= M+g.

Conversely every such pair occurs in a legal chain. At t=3 the same
classification also holds for g=3 (one below the displayed threshold).
This theorem does not cover earlier-phase operands or smaller gaps.

## The prefix shape forced by the transport budget

Before B the prefix gives weight(A)<=N and weight(R)<=M; write
their deficits as e_A and e_R. With C outgoing binary carries,

    C = M+d-e_A-e_R >= g+1.

The inequality holds because the carry must travel from the
leading level of R through that of A. Thus g<=M. To reach the
next level, the mantissa of A must be greater than 2-2^(1-g):
the mantissa contribution of R at A's level is less than
2^(1-g). In particular A has at least g leading ones.

When g>=M/2+2, the budget yields e_A<M/2=N/4.
[Prefix rigidity](PROOFS.md) gives a pure product of t factors
for the odd part of A. No factor gap repeats, since a repeated
pair would give N/4 disjoint collision pairs. By the
[leading-run proof](HALF_SHIFT.md), if the sorted gaps depart
from the greedy list before the last position, their leading
run is at most M/2+1 (the penultimate departure gives this
bound, and an earlier one gives at most M/2). Hence the sorted
gaps consist of the dyadic list for D and one last gap h>=M.
Their disjoint supports show A is saturated. The odd part
of R is the product with one actual chronological factor
of gap j removed: phase t-1 has a single base and only its
literal shifts, and the phase-t small step uses two such shifts.
Thus R is saturated as well.

For t=3, g=3 the budget gives e_A<=1, hence purity and distinct
gaps as before. A mantissa above 7/4 forces the first two sorted
gaps to be 1 and 2, except possibly the list 1,3,4: without 1
the product of normalized factors is at most (5/4)(9/8)(17/16);
with 1 but without 2, unless the tail is 3,4, it is at most
(3/2)(9/8)(33/32). Both bounds are below 7/4. The list
1,3,4 gives A=459 of weight 6, contrary to e_A<=1.
So the same shape follows at this additional boundary.

## Classify the carry paths

If g=M then the exact budget, including the minimum g+1,
forces d=1 and no carry below R's leading column. The carry
must start at that column and continue through all of A's
higher bits; A therefore has at least M+1 leading ones.
The leading-run theorem forces A=2^N-1. But R, with top
column M-1 in these coordinates, must also occupy another
column at least M-3: its product was obtained by deleting one
dyadic gap from A, so the distance to the second-highest bit
is 1 or 2. That bit lies in the support of A and starts a
carry below R's highest column, a contradiction.

Now let g<M and put k=M-g. The upper block of A is
[h,h+M-1], and the top of R is r=h+k-1. At most k carries
are allowed below r, since C=M+d and at least g+1
occur at or above r. We have k<=M/2-2 in the main range,
or k=1 in the exceptional t=3 boundary.

* If the removed factor j is one of the dyadic core gaps
  (j<M), R has two blocks from the remaining core, separated
  by h. Its lower block has leading column r-h=k-1.
  That bit meets A's lower block at k-1 and forces at least
  M-k+1 carries below r, more than k. So j must be h.
* When j=h, R is a contiguous block [h-g,r] of M ones.
  Its lower end h-g is positive. If h-g<=M-1, the addition
  starts carrying there and all subsequent R bits up to r
  keep the carry alive, giving at least M-1 carries below r,
  more than k. Thus h>=M+g.
* For h>=M+g the low block of A is untouched, and the first
  overlap is at h, where a carry begins and propagates through
  the M-bit upper block of A. Exactly M carries occur, so d=0.

For the converse, construct D with its t-1 dyadic binomial small
steps. Record R at shift h-g while doubling D up to shift h.
Add D to the last doubled value, giving A by a small, disjoint
lift. Then add the earlier R to A. The displayed transport
path raises the level and is neither an immediate doubling
nor preceded by any nonliteral rise.

## Context and scope

The proof uses the classical [carry identity of Thurber](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and the project's independently derived prefix and mantissa
lemmas, not Clift's population inequality. Compare
[Clift's reduced graphs and vector chains](https://doi.org/10.1016/j.disc.2020.112200)
and [small-step catalogs](https://additionchains.com/SmallStepEnumeration.html).
No priority claim is made.

    python3 xilon_equality/mixed_phase.py --test | cmp - xilon_equality/mixed_phase_regression.json
