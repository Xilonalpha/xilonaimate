# Age bound for the operands of the first nondoubling rise

A **rise** increases the leading binary level by one. Here B is the
first rise that is not an immediate doubling; there may be more
such rises later. Write t for the small-step phase at B, and
delta = 2^t - weight(B). An **old** operand is one from a phase
j<t. A phase counts small steps so far, not chronological distance.

## Theorem

If one operand A is from phase t, the other operand R is from phase
j<=t, and delta>=0, then

    t - j <= 2^j + delta.

In particular, at equality the age of an old operand is at most 2^j;
at deficit one it is at most 2^j+1. This bound is proved independently
of the population theorem. It is local to the first nonliteral rise;
later rises could invalidate the prefix rigidity used here.

### Proof

Before B, phase u has weight at most 2^u: doubling preserves weight
and a small step at most doubles the preceding phase's maximum.
Write d_A=2^t-weight(A), d_R=2^j-weight(R), so both are nonnegative.
By the exact carry identity, the outgoing-carry count is

    C = 2^j + delta - d_A - d_R.

Let m=2^j+delta. At least one carry is needed for a rise, hence
d_A<=m-1. Suppose t-j>=m+1. Then t>=2 and
2^(t-2)>=2^(j+m-1)>=m, the last inequality following from
2^(m-1)>=m for every integer m>=1. Thus d_A<2^(t-2).

Apply the no-nonliteral-rise rigidity argument from
[PROOFS.md](PROOFS.md) to the prefix ending at A. Explicitly, an old
operand at any small step of phase k>=2 would cap that entire
phase at 2^(k-1)+2^(k-2), and after the remaining small steps would
give d_A>=2^(t-2). Thus every small step through A uses distinct
shifts of a single base from the previous phase. Each such step
requires a literal doubling since the previous phase began. In
particular, among the t-j small steps after R, those in phases
j+2 through t each require a doubling *after* R. The leading
level of A exceeds that of R by at least t-j-1.

Since the addition creates a level beyond that of A, an outgoing
carry must cross every column from the leading level of R through
that of A inclusive. Hence C>=t-j>=m+1, in contradiction with C<=m.

## Which operand has the current phase near equality?

For delta=0, at least one operand is from phase t: otherwise their
combined weight is at most 2^t before any carry. For delta=1,
if neither operand is from phase t, both must have phase t-1,
must be saturated, and there must be exactly one carry. Distinct
values within a phase have distinct leading levels, so they would
require at least two carries. Reusing the same saturated value
produces 2^(t-1) carries when doubled, thus t=1 is the only
possibility. This exception is a phase-zero power of two used twice
to reach the next power; e.g., 1,2,3,4 with 4=2+2.

Consequently, a phase-zero operand is impossible at a saturated
first nonliteral rise with t>=2, or a deficit-one first nonliteral
rise with t>=3. For an exact check in phase zero, write the old
operand as 2^k and let m_A be the leading level of the current-phase
operand A. For B to rise, A=2^(m_A+1)-2^k+r with 0<=r<2^k
and k<=m_A. The carry count is precisely m_A+1-k, so

    delta = d_A + m_A - k.

The equality exclusion is attained at t=1 (1,2,3,5 with 5=3+2).
The deficit-one exclusion is attained at t=2 (1,2,4,5,10,15,19
with 19=15+4). These examples are regression checks, not novelty
claims; low-phase endpoints are covered by known classifications.

## Scope and verification

Combined with [the suffix theorem](SUFFIX.md), the result restricts
the possible operands of the **unique** nonliteral rise in a
near-saturated chain. It does not settle equal-phase operands,
the full set of possible values at the rise, or chains with
multiple interacting rises. The proof uses
[Thurber's exact carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and the project's independently derived prefix rigidity.
Compare [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html)
and the [recent proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md).
No priority claim is made.

    python3 xilon_equality/cut_inputs.py --test | cmp - xilon_equality/cut_input_regression.json
