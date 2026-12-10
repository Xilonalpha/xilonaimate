# The phase-(5,3) maximum is 28: finite carry-cell compression

Let B=A+R be the first rise of a labelled increasing addition
chain that is not literal doubling. Its actual operands A,R are
from phases 5 and 3 (phase means number of small steps so far).
Let r=lambda(R) and g=lambda(A)-r. Then the **exact maximum
of weight(B) is 28**. A witness is

    A = 33508927796175, R = 5584820633600, B = 39093748429775.

The proof below excludes 29 or more, independently of the
global Knuth–Stolarsky theorem. The accompanying checker
replays the witness with the chosen operands and distinguishes
it from endpoints reached through other labelled chains.

## Reductions for the high weights

The prefix budgets are weight(A)<=32 and weight(R)<=8.
A rise needs at least g+1 carries. Thus g>=11 gives
at most 28 ones; at g>=3, a putative weight >=29 forces
e_A=32-weight(A)<=10-g<=7. This implies a [pure prefix with
distinct binomial gaps](PROOFS.md): stale parents or repeated
gaps would cost at least eight ones. At g=2 the same
conclusion holds unless e_A=8, dealt with below.

### Gap zero

If weight(B)>=29 and g=0, then weight(A)>=22. Only two
small steps occur between R and A and no doublings. Let
T be the sole phase-4 vertex there. A needs T and must have
weight(T)>=14. T therefore uses two phase-3 shifts, one
of which is R: all other phase-3 shifts are at most R/2.
Write T=R+S, A=T+W with W from phase at most 3
(weight at most 8). But B=2R+S+W has weight at most 24.

### Gap one

Suppose weight(B)>=29. There is just one doubling between
R and A. A pure prefix has chronological last gap 1, hence
as in [the phase-four reduction](PHASE_FOUR_EXACT.md)
B is P(3+2^(h+2)) up to a common shift, of weight at most
24. This argument to exclude pure prefixes at g=1 does not
need distinct gaps.

If a stale step occurred by phase 3, then weight(R)<=6
and weight(A)<=24, which gives weight(B)<=28. Otherwise
any stale step is at phase 4 or 5. We must have weight(R)=8:
if it is at most 7, a stale phase 4 has weight at most
7+4=11 and the phase-5 cap is 22; a stale phase 5 after
a pure phase 4 has cap 14+7=21. Both violate
weight(A)>=23, which follows from weight(B)>=29 and
at least two carries. R now has distinct injective
three-factor labels.

Let T be the initial phase-4 vertex. If phase 4 is stale,
T must have weight 12 and phase 5 must be pure to reach
weight(A)>=23. The one available doubling is then between
T and A, and A=3T. T must sum a phase-3 shift S and
a phase-2 value Q. If S<R then S<=R/2 and the first
phase-3 value is at most R/2, so Q<R/2, contradicting
T>R. Thus T=R+Q and B=4R+3Q, of weight at most 16.

If the stale step is at phase 5 only, then weight(T)>=15
so T uses two phase-3 shifts. If the sole doubling is before
T, T must use 2R (otherwise T<=2R). If it follows T,
T must use R, and A must use 2T: T plus a stale operand
at most R would not exceed 2T. In both cases A is a raw
sum of 2R and two other shifts S,W of the same phase-3
core. Including R, B has 32 raw terms, so at most three
carry operations are allowed. A repeated copy of R or 2R
in that raw sum would already cost at least eight carries.
No phase-3 shift exceeds 2R among the operands involved,
so S,W must both be at most R/2.

If 2R has a bit at r or r-1, the three-factor support of R
has a subset sum 1 or 2 respectively (by reflecting at its
top). Its gaps are distinct, so the support then includes
a factor of gap 1 or 2, respectively. Matching choices
of the other two factors exhibit four disjoint collisions
between 2R and R. Thus 2R has neither bit. Also R cannot
have a bit at r-1, which would mean the gap 1 is present.
To reach r+2 in at most three carries, the two mandatory
carries at r and r+1 must be fed by a carry at r-1. But
only S,W can supply bits at r-1, requiring both to equal
R/2; that repeated copy alone forces eight carries.
This excludes weight >=29 at g=1.

### Gap two, borderline prefix

The only remaining non-distinct-pure case at g=2 has
weight(A)=24, weight(R)=8, weight(B)=29 and exactly
three carries, starting at r. A and R overlap only at r.
They share a binomial core P of at least two factors
of total span H>=3, with both operands admitting
injective labels using the core and respective outer
offsets. To see this:

* A stale phase-4 step must use saturated phase 3 and
  phase 2 inputs of weights 8 and 4, with no carries,
  and phase 5 must be a carry-free pure lift. The two
  phase-2 factors are shared.
* A stale phase-5 step must use a saturated phase-4
  lift of phase 3 and a saturated phase-3 shift; all
  three phase-3 factors are shared.
