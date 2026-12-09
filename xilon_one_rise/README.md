# Ten reduced operations, one rise: exact partial closure

This XILONAI derivation uses no external addition-chain theorem. For
terminology compare [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift's Crouton paper](https://www.additionchains.com/crouton.pdf).
The proof below neither uses nor claims priority over their results.

## Scope and transfer

Fix an increasing live chain with nine small steps and ten operations
other than consecutive doublings. After contracting the doubling runs,
there is exactly one reduced rise. Formal terminal weight (number of
leaves after expansion) upper-bounds digit weight. The companion
inventory audit produces 110 chronological live topologies above 512.
At every operation in each such topology the most recent reduced
value is one parent. Its latest copy must be the current peak: if not,
when doublings occurred both operands are at most half the peak,
which cannot give a strictly increasing chain. When no doublings
occurred the latest reduced value has only one copy. The first
retained addition sums two different powers of two and cannot rise.
The nine candidate positions 2 through 10 give 990 coloured cases,
with 378 distinct coloured prefixes ending at the unique rise.

It is enough to prove weight at the first rise, at operation j, is
at most 2^(j-1). Every earlier vertex has formal weight at most
2^(j-1). At each later retained operation weight is at most the sum
of the two operand weights; shifting preserves weight. Induction
gives the final bound 512. The reasoning also applies to the abstract
recurrence below.

## Relative exponents and the unbounded region

Use zero-based indices for reduced operations. Let D_i count the
doublings immediately before operation i, and p_i be the older
parent index (p_i = i for a pure operation). Divide the value after
operation i by 2^(D_0+...+D_i); take the root as U_0 = 1. Then

    U_(i+1) = U_i + 2^(-g_i) U_(p_i).

For a copy shifted by u <= D_(p_i), telescoping shows
g_i = sum(D_t for p_i <= t <= i) - u. For pure operations g_i >= 1
and D_i >= g_i. For a mixed operation this implies the integer
inequality g_i >= sum(g_t for pure t with p_i < t < i).
With consecutive doublings scaled out, the first rise at operation j
is characterized by U_(j-1) < 2 <= U_j. All exponents may be arbitrarily
large. A branch fixes individual gaps or guards them from below.
No largest gap is assumed.

1. For the upper sign, put each gap at the known lower bound.
   Upper mass below two rules out the final rise. For the lower sign,
   discard positive contributions containing a free gap. If the
   lower mass of the previous vertex is at least two, the rise was
   earlier. A contradictory fixed mixed-gap bound also closes a leaf.
2. Expand the terminal expression and group monomials by their
   exact set of free-gap variables. Within a group the binary shift
   from free variables is common; compute the fixed coefficient's
   binary carries exactly. The total digit weight is bounded by the
   sum of those coefficient digit weights, even if groups overlap.
3. Two gaps may be sorted only when their exchange preserves the
   relevant prefix polynomials, lower bounds and Diophantine constraints.
   In transfer mode all shorter possible first rises in the same
   topology prefix are already independently certified. Then an earlier
   rise closes by the preceding transfer argument rather than exclusion.
   This permits sorting with only the terminal polynomial invariant.
4. An internal node splits a gap with lower bound k into g = k
   and g >= k+1, the full complementary branch on integers; verified
   sorting propagates the bound within its group. A search budget is
   never a certified closure.

The producer proposes arithmetic trees using positive term lists
and one independent chronology enumerator. The checker imports neither
the producer nor its search heuristics. It checks signs and propagates
coefficient groups, checks exchanges, transfers and every branch, and
recomputes coverage using the other inventory enumerator. Neither
program uses floating point.

## Reproduce

    python3 xilon_one_rise/produce.py --budget 25000 --transfer > /tmp/one-rise.jsonl
    python3 xilon_one_rise/check.py /tmp/one-rise.jsonl
    gzip -dc xilon_one_rise/certificates.jsonl.gz > /tmp/one-rise-frozen.jsonl
    python3 xilon_one_rise/check.py /tmp/one-rise-frozen.jsonl
    (cd xilon_one_rise && python3 -m unittest -v test_check)

The snapshot can combine valid trees from the basic, Diophantine and
transfer runs. It is not a proof of the complete ten-operation class.
No count in the separate eleven-operation (2,448 open) inventory is
changed.
