# Exact gap domains for the 87 one-omission residual cases

The preceding [motif audit](../xilon_one_skip_motif/) gives 12
local polynomial shapes, but does not identify their exact gap domains.
This checkpoint gives a constructive projection with no exponent cutoff,
and independently replays one concrete nine-small-step realization of
**every one of the 87 registered cases**. These are witnesses of
realizability, not counterexamples or exclusions. The largest binary
weight in the witness archive is **109**. That is an observed value,
not a bound on any case.

For context, [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200)
and [Clift's Crouton algorithm](https://additionchains.com/crouton.pdf)
also exploit the arithmetic of reduced chains. No external
Knuth–Stolarsky bound is used here.

## Exact elimination of all doubling-run variables

As in the motif audit, r is the omission, m=r-1, h is the minor
source of step m, and q the minor source of the omission. Here
h<q, and q is m or m-1. Let d_i be the number of doublings in block
i, and g_i the nonnegative gap of the minor operand relative to
the cumulative doubling level just after the run in block i.
Write B_i = sum of d_t for t<i. A minor operand from block k is
available exactly when

    B_(i+1)-B_(k+1) <= g_i <= B_(i+1)-B_k.

Every pure latest-parent addition requires g_i>=1. The omission
requires d_r=0, since both of its operands precede the current
base; their sum cannot exceed the current peak after any doubling.
The two mixed gaps g_m and g_r satisfy exactly one of these two
constraints, with all other geometric freedom absorbed by the d_i:

    q = m     : g_m >= g_r + sum(g_i for h+1 <= i < m)
    q = m - 1 : g_m >= max(g_q,g_r) + sum(g_i for h+1 <= i < q)

To see necessity, g_m is at least the sum of d_i for h+1 through m.
If q=m, the obligation d_m>=g_r gives the first lower bound.
If q=m-1, d_m+d_q must be at least g_r, and d_q>=g_q,
giving the second bound.

For sufficiency, start with d_i=g_i on pure latest-parent additions
and zero otherwise. For q=m set d_m=g_r. For q=m-1 set
d_q=max(g_q,g_r) and leave d_m=0. Increase d_h, if needed, until
the selected minor copy of the first mixed step exists. This does
not affect its lower bound or the omission, because h<q. At the
rejoin set d_(r+1)=g_(r+1), since its old source is block r and
d_r=0. For the optional feedback, set d_(r+2)=g_(r+2) so its
old-source copy is the peak of block r+1. All other copy intervals
already hold.

Let U_i be the value at reduced vertex i divided by 2^B_i.
The major contributes U_p always: it is the current peak at
every latest-parent operation; at the omission p=m and d_r=0
makes B_(p+1)=B_(r+1). The minor contributes 2^(-g_i) U_k.
The exact prescribed phase constraints are
U_(j-1)<2<=U_j and U_10<4<=U_11. Both arms are at least U_m
and both subsequent tails increase, so U_(j-1)<2 with j>m
already implies U_m<2, without assuming order across the omission.
All latest-parent additions
strictly increase the normalized value, and the omission does too:
U_m/U_h is a nonempty binomial product, so U_m<2 implies the
quotient U_q/U_h lies strictly between 1 and 2. Thus increase at
the omission is exactly g_m>=g_r, already implied by either
geometric inequality. Each real retained addition is below twice
the preceding peak (equality would be a consecutive doubling).
The phase cuts therefore select exactly the two rises j and 11,
giving nine small steps. This is an exact characterization, not
just a necessary relaxation.

## A bounded-memory carry and phase evaluator

For terms c_i*2^e_i, let M be the sum of absolute coefficients
and K its binary length (2^K>M). Separate occupied exponents at
gaps of at least K, after combining equal exponents. Terms below
a gap at upper exponent e have total absolute value <2^e.
For a signed phase comparison, the highest nonzero band therefore
determines the sign. For positive terms only, each lower band has
zero overlap with higher bands after exact binary carrying. The
digit weight is the sum of band weights. The replay verifies both
thresholds and digit counts this way and compares to integer-chain
arithmetic. Each band has width bounded by the number of terms
times K, even when some exponents are astronomically large.
This evaluator alone does not enumerate the gap domain.

## Reproduce

    python3 xilon_motif_exact/replay.py --ledger /path/to/registru.csv --receipt xilon_one_skip/root-receipt.json xilon_motif_exact/witnesses.jsonl > /tmp/ks-motif-exact.json
    cmp /tmp/ks-motif-exact.json xilon_motif_exact/receipt.json
    python3 xilon_motif_exact/search.py --trials 16000 --ledger /path/to/registru.csv --receipt xilon_one_skip/root-receipt.json | cmp - xilon_motif_exact/witnesses.jsonl

For regression tests, put the original registry CSV at
`xilon_commute/registru.csv` in your local checkout:

    (cd xilon_motif_exact && python3 -m unittest -v test_exact)

Those tests compare the projected inequalities against an independent
difference-constraint test on 39,150 gap tuples, compare sparse
arithmetic against exact fractions and integers, and exercise
exponents of magnitude 10^100. No source receipt or ledger is changed.
