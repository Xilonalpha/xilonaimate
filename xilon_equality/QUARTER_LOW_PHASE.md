# Three small steps: the low-phase boundary

This addendum extends the [sharp-quarter research note](QUARTER_NOTE.md)
from t>=4 to t=3. In the same labelled consecutive-phase
first-rise setting, one below saturation is attainable exactly
at g=0 or 1. This is not a claim of novelty for t=3 numerical
endpoints, which are covered by known low-phase enumeration.

## Necessity at the boundary

Here m=2, M=4. Above g=2, deficit one was excluded by
[MIXED_PHASE.md](MIXED_PHASE.md), including its explicit
t=3, g=3 case. At g=2 the budget gives e_A<=2 and
C=5-e_A-e_R. The operand A has at least two leading ones.

If e_A<2, the prefix is a pure product of three distinct
binomials. Its sorted first gap must be 1: the normalized
product with all gaps at least 2 is at most
(5/4)(9/8)(17/16)<3/2. If the second gap is 2,
the third must be at least 4 because the normalized product
for 1,2,3 is greater than 2. This is the two-block
case in section 3 of QUARTER_NOTE.md. If the second gap
is h>=3 and the third is k>h, this is the four-block
case there: k>=h+2 since the overlap otherwise costs
two bits. Both carry arguments hold at m=2:
M-k0+1=3>k0=2, M-1=3>k0, and the extra
three carries in the four-block obstruction are disjoint
from the mandatory three. So d=1 is impossible here.

If e_A=2, then e_R=0 and there are exactly three carries.
The only overlap is at r=lambda(R) in A-normalized
coordinates, and A contains [r,r+2].
If the prefix is pure with distinct gaps, the run of three
ones forces the exceptional list (1,3,4) by the mantissa
argument of [MIXED_QUARTER_EDGE.md](MIXED_QUARTER_EDGE.md);
the same three deletion obstructions apply (including m=2).

Otherwise both operands share a two-bit core P. As proved in
section 4 of QUARTER_NOTE.md, A has a carry-free trinomial
over P with offsets {0,b,c}, and R is a shifted binomial
multiple of P. Uniqueness forces r to be 0, b, or c.
The first is impossible by weight. If r=b then the highest
column of P is 1 and c=b+1, an internal overlap.
If r=c, the core has support {0,2}. Occupying [c,c+2]
forces b=c-1 to fill c+1, and disjointness forces c>=4.

For a repeated last gap j the trinomial offsets would be
{0,j+1,2j}; adjacency b=c-1 forces j=2, which
would make R overlap internally, contrary to its weight 4.
For a stale last small step the two ternary positions contributed
by its phase-2 operand must include c: otherwise the stale
value would exceed that later operand (a sum of two smaller
distinct shifts). The phase-2 binomial gap is therefore c
or c-b=1. In the first case R's lower block has a bit at 0,
an extra overlap. In the second R is the full interval
[c-3,c], also overlapping A at b<c. All cases contradict
the minimum budget.

## Sharpness and scope

The two constructions in [MIXED_GAP_RANGE.md](MIXED_GAP_RANGE.md)
work unchanged at t=3. Thus g=0 and g=1 are attained,
and g>=2 are excluded under the stated labelled first-rise
hypotheses. The numerical chain instances can overlap with the
[Flammenkamp/Clift low-phase catalogs](https://additionchains.com/SmallStepEnumeration.html).
No catalog is claimed to have been exhaustively matched to
labelled witnesses here.

    python3 xilon_equality/quarter_low_phase.py
