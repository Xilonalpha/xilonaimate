# A shared-support obstruction at older-operand first rises

Let B=A+R be the first rise in a labelled addition chain that is
not an immediate doubling. A is from phase t, R from phase j<t;
the phase counts small steps. Write g=lambda(A)-lambda(R),
N=2^t, m=2^j. Suppose weight(B)=N-1. No global
Knuth–Stolarsky weight bound is used.

**Results.** If j>=2, then g<=m-1, regardless of the age t-j.
If j>=1 and k=t-j>=2, then

    1+k(k-1)/2 <= g.

In particular, when the phases differ by two, j=1 has precisely
the gap 2, whereas j>=2 is restricted to 2<=g<=2^j-1.
This last interval is a necessary condition, not an assertion
that its gaps occur.

## Carry budget

Write e_A=N-weight(A), e_R=m-weight(R). These are nonnegative:
before the first nonliteral rise a literal doubling preserves weight
and each new small phase at most doubles the running maximum.
The sum has exactly C=m+1-e_A-e_R carries. Since a carry
must propagate from the smaller leading column or below through
the larger leading column, C>=g+1. Thus g+e_A+e_R<=m.

## Excluding g=m for any j>=2

At g=m both inputs are saturated. By the [prefix rigidity
lemma](PROOFS.md), A is a shift of a product of t binomials
with distinct subset sums. R is a shift of the product P of
the first j factors in chronological order. Normalize positions
relative to the least occupied column of A. Write H for the
sum of the j exponents in P, and S for the sum of all the
remaining exponents. The top of A is G=H+S and the top of
R is r=G-m. Exactly m+1 carries occur. Consequently r is
the only overlap of the two inputs and A contains the entire
interval [r,G] (above r only A can propagate the carry).

The label of r in R selects every common factor. If the label
of r in A selected any common factor, unselecting it in both
labels would produce a second overlap. Thus r is a subset
sum of the deleted exponents only. In particular S-r is a
nonnegative integer, and H+(S-r)=m. Because P has m
distinct columns, H>=m-1. This leaves two possibilities:

* H=m-1: P occupies [0,m-1], and the deleted exponents
  not used at r sum to 1. One is 1, but its translate of
  P intersects P, contradicting distinct subset sums of A.
* H=m: P occupies all but one column of [0,m], and r=S.
  Reflection of subset sums fixes the hole, hence it is at
  m/2. Every distance from 1 to m appears in P: use 0 and
  the required column except at distance m/2, where the
  columns 1 and 1+m/2 work for m>=4. Each deleted
  exponent must therefore exceed m, or a translate of
  P intersects P. A layer omitting any deleted exponent
  ends strictly below S. No layer can fill the hole
  S+m/2 in [r,G], a contradiction.

## A chronological lower bound when k=t-j>=2

First suppose g>0. The carry budget gives e_A<=m-g<m<=N/4.
Prefix rigidity forces every small step to use two shifts of the
preceding phase base. A repeated gap would give at least N/4
disjoint coincident pairs and therefore at least N/4 loss, so the
gaps are distinct. Denote the first inserted gap after phase j
by h, and let L be the sum of the k-1 subsequent gaps.

At the first small step after R, the leading level stays at least
lambda(R); each later pure small step needs its higher parent
to be at least its binomial gap above the level where the prior
phase began. Hence g>=L. If g=L, then R, normalized relative
to A, is 2^h P (there is no extra common shift after phase j).
The raw sum for B has N+m terms: the extra m from R coincide
with the layer of A using just exponent h after phase j. Merge
these m pairs in place, by increasing the layer exponent to h+1.
Exactly N terms remain. If L>1 the top raw term is still unique
and is at G. A carry reaching G+1 must first arrive into G from
below, so there are at least two more carries. If L=1, there
is only one subsequent gap, equal to 1. The factor multiplying
P after the merge is 3+2^(h+2), with at most three terms;
weight(B)<=3m<N-1 for m>=2. Thus g>=L+1. Distinct positive
gaps give L>=k(k-1)/2.

Now suppose g=0. From R to A there are no doublings, because
they share a leading level. A pure phase transition after the
first would require two distinct shifts, so for k>=3 the strict
bound e_A<=m<N/4 is a contradiction. For k=2 we likewise
must have e_A=m, and the budget gives e_R=0 and C=1.
There is just one vertex T in phase j+1 between R and A.
To reach weight 3m, A must add T of weight 2m to an operand
of weight m without any carry. The saturated T in turn sums
two disjoint phase-j shifts. One is R, since all other phase-j
shifts are at most R/2 and T>R. Thus every bit of R is also
in A. The final addition has at least m>=2 carries, contrary
to C=1. This excludes g=0 and completes the lower bound.

## Sharp low-phase witness and relationship to literature

For j=1,t=3, take P=5, h=5, append gap 1 after h, and
retain R=5*2^(h-1). This gives A=495 and R=80, so B=575
has seven ones and g=2. The labelled chain and parents are
in the checker. The carry budget alone gives g<=2 in this
phase, and the chronological bound rules out 0 and 1.

The arithmetic uses [Thurber's carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and the project's prefix lemma. Compare [Clift's small-step
catalogues](https://additionchains.com/SmallStepEnumeration.html),
where keeping the chosen operands is essential for testing
an age-specific statement. No priority claim is made.
The regression is bounded evidence, not the proof.

    python3 xilon_equality/older_phase_boundary.py | cmp - xilon_equality/older_phase_boundary_regression.json
