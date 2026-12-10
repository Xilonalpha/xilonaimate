# Deficit one is impossible at the half-shift boundary

Keep the notation and hypotheses of [HALF_SHIFT.md](HALF_SHIFT.md):
B is the first nonliteral rise, both parents are from phase t>=3,
N=2^t, M=N/2, and the two operands are shifts of the same odd
part A separated by g=M.

**Theorem.** B cannot have Hamming weight N-1. Thus under the
near-equality requirement, the entire range g>=M is now classified:
only the equality families from HALF_SHIFT.md occur. This is a
theorem about this same-phase family, not a global classification.

## The exact three-quarter structure before the rise

Consider any prefix with only literal big doublings, ending at
a phase-t value with odd part A and weight 3N/4. Use the actual
labelled operands of each operation. Either A is a pure product
of t binomials with distinct gaps, or it has a representation

    A = (1+2^b+2^c) product_{i=1}^{t-2}(1+2^h_i),
    0 < b < c,   h_i > 0,

in which all 3N/4 labelled binary exponents are different.

If every small step uses two parents from the immediately preceding
phase, those parents are shifts of the same phase base. Then A is
a pure product. If a gap h appears twice, replace the two factors by
(1+2^h)^2=1+2^(h+1)+2^(2h). This leaves exactly 3N/4 raw
terms, equal to the weight. Any remaining repeated exponent would
reduce the weight, so all terms are different (in particular h=1
is impossible in this branch).

Otherwise let k be the first small phase with a stale parent. The
entire phase k then has weight at most 3*2^(k-2), since the small
step uses at most 2^(k-1) plus 2^(k-2) input bits, and old values
have at most 2^(k-1). The bound doubles at most once per small
phase. To attain 3N/4, the small step at k must attain exactly its
bound, so its parents are saturated values from phases k-1 and
k-2 and the addition is carry-free. The same final equality forces
every later small step to attain the doubled bound, with two
parents from the immediately preceding phase: any older parent
is strictly below that phase's bound (also when the older phase
precedes k), so it would cause a strict final loss. Those later
steps are pure binomial lifts.

The bases at phases k-2 and k-1 have odd parts U and
U(1+2^h), respectively: the small step at k-1 uses two shifts
of the preceding base since it occurs before the first stale step.
Also U is a product of k-2 pure factors. Thus at phase k the
new base is a shift of U times a sum of three powers of two.
Divide off the common power of two; since the count at the final
phase equals the raw term count, the three exponents must be
distinct and all later products must be carry-free in this
labelled expansion. This proves the claimed representation.

## Why this structure cannot give the required overlap

If B had weight N-1, [HALF_SHIFT.md](HALF_SHIFT.md) forces
weight(A)=3N/4, exactly M+1 outgoing carries in the rise, and
at least M+1 leading ones in A. Write G for A's leading column.
The only overlap between support(A) and support(A)+M is G:
all carries are already required at columns G,...,G+M; any
overlap below G would give an extra carry. The support includes
the whole interval [r,G] where r=G-M. There are no occupied
columns in [r-M,r-1], since each would shift into this top interval
and give a second overlap.

The pure distinct-factor case is already excluded: the leading run
is greater than M, so the rigidity lemma in HALF_SHIFT.md would
force the Mersenne product of weight N.

In the trinomial case write H=sum(h_i), so G=c+H. The two
labels at r and G differ by exactly M. They cannot agree on any
binomial choice: flipping the same choice at both endpoints
gives another pair at distance M, contradicting uniqueness of
the overlap. They cannot agree on their trinomial choice either,
because replacing that common choice gives another such pair.
Since G uses all binomial factors and ternary choice c, the label
of r therefore uses no binary choices and has ternary choice
either 0 or b. If r=0, the entire support lies in the top
interval of size M+1, less than the required 3M/2 for t>=3.

If r=b, then r>M: 0 is occupied and otherwise belongs to the
forbidden interval [r-M,r-1]. Now H=M+b-c<M, so the
entire ternary-zero layer lies below r. Only the two other
layers can contribute to the high interval, with at most
2*2^(t-2)=M positions. But [r,G] requires M+1 positions.
This contradicts the assumed deficit one.

The carry identity is classical ([Thurber, 1973](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)).
The proof here does not invoke Clift's population inequality.
Compare [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html):
this result concerns labelled operands and all phases, not counts
of catalogued endpoints. No priority claim is made.

    python3 xilon_equality/half_boundary.py --test | cmp - xilon_equality/half_boundary_regression.json
