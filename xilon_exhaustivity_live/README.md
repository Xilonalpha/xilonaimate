# Eleven retained operations: all placements of both rises

This independent audit reconstructs the candidate universe outside the
old SQLite inventory. It changes no original file, historical exclusion,
or count of the currently registered residual cases. It uses no premise
from Clift's proof. For terminology and context only, compare
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).

## Which configurations must a proof cover?

A hypothetical counterexample may be represented by a shortest chain.
Every nonfinal value of that chain must be used. Contract consecutive
doublings into blocks and remove a terminal doubling run if present
(doing so preserves binary weight and number of small steps). Each
nonfinal block must then have a read by a later block, or the whole
block would have no path to the endpoint, contradicting minimality.
Each retained sum expands into a multiset of powers of two; its formal
weight is the size of that multiset and bounds its Hamming weight.

At f=11 and nine small steps, the two retained rises can occur at any
two distinct positions in 2 through 11. Operation 1 cannot rise: its
summands are distinct powers of two available up to the current peak.
The two independent topology generators reconstruct the whole formal
weight >512 universe of 16,055 topologies. Their cross product with
those 45 colour pairs gives all 722,475 candidate configurations, not
just the 144,495 where the second rise is terminal.

## Three independently checked pruning rules

1. **Order.** A retained addition with sorted parent blocks (p,q) must
   use the peak of p: otherwise both summands are at most half that
   already attained peak (or p contains only one value). If a later
   retained sum has major block no newer and minor block strictly older
   than those of an earlier sum, it cannot strictly exceed that sum.
2. **Rise phase.** Write r(i) for the number of rises through retained
   operation i; r(0)=0. For v>p, the level difference from the peak of
   block p to the peak just before operation v is at least
   r(v-1)-r(p). The only additional contributions are the nonnegative
   numbers of doublings in blocks p+1 through v-1. Thus a rise at v
   cannot use major source p if there is another rise strictly between
   p and v: two summands below 2^L cannot reach 2^(L+1), where L is the
   current peak level.
3. **Carry and weight.** On a realizable rise, the major operand must
   have level L, and the level of any copy from block q is at most that
   of that block's peak. A carry starting at or below the leading bit
   of the minor operand must propagate up through column L. This forces
   at least 1+r(v-1)-r(q) departing carries, and each departing carry
   reduces the output Hamming weight by one versus the sum of input
   weights. Bound each vertex by the sum of its parent caps minus this
   minimum for rises; no transport is subtracted at other operations.

   At and after the first rise j, there is also a cap 2^(v-1) for
   each vertex v>=j. For j itself: if any step up to j omits its
   latest parent, its formal weight *and the peak formal weight*
   at that step are at most half the unrestricted 2^i cap, and this
   propagates. Otherwise the latest-parent prefix is in the domain
   of the [independently checked first-rise catalogue](../xilon_family_transfer/).
   Indeed j<=10; when its formal weight is above 2^(j-1), append pure
   latest-parent vertices to length ten so the catalogue exceeds the
   formal threshold 512. This only uses the abstract prefix domain;
   no numerical extension with a prescribed rise pattern is assumed.
   For v>j, the cap propagates because all earlier vertices, including
   those before j, are bounded by 2^(v-2), and shifts preserve weight.

The checker compares two calculations, one tracking the levels and
recursively bounding the output, the other explicitly counting rises
between the relevant vertices. A remaining cell is an unresolved
necessary-condition candidate, not an actual counterexample or a claim
of realizability. Old historical exclusions not yet verified remain
a separate obligation. The inventory scope is f=11; f>=12, and any
reduction from unbounded f, remain separate obligations.

## Reproduce

Use the read-only SQLite in the
[original reproduction archive](../xilon_inventory_audit/README.md).
The upstream first-rise proof has its own replay instructions above.

    python3 xilon_exhaustivity_live/audit.py /path/to/checkpoint410.sqlite > /tmp/ks-colour-audit.json
    cmp /tmp/ks-colour-audit.json xilon_exhaustivity_live/receipt.json

Each unresolved omitted pair is inserted into the same checksum in
canonical order on replay. The report separates absent terminal-rise
pairs from all pairs where the second rise occurs before operation 11.

## Stronger audit and shared obligations

Use `--omitted-manifest` to stream canonical JSONL records `[graph,[j,r]]`
to a newly created file. The base rule makes 144,242 records, matching
SHA-256 `01672aa8ffa235d1533946981548823fe62b8f4effe19e51f31d307a416de943`.
The manifest is generated locally rather than committed.

