# Exact gap range for deficit one in consecutive phases

Let B=A+R be the first rise that is not an immediate doubling
in a labelled chain. Suppose the operands A and R are from
phases t and t-1, respectively (phase means the number of small
steps so far). Let m=2^(t-2), g=lambda(A)-lambda(R), and d
be the local deficit 4m-weight(B).

**Theorem.** For every t>=4, a gap g is realizable with d=1
if and only if

    0 <= g < m.

The necessity combines the prior proofs at
[large gaps](MIXED_PHASE.md), [one above the quarter](MIXED_QUARTER.md)
and [at the quarter](MIXED_QUARTER_EDGE.md). The sufficiency
below is constructive and needs no search or global population
bound. Moreover, for every positive g<m, every deficit from 0
through g is realized by one parameterized family. This
determines which gaps are attainable, not all chains at each gap.

## Every positive sub-quarter gap

Write D=2^m-1. Choose integer parameters h>=m+1 and
k>=h+m+g. Normalize A and R as

    A = D(1+2^h)(1+2^k),
    R = D(1+2^h)2^(k-g).

Construct D in t-2 small steps by the usual dyadic binomial
lifts. A disjoint lift by h produces U=D(1+2^h) in phase
t-1. While doubling U up to k, retain its shift k-g as R.
Add U to its k-shift to produce A in a small step; the
two shifted copies of U are disjoint by k>=h+m+g.
This proves the claimed owner phases and leading gap.
The subsequent A+R is not an immediate doubling because R<A.

A has four full blocks of length m, starting at 0,h,k,h+k.
R has two of length m, starting at k-g,h+k-g. Its lower
block starts after the end of A's block at h. There is no
carry below k; the first overlap starts at k and the carry
persists through A's block ending at k+m-1. Similarly, the top
block starting at h+k overlaps R because 0<g<m, and the
carry reaches the new leading level. Thus B is the first
nonliteral rise.

* If h<=m+g, R's upper block starts no later than k+m.
  The two carry paths merge into one interval from k to
  h+k+m-1. Exactly h+m carries occur.
* If h>m+g, there is a gap after A's block at k; the
  second carry starts at h+k. There are exactly 2m carries,
  in two disjoint paths of length m.

A and R have weights 4m and 2m, respectively. By the
[carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
we obtain the exact deficit

    d = h-m    if m+1<=h<=m+g,
        0      if h>m+g.

Set h=m+1 for deficit one at any allowed positive g,
or h=m+d for any target 1<=d<=g.

## Gap zero: a different construction

Build U in phase t-1 using the gaps 2,4,8,...,2^(t-1).
Its support is the even grid {0,2,...,2(2m-1)} of size
2m. Let H=2(2m-1) and set k=H-1, an odd integer.
Set R=2^k U and A=U+R. The even and odd supports are
disjoint, so A is a small step reaching phase t with weight
4m, and it has the same leading level as R.

Now B=A+R=U+2^H U. The supports have exactly one common
column, H, whose successor H+1 is empty. There is exactly
one carry, and the leading column rises from 2H-1 to 2H.
Thus g=0 and d=1, as required.

## Interpretation and verification

Together the positive-gap construction and the zero-gap seed
match the structural upper bound exactly in every phase t>=4.
They do not classify same-phase or older-phase operands. The
dyadic Mersenne constructions themselves are classical
([Brauer](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf));
the present theorem concerns the full attainable leading-gap
range for these labelled first rises. Compare [Clift's
small-step catalogs](https://additionchains.com/SmallStepEnumeration.html).
No priority claim is made.

    python3 xilon_equality/mixed_gap_range.py --test | cmp - xilon_equality/mixed_gap_range_regression.json
