# Deficit one at the quarter boundary is impossible

Keep the consecutive-phase hypotheses of [MIXED_QUARTER.md](MIXED_QUARTER.md), and put m=2^(t-2). At g=m, for every
t>=4, the first nonliteral rise cannot have weight 4m-1.
Consequently the two equality families in MIXED_QUARTER.md
give the complete list for d in {0,1}, now also at t=4.

## The forced last case

Write e_A=4m-weight(A) and e_R=2m-weight(R). For d=1,
the carry count is 2m+1-e_A-e_R, at least m+1, so e_A<=m.
MIXED_QUARTER.md excludes e_A<m for t>=5. Its same reduction
also applies at t=4: the upper-run obstruction in the proof
only needs an extra check for an antepenultimate first departure.
Here the sorted gaps must then start with 1 and continue with
gaps at least 3,4,5. The normalized product is bounded by
(3/2)(9/8)(17/16)(33/32)<15/8, not enough for four leading
ones. All other departures obey the original bounds, so the
two-block and four-block proof applies without change.

Thus only e_A=m remains, and then e_R=0 and exactly m+1
carries occur. Let G be the leading column of A and r=G-m
the leading column of R, measured relative to the odd part
of A. The mandatory carries occupy precisely r,...,G.
There are none below r: the only overlap of the two operands
is at r, where the path starts. Further, every column of A in
[r,G] is occupied, because above r only A can propagate it.

## A shared-core obstruction

Suppose A is a carry-free product of a trinomial with exponents
{0,b,c}, 0<b<c, and a binary product P of t-2 factors.
Suppose R is a shifted binomial multiple of the same P,
with its saturated weight 2m. Let H be the maximum subset
sum of the factors of P. The label of r in R uses every
factor of P; if the label of r in A used any such factor,
flipping that same choice in both labels would give a second
overlap. Thus the label of r in A uses none of the factors:
r is one of 0,b,c. The expansion of each input is injective
because its labelled term count equals its weight.

* r=0 is impossible: the entire support of A would fit
  in [0,m], but it has 3m ones.
* r=b implies H=m+b-c<m. As P has m ones, we must have
  H=m-1 and c=b+1, so P has all columns 0,...,m-1.
  Then the b and c trinomial layers cannot be disjoint.
* r=c implies H=m. The support of P fills all but one
  column of [0,m], and is symmetric about m/2 because its
  subset sums are distinct. Its missing column is therefore
  m/2. Every positive difference up to m occurs: use 0
  and that column except for m/2, where the pair
  (1,1+m/2) works since m>=4. Thus distinct ternary offsets
  must differ by more than m, or two layers intersect.
  The lower layers then end below c, and the hole in the
  top layer cannot be filled. This contradicts [r,G] being
  occupied.

This obstruction applies in both of the following situations:

1. There was a stale small-step operand in the prefix.
   By the [three-quarter lemma](HALF_BOUNDARY.md), the first
   stale phase caps all subsequent phases at three quarters.
   It must therefore be phase t itself: otherwise R in
   phase t-1 would not be saturated. The common core P
   is the phase-(t-2) base, with weight m. The inputs have
   exactly the trinomial and binomial forms in the obstruction.
2. The prefix was pure, but a gap was repeated. Since R is
   saturated, the repeated pair must contain the last
   chronological factor, of gap j. The other member occurs
   in R, and the residual product P has t-2 factors.
   Replacing (1+2^j)^2 by 1+2^(j+1)+2^(2j) leaves exactly
   3m raw terms, so they are carry-free. This is again the
   shared-core obstruction.

## Remaining case: a pure product with distinct gaps

Here A has at least m+1 leading ones. The mantissa analysis
in MIXED_QUARTER.md at g=m+1 depends only on this leading
run and applies to this prefix as well. If the first departure
is last, A is a saturated two-block product, contrary to
e_A=m. The only other option is

    A=(2^m-1)(1+2^h)(1+2^k),  h=m+1,  m+2<=k<=2m.

Its support consists of [0,m-1], the interval [h,2m]
with column k removed, and the consecutive top interval
[k+m,k+2m]. In particular r=k+m. To obtain R's odd part,
delete the last factor j and then place the product at
relative shift j-m.

* If j=h, R has a low interval [1,m], overlapping A
  below r.
* If j=k, the low interval [k-m,k-1] contains k-1,
  which lies in A's middle interval and is not the hole.
* If j is a dyadic core gap, the remaining core has top
  column m-1-j. R contains the shifted copy of that core
  at relative offset k+j-m. Its leading bit is again k-1.
  The expansion of R has no repeated columns since R
  saturates, so that bit is present.

Every possible deletion creates an extra overlap, completing
the proof. The classification of equality and its constructions
are those of MIXED_QUARTER.md.

## Context and verification

This uses [Thurber's classical carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and the project's prefix and mantissa lemmas, independently of the
global population bound. [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html)
are a comparison source. No claim is made about priority or the
classification of smaller leading gaps.

    python3 xilon_equality/mixed_quarter_edge.py --test | cmp - xilon_equality/mixed_quarter_edge_regression.json
