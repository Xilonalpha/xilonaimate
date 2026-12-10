# A uniform 7/8 family at the first rise across two phases

Write M(t) for the largest binary weight at the first
non-immediate-doubling rise of a labelled increasing chain
when the operands have phases t and t-2. The phase counts
small steps. Then

    M(t) >= 7*2^(t-3)       for every t>=3.

The lower bound equals the exact maximum at t=3,4,5.
It is **not** an upper bound proved for all t. This gives
a specific all-phase question: can a nonseparated
construction ever beat 7/8?

## Separated lift of an entire labelled chain

Let C be any labelled chain through its first nonliteral
rise at B=A+R. For integer h>=bit_length(B), start a new
chain at 1, double h times, then form F=1+2^h in a
small step. Reproduce C starting from F instead of 1:
copy every parent pair and multiply every value by F.
For every value n in C, its two shifted copies in nF
are disjoint. Thus

    lambda(nF)=h+lambda(n),    weight(nF)=2*weight(n).

All comparisons and immediate doublings are preserved;
each copied small step and rise keeps its type. In the
copied final step both phases increase by one, and their
difference and leading gap are unchanged. Weight doubles.
Consequently the weight divided by 2^t is unchanged.
The construction is for labelled chains, not a claim about
preserving shortestness.

## Explicit family

Use the verified base A=495, R=80, B=575 from phases
3 and 1, with gap 2 and weight(B)=7 (see
[the older-phase boundary](OLDER_PHASE_BOUNDARY.md)).
For t>=3 put N=2^(t-3) and

    Q_t = sum_{i=0}^{N-1} 2^(10*i)
        = (2^(10*N)-1)/(2^10-1).

The chain with operands 495*Q_t and 80*Q_t and output
575*Q_t has phases t and t-2, gap 2, and weight 7N.
Indeed Q_t is the product of factors with gaps
10,20,40,...,10*2^(t-4) (empty product at t=3).
At each lift the gap is the bit length of the previous
output, starting at 10. Thus all copies remain
separated, and the formula follows.

For completeness the maximum at t=3 is 7. A value
with at least eight ones would need g<=1 by the carry
budget (the operands have at most 8 and 2 ones).
The same budget forces e_A<2, so the prefix is pure.
The last pure small step needs at least one doubling
between the phase-2 and phase-3 starts, hence g>=1.
For g=1 the last gap is exactly 1 and B is an overall
shift of P(3+2^(h+2)) for the phase-1 odd base P
of weight 2. This gives weight at most 6, a contradiction.
For [t=4](PHASE_FOUR_EXACT.md) and
[t=5](PHASE_FIVE_COMPRESSION.md) use the separate exact
proofs; neither relies on the lifting argument for its
upper bound.

## Removing a separated factor in a pure prefix

Assume every small step before B uses two shifts
from the immediately preceding phase. Suppose one such
step, at or before the phase of R, adds Q and 2^h Q,
with F=1+2^h. After this step, every later literal
doubling or pure small step through the cut produces
a multiple of F. Both actual operands and the output
are among these multiples. If h>=bit_length(B/F),
there is an explicit inverse:

1. Keep the original chain up through the earlier
   operand Q.
2. Erase the segment through the chosen small step
   and replace its output QF by that existing Q.
3. Divide the remaining vertices by F and replay their
   chosen parents; the final sum uses the divided A,R.

The parent references exist: after the chosen step each
pure transition uses only vertices in the previous phase,
which starts at or after QF, and the final two operands
both belong to phases at or after the chosen step. The
divided values are at most B/F. Each copied value's
leading column drops by exactly h, so all copied
small and big steps keep their types. No new nonliteral
rise appears. The two operand phases both decrease by
one and the weight halves. This is a safe reduction only
under the separation and parent hypotheses; it cannot
remove arbitrary overlapping factors.

Compare the classical [Brauer constructions](https://www.additionchains.com/ScholzBrauer.html)
and the [Thurber–Clift account of small steps](https://doi.org/10.1016/j.disc.2020.112200).
The elementary product trick is not a priority claim;
the statements here concern the specified first rise
and retention of actual operands.

    python3 xilon_equality/separated_lift.py
