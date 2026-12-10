# Affine quotient certificates for XILONAI families

Scope: the frozen **76 filtered coloured IDs** left by
[the seven-case receipt](https://github.com/Xilonalpha/xilonaimate/blob/bef37a395e69108b101c83a1fdc2c12924976dd9/xilon_sorted_rises/mass-receipt.json).
This does not certify exhaustiveness of the historical registry and does
not credit additional whole IDs. All bounds below concern specified,
possibly empty equality branches of their gap domains.

For context, [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
relates digit weight to carries in one addition. The quotient below
instead groups positive dyadic terms globally by exact affine relations.
No result of Clift, or other external theorem on the conjecture, is a
proof premise.

## Exact quotient lemma

Let a normalized value be a sum of positive powers of two, with
exponents affine in integer gap coordinates. Suppose exact equations
are established on a branch (the checker here reads equations only
from opposite pairs of exact linear inequalities). Substitute the
equations into all exponent forms by exact rational row reduction.
Group terms whose reduced coordinate coefficients agree and whose
constant offsets differ by integers. Each such group is one positive
dyadic coefficient times a common power of two; shifting by that
common exponent does not change digit weight. Compute the coefficient's
digit weight by sparse binary carries on its integer offsets. The sum
of those weights is an upper bound, since addition only lowers the
sum of the summands' binary weights. A missing equality is never
inferred from a numerical sample or from one inequality alone.

This includes fixed-coordinate packing, but also equations such as
`g_a = g_b` and `g_a = g_b + g_c`. For example the latter turns
`2^(-g_a) + 2^(-g_b-g_c)` into one power of two on that entire
branch and does not assign individual exponents. The check is valid
without a maximum gap.

## Family-level instances

The registry decomposes into **12 structural cohorts** by the verified
one-omission shape, keyed by `(m-h, q-m, has_extra)` with the indices
of `xilon_motif_exact/model.py`. This is not a classification of
equivalent phase domains. For each terminal support, the verifier
independently checks that each indicated outer gap contributes a
factor `(1 + 2^(-g))`: the support without that variable is exactly
the support with that variable removed from its terms. These factors
can come from either the initial pure run feeding both arms or the
final pure suffix, so a single rule handles matching gaps even on
opposite sides of the mixed core.

The fixed basis has maximum expanded support size **896**. Two
disjoint equal-gap pairs among the verified outer factors yield
`896 * (3/4)^2 = 504` as a uniform upper cap: for each equal-gap pair
the square of the binomial has digit weight at most three. Four equal
outer gaps give at most `896 * 6/16 = 336`, by the coefficient weights
of `1, 4, 6, 4, 1`. Here equality of gaps is a branch condition, not
an assumption on all chains. The exact support checker exercises
both patterns in each of **71** IDs with enough verified factors;
it also detects 12 IDs where one pair suffices. The two computations
(general quotient and specialized equal-gap grouping) must agree
for every reported pattern. Other branches remain open.

## Reproduce

From the repository root with the unchanged 30,639-row baseline CSV:

    python3 -m unittest discover -s xilon_family_invariants -v
    python3 xilon_family_invariants/census.py --ledger /path/to/registru.csv > /tmp/affine-quotient-receipt.json
    cmp /tmp/affine-quotient-receipt.json xilon_family_invariants/receipt.json

The tests use independent integer reconstruction, enforce the
two-sided-equation requirement, and exercise offsets as large as
10^80 without constructing an integer of that bit length.
