# Same-phase operands: classification at the largest separations

Let B be the first rise that is not an immediate doubling in a
labelled addition chain. Suppose both operands have phase t, the
number of small steps so far. Define N=2^t and d=N-weight(B).
The operands are two distinct shifts of the same value: from the
first element of phase t until B, the only intervening steps are
literal doubles. Normalize their common odd part A and write
B=2^u A(1+2^g), where g>=1 is the separation of the shifts.

**Theorem.** Assume d is zero or one. Set q=3 for t=3 and q=5
for t>=4. When t>=3 and g>=N-q, necessarily

    A = 2^N-1,   N-q <= g <= N-1,   d = 0.

The odd part of B is exactly 2^(N+g) + 2^N - 1 - 2^g.
Conversely all q indicated separations produce saturated rises. In particular there is no deficit-one rise in this range.
The statement is independent of the global population bound.

## Why the separation forces a rigid prefix

Write n for the bit length of A. Since the shifted larger operand
has leading level n+g-1+u, a rise needs
A(1+2^g)>=2^(n+g). In particular
A>2^n-2^(n-g), which is impossible if g>=n and otherwise
forces the top g bits of A to be ones.

At least g+1 carries occur: reaching the new level requires
a carry in every column from the smaller leading level, n-1+u,
through n+g-1+u. By the exact carry identity, if e=N-weight(A),
then the carry count is N+d-2e. The no-cut prefix gives e>=0.
Since g>=N-q and d<=1, these facts give 2e<=q: e<=1 for t=3
and e<=2 otherwise.

In either range e lies strictly below 2^(t-2). Prefix rigidity from
[PROOFS.md](PROOFS.md) therefore represents A as a product of t
positive binomials (1+2^h), and the raw exponent multiset is symmetric
about G/2, where G=sum(h) is its unique highest column. Each
prefix operation is small, so G remains the highest column of A.

* If e=0, the bits are the raw support and are symmetric. The lowest
  g bits must be ones as well. Since g>N/2, the top and bottom runs
  cannot be disjoint; their union fills the interval. Thus A=2^N-1.
* If e=1, the unique duplicate is at the central column z=G/2,
  which is zero in A after it carries into the initially empty
  column z+1. A leading run of g ones must stay strictly above z;
  its reflection lies strictly below z and contains at least g-1
  ones. The only possible exception is the reflection of z+1,
  since all other reflected columns are unchanged from the raw
  symmetric multiset. Hence weight(A)>=2g-1>N-1, a contradiction.

* If e=2 (so t>=4), no raw column can have three labels. Indeed
  pairwise distances of coincident subsets are at least t-1 by
  the collision replication bound in [PROOFS.md](PROOFS.md);
  three such distances sum to at most 2t, impossible for t>=4.
  With just one double column, it is central and its two-step carry
  makes that column and its successor zero. The only possible
  unpaired one in the top run is the newly added bit two columns
  above center. With two double columns they are reflected.
  If not adjacent, the upper double column becomes zero, and
  only its successor can be unpaired in the top run. If adjacent,
  they straddle the midpoint: the lower becomes zero and the upper
  stays one, with a new one immediately above it. Those two upper
  positions are the only possible unpaired ones. In every case
  the run is confined to the strict upper half, so its reflection
  is disjoint and has at least g-2 ones. Hence weight(A)>=2g-2,
  which with weight(A)=N-2 implies g<=N/2, a contradiction.

## Exact form and converse

If A=2^N-1, the carry bound gives g<=N-1 when d=0 and g<=N
when d=1. In fact g<N is required for a rise, by the bit-length
criterion already shown. For g<N the exact product is
2^(N+g)+(2^N-1-2^g), of weight N, so d=0.

The unique sorted multiset of t pure gaps giving A=2^N-1 is
1,2,4,...,2^(t-1). Indeed for every k the first k sorted gaps
must tile the initial interval of 2^k subset sums: the next gap
cannot be smaller (duplicate) or larger (an uncovered integer)
than 2^k. Conversely these gaps give all 2^t exponents from
0 to 2^t-1 without overlap, and each lift is a legal small step.
Then take g doublings in phase t and add the undoubled base;
this is the stated first nonliteral rise.

## Scope

This classifies five separations for every t>=4, and three at t=3. It does not
classify smaller g, mixed-phase operands, or interacting rises.
The Mersenne construction is the familiar doubling construction
in the Scholz–Brauer setting; we make no priority claim for it or
for the whole theorem without a deeper literature audit. See
[Thurber's carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html).
The restriction proved here concerns operands in a labelled chain,
not just its endpoint.

    python3 xilon_equality/same_phase.py --test | cmp - xilon_equality/same_phase_regression.json
