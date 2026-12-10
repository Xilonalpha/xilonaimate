# Deficit-one leading gaps: same and consecutive phases

In a labelled addition chain let B=A+R be the first rise
that is not a literal doubling. A rise increases the leading
binary exponent. The phase counts small steps (those which do
not increase the leading exponent). Take A from phase t, and put
g=lambda(A)-lambda(R), with A>=R. This note classifies attainable
g when B has exactly 2^t-1 ones and R belongs to phase t or t-1.

| Phase t | R in phase t | R in phase t-1 |
| --- | --- | --- |
| 1 | none | 1 |
| 2 | 1, 2 | 0, 1, 2 |
| t >= 3 | 1 through 2^(t-1)-1 | 0 through 2^(t-2)-1 |

Phase zero cannot have a first nondoubling rise. The table
classifies gaps, not all witnesses or endpoints, and makes
no claim for operands differing by two or more phases.

## Phases t>=3

For the same-phase column, distinct operands are shifts of the
same odd part: a repeated operand from the current phase
would either immediately double the previous value or fail to
exceed it. The shifts therefore have positive gap. The
[half-shift](HALF_SHIFT.md) and [boundary](HALF_BOUNDARY.md)
theorems rule out deficit one at or above 2^(t-1).
Conversely in [the full-block construction](BLOCK_LAWS.md),
take M=2^(t-1), A's odd part (2^M-1)(1+2^(M+1)),
and any 1<=g<M. The exact law gives deficit one.
For consecutive phases combine
[MIXED_GAP_RANGE.md](MIXED_GAP_RANGE.md) for t>=4 with
[QUARTER_LOW_PHASE.md](QUARTER_LOW_PHASE.md) for t=3.

## Phase one

In a prefix before the first nondoubling rise, the phase-zero
values are powers of two. The first small step sums two
distinct powers, so all phase-one values have two ones. For
same-phase inputs the odd part is a product of the odd part
of A and a positive odd binomial greater than one; the output
cannot have weight one. For consecutive phases let R=2^k.
To get weight one at the next level from an A of level v,
we need A=2^(v+1)-2^k. Its binary run has length v+1-k,
so the weight-two condition gives k=v-1 and g=1. The
chain (1,2,3,4), with 4=3+1, realizes this.

## Phase two, consecutive phases

Here R has weight two. By [the carry-length bound and
Thurber's carry identity](PROOFS.md), for deficit one we have
g+1 <= weight(A)+2-3 <= 3. Thus g<=2. The table below
shows all witnesses. At g=2, all three carries are mandatory
and the phase-two prefix saturates. Its odd part is a pure
two-factor product with four distinct subset sums. The
minimum carry path forces three leading ones, so reflection
of these sums gives A's odd part 15. If its leading column is
3 in normalized coordinates, R's is 1. Its odd part is
either 3 (remove the gap 2) or 5 (remove the gap 1). The
first gives two overlaps, exceeding the minimum path; the
second scales to the witness A=30,R=5. Thus this extremal
gap has a unique pair up to common scaling by a power of two.

## Phase two, same phase

The carry budget gives g+1<=2 weight(A)-3<=5, so g<=4.
If g>=3, A has weight four and at least three leading ones.
Its saturated two-factor support is symmetric, and the
leading and trailing runs of length three must overlap
(otherwise there are at least six occupied columns); their
union is contiguous. Thus the odd part of A is 15. At
g=4 no rise occurs; at g=3 the rise still has four ones,
so neither yields deficit one.

At g=2 and weight(A)=4, the mantissa needs at least two
leading ones, so the first sorted binomial gap must be 1
(if both distinct gaps are at least 2, the normalized
product is at most (5/4)(9/8)<3/2). Thus the odd part of
A is 3(1+2^h), h>=2, and the odd part of B is
15(1+2^h). For h>=4 there is no rise; for h=2 or 3 the
rise has weight four. The remaining case weight(A)=3
has exactly three carries, forcing at least three leading
ones and hence odd part 7. It gives the same-phase
g=2 witness below, and is unique up to scaling.

## Witnesses and a catalog warning

| t | Phases | g | A | R | B |
| --- | --- | --- | --- | --- | --- |
| 1 | consecutive | 1 | 3 | 1 | 4 |
| 2 | consecutive | 0 | 15 | 10 | 25 |
| 2 | consecutive | 1 | 15 | 6 | 21 |
| 2 | consecutive | 2 | 30 | 5 | 35 |
| 2 | same | 1 | 54 | 27 | 81 |
| 2 | same | 2 | 28 | 7 | 35 |

The two witnesses for 35 have the same weight, phase count,
leading gap and endpoint but different operand phases.
An endpoint list alone therefore cannot recover this
classification; a comparison with catalogued graphs needs
to preserve the labelled choices. This does not claim that either
chain or endpoint was missing from [the classical low-phase
work](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
or [Clift's catalogs](https://additionchains.com/SmallStepEnumeration.html).
No priority claim is made for the table or its examples.

    python3 xilon_equality/gap_spectrum.py | cmp - xilon_equality/gap_spectrum_regression.json
