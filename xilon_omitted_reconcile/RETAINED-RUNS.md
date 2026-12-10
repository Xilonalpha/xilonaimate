# Exact restrictions beyond eleven retained operations

This analysis is independent of Clift's result. The ordinary growth
argument for addition chains is contextual; the inequalities and
profile enumeration below are checked directly. For context on
binary levels and small steps, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).

## Scope and normalization

A retained operation is an addition other than an immediate doubling
of the current element. Consecutive retained operations form maximal
runs. Every run starts just after at least one doubling, since an
addition chain starts at 1 and must first produce 2. At the start
of a run let the peak be (P); the previous term is (P/2).
Use (P/2) as unit. In (k) retained operations, the endpoint
is at most (F_{k+3}) units: the largest admissible non-doubling sum
uses the two previous largest values. For (f) retained operations,
(d) doublings and exactly nine small steps, the final level is
(f+d-9). Writing (R) for the number of runs, their relative
outputs (b_i) in the preceding units must therefore satisfy
(prod b_ige 2^{f+R-9}). Any unallocated initial, intermediate,
or terminal doublings cancel out of this comparison.

## Why a shortest chain cannot have 29 retained operations

With (M_k=F_{k+3}/2^{k+1}), merging run lengths weakly increases the
upper bound on normalized growth. This uses
(2F_{a+b+3}-F_{a+3}F_{b+3}=F_a F_b) for positive (a,b), obtained
from the Fibonacci addition identities. (M_k) is decreasing:
(F_{k+4}<2F_{k+3}). Since (F_{33}<2^{22}), (fge30) is
impossible. At (f=29), merging any collection of at least two
runs down to two and trying their 28 splits gives a product
numerator at most 4,160,200, below (2^{22}). There must be a
single run. Before it there are only literal doublings; the third
largest term is at most (P/4) (or absent).

At the first nongreedy operation (i), the largest alternative
is bounded by the maximum of “latest plus third latest” and “twice
second latest.” Greedy Fibonacci propagation afterwards is an
optimistic upper bound. The exact largest endpoint over all 29
first deviations is 3,963,782 in units of (P/4), below (2^{22}).
Thus the only possible pattern is the greedy Fibonacci run, with
endpoint an arbitrary power-of-two shift of (F_{32}=2,178,309).
It has weight 9. The binary construction uses eight small steps,
so this chain with nine is not shortest. This proves (fle28) for
a shortest chain with nine small steps, **not** (fle11).

## Exact run-profile sieve

An injection is a run operation reading an operand below the
starting peak (P). There is at most one such operand in any
operation, because the whole run strictly exceeds (P); its
value is at most (P/2). The first operation is necessarily an
injection. In units (P/2), the preceding pair starts at at most
((2,3)). An ordinary next operation has envelope
((a,b)mapsto(b,a+b)), and an injection has
((a,b)mapsto(b,b+1)). A finite DP conditions this bound on the
exact number (j) of injections.

Each prefix of that run is a linear combination of at most
(m=j+1) old values: (P), and at most one new old value per
injection. Its nonnegative integer coefficients have sum at most
(2^k), by induction on the (k) additions with the old values
as unit basis elements. If the total coefficient weight is (B)
and (B=mq+t), convex balancing of (2^h-1) gives the minimum
coefficient sum ((m+t)2^q-m). This caps (B) exactly and
uniformly for all prefixes of the run. Subadditivity and
submultiplicativity of binary weight then bound the largest weight
seen after the run by this cap times the largest weight before it.
That also bounds old values used in later injections. Doublings
change no weight.

For an unordered run-length profile multiply the mass bounds, and
in parallel multiply the weight caps, over all injection-count
choices. Profile order is irrelevant to these two product bounds;
it is not claimed that every order or injection count is realizable.
An exact Pareto computation drops dominated pairs. An independent
dense replay keeps every weight key (saturated at 513) and validates
the identical result. For lengths 12 through 29 it finds **9,960
impossible profiles**, **63 feasible envelopes proved at weight
at most 512**, and **12,807 open profiles**. These are run profiles,
not IDs in the eleven-operation omitted register.

Separate bounds by direct integer replay: one-run cases have weight
at most 297; two-run cases with one singleton have weight at most
452; the subclass in which every run is greedy and hence
multiplicative has weight at most 24. These statements can overlap
with the profile results and must not be added as disjoint counts.

## Replay

```sh
cd xilon_omitted_reconcile
python3 retained_runs.py --check run-certificate.json | cmp - run-receipt.json
python3 run_profiles.py run-certificate.json --check profile-receipt.json | cmp - profile-receipt.json
```
