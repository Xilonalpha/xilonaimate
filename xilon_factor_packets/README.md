# Factor packets and bounded token placement

This extension continues the independently verified
[gap-box proof](../xilon_gap_domains/README.md) for ten reduced
operations. Background: [Thurber, 1973](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
No theorem from that reference or from an external proof of
Knuth–Stolarsky is a premise.

## Pure factors within mixed branches

Expand the reduced star recurrence backwards. A pure operation
contributes a factor 1+2^(-g_i), as its two operands have the same
source. For a mixed operation either stay on the main path, or take
its earlier-source jump and multiply by 2^(-g_i). For each chosen
set of mixed jumps there is a separate product of the pure factors
not skipped by those jumps, times an overall binary shift. Distinct
jump choices give distinct packets.

The independent checker reconstructs each packet a different way:
it groups monomials by their mixed variables and checks that the
remaining support is exactly the power set of the packet's pure
variables. Weight is subadditive under summation and submultiplicative
under multiplication of nonnegative dyadics, by binary expansion.
A product of m pure factors thus has at most 2^m bits, and any fixed
subproduct bounds the product by its weight times 2 for each
remaining factor. If a packet's unscaled pure product has mass at
least 2, the project's already published binomial certificate gives
the 2^(m-1) bound for m <= 10. Our replay checks the original sorted
binomial tree for every nonvacuous pair needed, not a quoted result.
When there are no mixed jumps, the single packet is the whole
terminal mass; the assumed rise itself supplies the lower binade.

## Bounded positions and collision-driven splits

A token whose free gaps all have finite upper bounds can occupy
only an explicit integer interval of bit positions. If at most M
of T such tokens can be matched to distinct positions, at least
T-M duplicates are forced (counting multiplicity). At a position
with b of those original tokens, one can immediately make
floor(b/2) disjoint merges, and floor(b/2) >= (b-1)/2.
Consequently at least ceil((T-M)/2) transports are forced; the
verifier subtracts only this many. For example, three equal tokens
can yield two bits, so subtracting all the duplicates would be
incorrect. The producer uses greedy interval matching, and the
verifier computes maximum matching directly.

The producer can also prioritize gap choices that are predicted
to create exact carries. The complete branches are still checked;
the search heuristic is not used as a proof rule.

## Reproduce

    xz -dc xilon_gap_domains/base.jsonl.xz > /tmp/base.jsonl
    xz -dc xilon_gap_domains/boxed.jsonl.xz > /tmp/prior-boxed.jsonl
    xz -dc xilon_factor_packets/delta.jsonl.xz > /tmp/new-boxed.jsonl
    python3 xilon_gap_domains/check.py --base /tmp/base.jsonl --prior-boxed /tmp/prior-boxed.jsonl --packets /tmp/new-boxed.jsonl
    (cd xilon_factor_packets && python3 -m unittest -v test_packets)

## Frozen result

The replay extends 810 to 842 certified coloured cases out of 990.
Across these, 240 distinct first-rise prefixes are verified and all
colours are covered for 35 topologies. The remaining 148 cases are
listed by prefix in pending.json. The delta mixes completions of the
prior transport search and trees from the new packet/placement search;
it does not credit all 32 to the latest rule. No eleven-operation
ledger entry is removed.
