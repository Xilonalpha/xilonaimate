# Boxed relative exponents and mandatory binary carries

This is a further independent XILONAI certificate format for the
ten-reduced-operation, one-rise class. The reduction and recurrence
are in the [one-rise audit](../xilon_one_rise/README.md).
For literature context on binary digit sums and carries, see
[Adams-Watters and Ruskey (2009)](https://cs.uwaterloo.ca/journals/JIS/VOL12/Ruskey2/ruskey14.pdf);
the following rules are proved directly, without using any external
bound on addition chains.

## Certificate rules

A box records a lower and optionally upper integer bound on each gap.
An omitted upper bound means infinity, not a cut-off. The verifier
checks the gap constraints and sorting inequalities, then replays
explicit coordinate cuts:

- The mass polynomial has positive coefficients and is monotone
  decreasing in every gap. To prove an upper bound k on gap i,
  evaluate terminal mass with i at k+1 and all other gaps at their
  minimum. A value strictly below 2 excludes the entire tail.
- To prove a lower bound k, evaluate the preceding mass with i at
  k-1 and other gaps at their maximum (infinity suppresses that
  multiplier). A value at least 2 excludes that range under the
  first-rise constraint, or covers it by a certified earlier
  rise in transfer mode.
- Both sides of the mixed-gap Diophantine constraints, and both
  endpoints of the verified gap orderings, may be propagated.
  A split at k covers g_i <= k and g_i >= k+1, including infinite
  tails. Both branches are required.

## Guaranteed transports

Once fixed gaps are substituted, group each term by its set of
still-symbolic gaps. Expand each resulting positive dyadic
coefficient in binary. Treat its 1s as individual tokens shifted
by the still-symbolic gaps of the group. Their number C is exactly
the sum of the coefficient weights. For each token, put its
symbolic gaps at their lower bounds to get an optimistic value.

Let B be the target weight cap and suppose C > B. If the sum of
the largest C-B optimistic tokens is strictly below 2, no such
subset of actual tokens can assemble the leading bit at or above
2 required by the rise. Indeed, ordinary binary reduction merges
two equal-weight tokens into a new token of twice their weight.
The ancestry of the final leading bit consists of distinct
original tokens whose sum equals that bit. There must be at least
C-B+1 ancestors, and their assembly takes at least C-B merges.
Every merge reduces the token count by one, so the final weight
is at most B. This rule certifies carries *between* groups even
though their relative shifts remain unbounded.

The producer uses scaled integers and the verifier uses exact rational
arithmetic for domain bounds and transport values. Transfer-mode
certificates must find all required shorter certificates already
verified. Invalid cuts, missing halves and unresolved search branches
do not count. The package does not use or change the 11-operation
ledger, and it does not by itself cover all ten-operation cases.

## Replay the frozen run

    xz -dc xilon_gap_domains/base.jsonl.xz > /tmp/one-rise-base.jsonl
    xz -dc xilon_gap_domains/boxed.jsonl.xz > /tmp/one-rise-boxed.jsonl
    python3 xilon_gap_domains/check.py --base /tmp/one-rise-base.jsonl /tmp/one-rise-boxed.jsonl

The supplied base combines compatible [earlier trees](../xilon_one_rise/).
For an additional run, pass that base to produce.py. Check any result
before reporting it as certified. The compact snapshot and receipt
are not altered by this command.

## Frozen result

The replay covers 810 of 990 coloured cases, including every colour
for six topologies. There are 208 verified distinct prefixes. The
boxed certificates add 107 cases beyond the frozen base supplied here.
The previous public checkpoint covered 651 cases in total. The 180
remaining coloured cases are represented by prefix and multiplicity
in pending.json; the sum of those multiplicities, not the file length,
is the remaining case count. No new exclusions are claimed for the
eleven-operation ledger.