* With pure lifts but a repeated gap q, replace the
  repeated pair by 1+2^(q+1)+2^(2q). This leaves
  24 raw terms, hence no remaining collisions. Since
  R is saturated, at most one factor of the pair
  belongs to it; at least two untouched ones are shared.

A stale step earlier than phase 4 would contradict the
saturation of R. At the unique overlap r, R uses all
common factors. The A label must use none, since removing
a common selected factor from both labels creates another
overlap. But each outer offset in A is at most lambda(A)-H
in its column coordinates, as the label with all common
factors extends it by H. Since r=lambda(A)-2 and H>=3,
no outer offset alone reaches r. This is a contradiction.

## Pure distinct prefixes and compression in any dimension

For g=2,...,10, let P=(1+2^x)(1+2^y)(1+2^z),
where x<y<z are the phase-3 gaps in sorted order. Write h,p
for the next gaps in chronological order. We have 1<=p<=g,
since the last lift requires p levels of literal doublings
after phase 4 begins. In A's odd-part coordinates put
H=h+p-g. Then

    A=P(1+2^h)(1+2^p),  R=2^H P,  B=A+R.

When H may be negative, multiply both sides by 2^(-H)
so all exponents are nonnegative. The distinct positive
gaps h,p imply 3-g<=H<0 in that case, so these offsets
are explicitly enumerated. Otherwise H is a fourth
nonnegative variable. Each raw position is a subset sum
of the variables plus an offset between 0 and g. For
H<0 this holds after scaling, with H fixed and three
variables plus a dummy zero fourth variable.

The following compression works in dimension d. Take
raw positions with coefficients 0 or 1, offsets differing
by at most c, and at most T terms per operand sum. Let
2^K>T and M=c+K. For every signed difference between
variable subset sums, preserve its exact integer value
if it lies in (-M,M); otherwise preserve the inequality
>=M or <=-M. Add nonnegative variable constraints; the
resulting cell is an integer linear system with coefficients
in {-1,0,1} and right sides bounded by M. This also keeps
order and distinctness of the relevant factor gaps by
including their affine comparisons, whose offsets here
differ by no more than g. Signs and exact short distances
between raw positions are preserved up to threshold K,
as offsets can differ by at most c. Split each multiset
at gaps >=K. The lower block cannot carry across such
a gap, because even T copies of its highest bit sum to
less than 2^K times that bit. Each block translates
rigidly within the cell, preserving its weight and its
normalized leading column.

Every integer point in such a cell has a representative
in the nonnegative box of side d D (M+1), where D is
the largest absolute determinant of a (d-1)-square
matrix with entries in {-1,0,1}. Indeed, by the
vertex/ray decomposition of a pointed polyhedron,
write the point as a convex combination of vertices plus
a nonnegative linear combination of at most d extreme
rays (conic Caratheodory). The polyhedron is pointed
because its variables are nonnegative. By Cramer's rule,
each vertex coordinate is at most d D M. An integer
direction of every extreme ray can be taken from signed
minors of d-1 independent active rows of the recession
system. Orient it into the cone, so its coordinates are
nonnegative and bounded by D. Subtract the integer
parts of the ray coefficients times these integer
directions. The point remains integral and in the cell;
each coordinate is now at most d D M+d D. This uses
standard polyhedral decomposition, not an algorithm
for addition chains. Compare the classical small
integer-witness perspective of
[Papadimitriou (1981)](https://dspace.mit.edu/entities/publication/9e3bac47-5459-4374-b9f2-2488412c6f05).

For this family d=4, D=4 (all 3^9 minors are checked),
T=40 and K=6. With c=g the box side is 16(g+7), at
most 272. Negative H is still enumerated separately:
the same bound applies to the core after the harmless
dummy fourth variable is kept zero. All lower bounds and
order constraints (including dummy zero) are included
in the cell. The highest raw position of both A and
B equals x+y+z+g+max(H,0) in scaled coordinates.
Thus the requirements on both leading positions,
and the weight, survive compression exactly.

## Exact verification

GMP C++ and native Python integer checks agree on count
and maximum for each (g,p) in the finite domain. The largest
weight in the domain is 28. The witness above is replayed
independently with chronological gaps (2,6,12,23,1),
retaining the shift H=22 of the phase-3 core. Counts
are counts of points in the explicit finite box, not counts
of addition chains.

    g++ -O3 -std=c++17 xilon_equality/phase_five_exact.cpp -o /tmp/xilon_phase_five -lgmpxx -lgmp
    for g in 2 3 4 5 6 7 8 9 10; do /tmp/xilon_phase_five $((16*(g+7))) "$g"; done | cmp - xilon_equality/phase_five_exact_certificate.txt
    python3 xilon_equality/phase_five_audit.py

Compare [Clift's five-small-step catalogue](https://additionchains.com/FiveSmallStep.html)
and [Thurber's carry analysis](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
The catalogue covers a different enumeration goal. It is not
a premise of the proof and no priority claim is made.
