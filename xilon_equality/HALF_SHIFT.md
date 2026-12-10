# Same-phase operands: the upper half of the separations

As in [SAME_PHASE.md](SAME_PHASE.md), let B be the first rise
that is not an immediate doubling, with both operands from phase t.
Write their odd part as A, their shift separation as g>=1, and
set N=2^t, M=N/2, d=N-weight(B). The odd part of B is A(1+2^g).

**Theorem (t>=3).**

* If d is zero or one and g>M, necessarily A=2^N-1, g<N,
  and d=0. Conversely each g=M+1,...,N-1 is realized.
* At the boundary g=M, when d=0 the possible odd anchors are
  exactly A=(2^M-1)(1+2^h), for M<=h<N. Each is realized,
  with output odd part (2^N-1)(1+2^h).
* More generally if d>=0, g>M and g>=M+d, then d=0 and the
  same Mersenne classification holds.

These statements are about the arithmetic of a labelled chain at its
first such rise. No global Knuth–Stolarsky bound is used.

## A rigidity lemma for distinct binomial factors

Let A be the odd product of t factors (1+2^h) with positive,
distinct exponents h, and assume its leading exponent is their sum G.
The leading run of ones of A is at most M, unless the sorted exponents
are exactly 1,2,4,...,M. If t>=3 and a non-greedy product has a
leading run at least M, the first non-greedy gap must be the last.

To prove this, divide A by 2^G and order the factors by exponent.
Let m be the first missing greedy exponent among the positions in
this list (i.e. the expected exponent at the first mismatch); put
x=2^(-m). The earlier factors have product 2(1-x). No factor with
exponent below m can follow this prefix: for m>=2 such a factor
multiplies by at least 1+2x and (1-x)(1+2x)>1; for m=1
positive exponents prohibit it. Thus the remaining distinct exponents
are all at least m+1, and their reciprocal powers sum to at most x.
Put epsilon=1-A/2^(G+1). The elementary inequality 1+y<exp(y)
for y>0 gives

    epsilon > 1-(1-x)exp(x) >= x^2/2.

The last inequality follows by expanding the power series:
(1-x)exp(x)=1-sum_{k>=2}(k-1)x^k/k!.
A leading run of L ones implies epsilon<=2^(-L).
Therefore L<=2m.

When the mismatch is last, epsilon>=x-(1-x)x/2>x/2,
so L<=m=M. If it is penultimate, there are only two remaining
exponents, at least m+1,m+2 by distinctness. Then
epsilon>=1-(1-x)(1+x/2)(1+x/4)>x/4, so L<=m+1<M
for t>=3. For any earlier mismatch, 2m<M. This proves both
claims of the rigidity lemma.

## Apply the lemma to a rise

Let e=N-weight(A). The exact carry count is N+d-2e, and
the carry must propagate at least g+1 columns. Thus
2e<=N+d-g-1. For g>M and d<=1 (or g>=M+d),
this implies e<N/4. The same strict inequality holds at g=M
and d=0. Prefix rigidity from [PROOFS.md](PROOFS.md)
now gives a pure product of t factors and, in that product, no
gap can be repeated: swapping two equal gaps makes N/4 disjoint
labelled collision pairs, hence costs at least N/4 carries. The
leading exponent is their sum because each lift was small.

The leading run has at least g ones by the rise test in
[SAME_PHASE.md](SAME_PHASE.md). For g>M the rigidity lemma then
forces the greedy factors, A=2^N-1. A rise requires g<N,
and the exact odd product is 2^(N+g)+2^N-1-2^g of weight N.
The converse uses the legal dyadic-factor chain.

At g=M, d=0, all factors except possibly the last are greedy.
So A=(2^M-1)(1+2^h) for h>=M. Multiplying by (1+2^M)
leaves the odd output (2^N-1)(1+2^h). For h>=N its two blocks
are disjoint, and the step does not rise. For M<=h<N it does
rise and has N bits of weight. To realize the prefix, first
construct 2^M-1 with t-1 small steps, then append gap h>=M,
which is a legal small lift with disjoint raw supports. The
final gap M realizes the prescribed rise.

## The boundary at deficit one

At g=M and d=1, the strict rigidity threshold may fail only
at e=N/4. If e were smaller, the distinct-factor lemma gives
the same boundary family as above and d=0. At e=N/4 the carry
count is exactly M+1, so there are no carries below the smaller
operand's leading column. The carry out of that column must start
there from an overlap, requiring at least M+1 leading ones in A:
the top M are already forced, and the lower shifted copy's matching
bit comes from the position just below those M. [HALF_BOUNDARY.md](HALF_BOUNDARY.md) uses these necessary
conditions to exclude deficit one completely.

For comparison, see [Brauer's ordinary Mersenne constructions](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf),
[Thurber's carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html).
No priority claim is made. The dyadic construction itself is classical;
the present result restricts all other candidates in the stated range.

    python3 xilon_equality/half_shift.py --test | cmp - xilon_equality/half_shift_regression.json
