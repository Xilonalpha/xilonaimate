# Exact tail reduction after the last nonliteral rise

This gives a structural reduction for arbitrary s; it does not yet
classify the possible anchors. No assumption on their size or on the
number of prior nonliteral rises is made.

Use the notation of [PROOFS.md](PROOFS.md). Consider a legal labelled
chain with endpoint phase s and deficit D, and suppose every prefix
has nonnegative deficit. This hypothesis can be verified by exact
replay on a finite certificate. For the structural statement about
all chains it is also a consequence of the known population inequality.
The implication below is proved directly and invokes neither a lemma
of Clift nor the reduction of his counterexamples.

## 1. Forced tail and its exact budget

Let t be the phase of the last nonliteral rise. Necessarily t >= 1:
before any small step, induction gives consecutive powers of two
as the only possibilities for raising the binary level. Put
b = max(t+2, 2 + bit_length(D)), with bit_length(0)=0. Thus at every
phase j >= b, the chain has no cut in phase j-1 and 2^(j-2) > D.

Starting from the last small step, skip its trailing doubles.
If its phase j is at least b, its output deficit is at most D.
An operand from phase at most j-2 costs at least 2^(j-2)
in the exact local deficit identity. All other terms are nonnegative,
so both operands must be from phase j-1. That phase has a single
base (its first value) and subsequent doubles. The operands are
therefore shifts of that base. They are distinct, since doubling
raises the level, and the larger must be the immediate predecessor:
otherwise both are at most half that predecessor and the result
cannot exceed it. The deficit of the phase j-1 base is at most
floor(D/2). Repeat backward, using the original D as a sufficient
threshold at each stage. The same proof is valid when there were
many nonliteral rises before the last one.

If s>t, take H to be the value at the small step of phase
min(s,b-1). If s=t, take H to be the last cut value itself.
Write h for the phase of H and k=s-h. The endpoint is
2^u H times the product of k factors (1+2^g), with g>0.
Each pure small step may have its own common shift, and u also
includes the final doublings. For A = support(H), expand the
labelled multiset of columns a + sum_{i in I} g_i (a in A).
If its total outgoing carries count is R, the exact identity is

    D = 2^k (2^h - |A|) + R.

Here a unit carry replaces two tokens by a single token in the next
column and costs one. The bound bit_length(D) is sufficient, not
asserted sharp for every D.

## 2. Equality and deficit one: necessary and sufficient on the tail

For D=0 or 1, b=t+2, so if there is another small step after the
last cut, H is exactly the **first** such step. If k>=1, the
integrality of the exact budget forces H to be saturated. Equality
holds iff every labelled column is distinct. Deficit one holds iff
a single column z has multiplicity two, every other occupied column
is single, and z+1 is absent. Indeed, any duplicate costs one,
and the only duplicate makes a second carry iff its successor is
occupied. For k=0 the endpoint is a shift of H and no suffix test
is needed.

These conditions also generate legal pure extensions of a witnessed
saturated H: add g immediate doublings and then add the base.
The largest raw column is unique because all gaps are positive;
a sole carry into it would have an occupied successor and is excluded.
Thus there is no extra level increase. For deficit one, no carry
can occur at an earlier factor: the two tokens would duplicate
under every choice of subsequent factors. If a desired common shift
is positive, append that many final literal doublings.

When k>=1 and |A|>=2, the unique duplicate at deficit one must
use distinct anchor bits: a same-anchor relation would occur at
every anchor bit. The two gap subsets must be complementary:
a common inclusion or exclusion could be flipped in both,
creating another duplicate in a different column. For the resulting
nonzero anchor difference Delta there must be exactly one pair of
anchor bits at that difference, since any further pair gives a
second duplicate using the same two subsets.

More generally, for disjoint gap subsets U,V, let Delta =
sum(U)-sum(V), r=|U union V|, and let d(Delta) count a in A such
that a+Delta lies in A. When U and V are unequal, these give
d(Delta)*2^(k-r) pairwise disjoint labelled collision pairs:
use the same free subset of the remaining indices on both sides.
They are disjoint even if several pairs land in one column, since
the two subset patterns differ on U union V and each anchor
label is distinct within a side. Each disjoint pair costs at least
one carry in the full normalization. This provides a rejection
test for a whole signed relation, independent of enumerating
integer endpoints. It is not a sufficient test for arbitrary D.

## 3. The last rise cannot be bypassed at deficit zero or one

Suppose there is a small step H after the last rise B, and D<=1.
Then H is the first small step after B as above, and its own
deficit is at most one. Let P be the chain value immediately
before B. If both operands of H were earlier than B, then they
would have level at most that of P, whereas H's level is already
at least one higher.

If the phase loss is positive, it uses at least one deficit
unit, leaving no carry to reach that higher level. Otherwise
both operands are from phase t. Since every step within a single
phase raises the level, distinct operands have different leading
levels. A carry above the higher leading level then needs an
incoming carry there as well as an outgoing carry, using at
least two units. Finally, if both operands are the same value
Q, its weight is at most 2^t, less than 2^(t+1)-1 for t>=1.
These exhaust the possible ways of bypassing B, all
contradicting H's deficit budget.

Consequently B is always live, and its deficit is at most that
of H: after the last rise, any operand at or after B and before H
is merely a shift of B. Thus at equality, or at deficit one
with at least two later small steps, B itself is saturated.
With deficit one and exactly one later small step, a deficient
B can be used only once, must have deficit one, and the other
parent must be a saturated pre-rise phase-t value with disjoint
support from the shifted B. With no later small step, B simply
has the endpoint deficit.

## 4. What remains

With exactly one nonliteral rise the prefix before it has only
small steps and doublings. The reduction above does not classify
the saturated cut B itself, nor all ways to combine it with a
pre-rise value in the first small step after it. The known chain
1,2,4,8,12,13,26,39 shows repair at the rise, not afterward.
A nonnegative-prefix certificate is an explicit hypothesis, not a
claim that this module reproves the global population bound.

Related primary work: [Thurber's carry identity (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift's reduced graphs and vector chains (with Thurber, 2021)](https://doi.org/10.1016/j.disc.2020.112200).
The [Knuth–Stolarsky proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md)
concerns strict violations, not certification of the saturated tail.
No priority claim is made.
