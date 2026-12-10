# Exact maximum 14 at the first non-doubling rise in phases (4,2)

Let B=A+R be the first rise in a labelled, strictly increasing
addition chain that is not an immediate doubling. A and R
are the actual operands from phases 4 and 2, respectively.
The phase is the number of small steps so far. Define the
leading gap g=lambda(A)-lambda(R).

**Theorem.** The maximum weight of B is **14**, not 15 or
16. At g=2 the maximum is 14; at g=3 it is 12.
The proof is a finite reduction with no a priori exponent
limit, followed by two exact evaluations of its finite domain.

## Reduction to three exponents

Before B, phase budgets give weight(A)<=16 and
weight(R)<=4. A rise uses at least g+1 carries. Thus
g>=5 gives weight(B)<=14. At g=4 the budget gives at most
15, and precisely 15 is excluded by the [shared-support
obstruction](OLDER_PHASE_BOUNDARY.md).

If weight(B)>=15, its carry budget gives
e_A=16-weight(A)<=4-g. For g=0, weight>15 would
force e_A<4, hence a pure prefix of binomial lifts.
A pure prefix cannot have g=0 with two intervening
small phases, which would need two distinct shifts in
phase 3 but no doubling between R and A. Weight 15
at g=0 is already excluded by the older-phase theorem.
For g=1 the same budget implies e_A<4, so the prefix
is pure with distinct gaps. Its last chronological gap p
satisfies p<=g (the last lift needs a doubling span of p
after phase 3 starts). Hence p=1. With h the preceding
gap and P the odd phase-2 product, the normalized B is
P(3+2^(h+2)), of weight at most 12.

For g in {2,3}, it is enough to check pure distinct prefixes:
otherwise weight(A)<=12 by the [prefix rigidity and
repeated-gap bounds](PROOFS.md), so weight(B)<=
12+4-(g+1), at most 13 or 12, respectively.
Let P=(1+2^x)(1+2^y), with x<y (these two gaps
can be swapped in the product), and write h,p for the
next two gaps in chronological order. By comparing the
leading columns of the normalized factors,

    z = h+p-g,                 1 <= p <= g,
    A = P(1+2^h)(1+2^p),      R = P*2^z,
    G = x+y+z+g = lambda(A).

Here h,p are positive and distinct, so h+p>=3 and
z>=0; this explicitly handles whether the shift of R
relative to the least occupied column of A could be
negative. All four gaps are distinct. All prefix rises
are literal by hypothesis, so A has leading column G:
at a pure small step the higher shifted operand is kept
at its current level. The desired rise is lambda(B)=G+1.
Conversely when these conditions hold, the displayed
polynomials can be replayed as a chain: build P,
retain its shift z while doubling up to h, then use the
lifts h and p. The mantissa of every partial product is
no greater than A/2^G<2, so the lifts are all small.
The last addition is a rise with R distinct from A.
The witness checker directly replays both constructions.

## Finite reduction without an exponent cutoff assumption

Each exponent in the raw multiset for A or B is a subset
sum of (x,y,z) plus an offset between 0 and g<=3:
use offsets 0,p,z+g-p,z+g for the layers of A, and
z for R. There are at most 20 terms in either multiset,
counting repeated exponents separately.

Sort the three variables as X<=Y<=Z and write
a=X, b=Y-X, c=Z-Y. For two subset sums, cancel common
variables. Reverse the sign of their difference if needed
so that the coefficient of the largest uncancelled variable
is positive. The resulting difference is a nonnegative
linear combination of a,b,c with integer coefficients,
except possibly Z-Y-X=c-a. Indeed with largest variable
Z, its only possibly negative combination is when both
smaller variables have coefficient -1; with largest Y or X
nonnegativity is immediate. The remaining forms have
nonnegative coefficients in a,b,c by substitution.

Put u=min(a,c), v=|a-c|. Keep the sign of c-a,
and replace each of u,v,b by its minimum with 8.
Recover a,c in their original order and then X,Y,Z.
All reconstructed variables are at most 32, since
a+b+c=2u+v+b. Every signed difference between subset
sums is either preserved exactly or retains its sign and
absolute value at least 8: the nonnegative forms are
nonnegative integer combinations of u,v,b, and the
exceptional form is +/-v. Including the offsets can change
a difference by at most 3. Therefore exponent order and
all differences of magnitude less than 5 are exact,
while distances at least 5 remain at least 5. The same
property applies to comparisons among the four factors,
and to each factor versus 0, so distinctness and positivity
are preserved (z may be zero).

In a sorted multiset of exponents split at every adjacent
gap of at least 5. If the highest column of a lower block
is e, all of its at most 20 terms sum to at most
20*2^e<2^(e+5). Hence blocks cannot carry into one
another. Each block is translated rigidly by the compression:
multiplicities and its exact internal gaps are unchanged.
Weight and the leading column relative to the highest
raw exponent are consequently invariant for A and B.
In both the highest raw exponent is G. Thus the finite
domain x,y,z<=32 is exhaustive for the stated decision,
including arbitrarily separated exponents.

## Exact check and witnesses

| g | p | Maximum among pure prefixes |
| -- | -- | -- |
| 2 | 1 | 14 |
| 2 | 2 | 12 |
| 3 | 1 | 12 |
| 3 | 2 | 12 |
| 3 | 3 | 7 |

The checker compares native exact-integer multiplication
and addition with an independent, raw-column carry replay
at every candidate point. The witness for 14 is
507375+82000=589375 at g=2. At g=3, a witness for 12
is 32175+2640=34815. In both cases the full labelled
chain is replayed. The JSON gives histograms of the
finite domain only, not counts of original chains.

    python3 xilon_equality/phase_four_exact.py | cmp - xilon_equality/phase_four_exact_certificate.json

Compare [Clift's four-small-step catalogue](https://www.additionchains.com/FourSmallStep.html)
and [Thurber's carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
The catalogue covers a wider enumeration problem and is
not an input to this proof. No priority claim is made.