With `--extra-toll`, include in the minor-to-current level gap every
intervening block that necessarily has a doubling. In particular,
if an addition reads both operands from its own preceding block, that
block has at least one doubling: otherwise both operands would have to be
its sole value and their sum would itself be a consecutive doubling, not
retained. Count these blocks from q+1 through v-1, independently of the
already charged intervening rises. The two check formulations compare
with this additional exact toll as well.

    DB=/path/to/checkpoint410.sqlite
    python3 xilon_exhaustivity_live/audit.py "$DB" --extra-toll --omitted-manifest /tmp/ks-omitted.jsonl > /tmp/ks-colour-doublings.json
    cmp /tmp/ks-colour-doublings.json xilon_exhaustivity_live/receipt-doublings.json
    python3 xilon_exhaustivity_live/families.py /tmp/ks-omitted.jsonl /tmp/ks-colour-doublings.json > /tmp/ks-families.json
    cmp /tmp/ks-families.json xilon_exhaustivity_live/families-receipt.json

The stronger scope leaves 135,359 omitted candidates (109,562 nonterminal
second rises and 25,797 terminal second rises), i.e. 8,883 fewer than the
base replay. Its SHA-256 is
`9abb69f7469e95b8af6363f90acb8421a8de45cf8027c462b78fbe4f941c5931`.
Overlap between these filters and previously recertified historical
exclusions has not been credited here.

The original nine-small-step endpoint obligation reduces to a sufficient
shared proof obligation on each prefix ending at the second rise r:
prove that prefix's endpoint has weight at most 2^(r-2). All earlier
vertices are already below or at that cap, by their formal bounds before
the first rise and by the propagated 2^(v-1) bound afterward. Each
remaining step (even mixed or skipping) at most doubles the current
weight cap, giving 2^(11-r) times 2^(r-2), or 512. The 135,359 omitted
candidates are mapped by this implication to 86,284 distinct sufficient
proof obligations, including 60,487 nonterminal-rise heads. The largest
such family currently has 49 continuations. The second receipt gives
the counts by both rise positions. Grouping does not itself close a
single candidate.

## Frozen latest-parent head proofs

When every retained step of a head uses the latest block, divide
each base by the accumulated consecutive-doubling scale. Its
normalized recurrence is U_(i+1)=U_i+2^(-g_i)U_q. The minor gap
g_i is a nonnegative integer. It is at least one for a pure
latest-parent operation (equal peak copies would have been a
consecutive doubling and contracted out). For mixed source q,
it is at least the number of pure steps in blocks strictly
between q and i, each requiring a doubling in its block.
These exact inequalities are regenerated by the verifier, not
accepted from the producer. No sorting or exchange of gaps is
imposed. The arithmetic proof checks both rises and weight
at most 2^(r-2), over all exponent sizes allowed by the relaxed
gap inequalities.

The frozen strict archive has 97 independently verified heads
covering 4,196 omitted candidates of the stronger audit. Counts
may overlap other head archives, so take a union of head keys
rather than adding counts. The verifier regenerates each head's
multiplicity from the digest-bound omitted manifest and uses the
exact Python checker, not the C++ producer.

    python3 xilon_exhaustivity_live/close_families.py /tmp/ks-omitted.jsonl xilon_exhaustivity_live/receipt-doublings.json --archive xilon_exhaustivity_live/strict-heads.xz > /tmp/ks-strict-heads.json
    cmp /tmp/ks-strict-heads.json xilon_exhaustivity_live/strict-heads-receipt.json

The 160 selected proof-search jobs had r<=8 and a latest-parent head,
prioritized by continuation multiplicity. Producer resource limits
and nonclosures are not proof and are not in the archive.

## Combine archives without double counting

Reconstruct the separate [general head archive](../xilon_sorted_rises/)
and run both exact archive verifiers; the union script checks both
replay receipts, independently regenerates the multiplicities from the
same manifest, and counts each shared head once.

    D=xilon_sorted_rises/mass_data/continued
    cat "$D"/family-heads.xz.part-* > /tmp/ks-family-heads.xz
    E=xilon_exhaustivity_live
    python3 "$E"/union.py /tmp/ks-omitted.jsonl "$E"/receipt-doublings.json "$E"/strict-heads.xz "$E"/strict-heads-receipt.json /tmp/ks-family-heads.xz "$D"/family-heads-check.json > /tmp/ks-head-union.json
    cmp /tmp/ks-head-union.json "$E"/head-union-receipt.json

## Historical re-audit

The older mantissa replay and order audit certified 3,641 of the 8,559
historical removals. The stronger exact transport toll independently
recertifies 2,176 of the remaining 4,918, after subtracting previous
memberships rather than adding aggregate counts. This leaves 2,742
outstanding historical exclusions. This count does not subtract
anything from the narrower open register or the omitted-cell count.

    python3 xilon_exhaustivity_live/history.py "$DB" xilon_history_audit/history.json.gz > /tmp/ks-history-colours.json
    cmp /tmp/ks-history-colours.json xilon_exhaustivity_live/history-receipt.json
