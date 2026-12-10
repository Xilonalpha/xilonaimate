# Cumulative outgoing carries on disjoint binary windows

The rule holds for any two nonnegative binary integers, including
an externally supplied bit of carry into a selected window. Count
a carry at its **outgoing column**. In a window of width w, if the
operand weights are at least a and b, the intersection of their
positions containing 1 has size at least max(0,a+b-w). Every such
column necessarily has an outgoing carry, regardless of its incoming
bit. Summing these lower bounds is valid on disjoint windows.

If adding raises the leading level from L to L+1, and the two
aligned leading positions have certified upper bounds u and v, the
outgoing carries at every column from min(u,v) through L are
mandatory. Above the actual smaller leading position, the smaller
operand has no bit, so a carry out in that part forces a carry in.
Trace backward from the required carry at L. Only this fixed
interval is charged; any extra windows must be outside it.
The actual ripple can be longer without being counted twice. For
example, 15+7 produces a carry at columns 2 and 3 from the rise,
and columns 0 and 1 from the lower two-bit window. In contrast,
counting the overlap and rise separately in 1+1 would count the
same single carry twice.

After computing each valid window's gain, ordinary weighted
interval scheduling finds a maximum-weight disjoint subfamily:
leave a column unused or append a window ending at that column.
The identity wt(x)+wt(y)-wt(x+y)=number of outgoing carries allows
this bound to propagate along the graph. Preexisting, independent
per-vertex weight bounds are combined by taking a minimum,
not by adding potentially overlapping carry counts.

## Exact interval popcount minimum

For unsigned integers A<=B, test A and every first-differing
position at which a zero bit of A can become one. Keep the more
significant prefix and set the entire lower suffix to zero. This
is the smallest element and a minimum-popcount element for that
prefix. Include it if it is at most B. There is one candidate per
bit position, not per integer. For a width-w window, first bound
the integer quotient after removing less significant bits.
If quotient residues wrap modulo 2^w, the interval contains a
multiple and the minimum is zero. Otherwise the residues are
one ordinary interval. For instance, [7,9] modulo 8 contains
zero; treating endpoints 7 and 1 as one sorted interval is
unsound.

The motif frontend obtains operand bounds on a common scale,
using the four earlier phase predicates, positivity, and at
most one carry into the scanned quotient of a sum. Optional
affine-packet endpoints tighten those ranges. The default scans
columns from -16 upwards only. Ignoring more distant windows
merely weakens the bound and does not limit admissible exponents.

For context, see [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).
No external addition-chain theorem is a premise of this rule,
of the interval test, or of the replay.

## Reproduce the frontier scan

First reproduce the earlier token-window checkpoint and the
86-case independent register as documented in the repository.
The input frozen frontier has 1,057 ancestor cells; some belong
to the one registered case already certified at 512, and those
are reported separately. Smaller unresolved leaves inside the
other ancestor cells are counted independently.

    D=xilon_proof_engine/cumulative
    python3 $D/apply.py --ledger /path/to/registru.csv --isolate --archive $D/certificates.jsonl.gz > /tmp/ks-carries-checked.json
    python3 $D/merge.py --archive $D/certificates.jsonl.gz /tmp/ks-carries-checked.json > /tmp/ks-carries-summary.json
    cmp /tmp/ks-carries-summary.json $D/receipt.json
    (cd $D && python3 -m unittest -v)

The replay may instead be split over disjoint `--offset` and
`--count` ranges and merged. It computes the same weight bound
a second time **without** window bonuses where relevant, to
avoid attributing independent per-vertex improvements to the
new rule. The tests include 174,251 deterministic rising
additions against an outgoing-carry oracle, every unsigned
interval with endpoints below 256 against direct enumeration,
and physical-chain witnesses for all 87 source IDs.

## Strict tightening of the previously closed case

This is a distinct proof from the aggregate cumulative scan. The
first five sorted crossing positions now certify
2^(k-2)-1 instead of 2^(k-2). Scaling through the omitted suffix
keeps those five full-chain weights at most 510.

For the last crossing position, the older proof trees are used
**only as partitions**: previous closure labels are not assumed
to hold at the stricter threshold. All leaves are reconsidered
under the sorted suffix. The verifier derives the ordinary
phase and carry bounds anew and checks the remaining GMP trees
at exactly 511. Three inconsistent residual systems are rejected
by nonnegative integer combinations of geometric rows, not by
a depth budget. Where flagged, a GMP tree can also charge atoms
above the final gap's zero window: if the last gap is at least L,
the end value is below 4+2^(2-L), so any input token already at or
above column 2-L can contribute only to the leading bit at 4.

Reproduce the strict result using the same original registry:

    D=xilon_proof_engine/cumulative
    LEDGER=/path/to/registru.csv
    python3 xilon_sorted_rises/check_head.py --ledger "$LEDGER" --offset 0 --count 1 --strict --archive "$D/strict-early.jsonl.gz" > /tmp/ks-strict-early-check.json
    for s in 0 1 2 3; do
      python3 "$D/strict.py" --ledger "$LEDGER" --shard "$s" --shards 4 --archive "$D/strict-terminal-$s.jsonl.gz" > "/tmp/ks-strict-terminal-$s.json"
    done
    python3 "$D/strict_receipt.py" --early-check /tmp/ks-strict-early-check.json --early-proof "$D/strict-early.jsonl.gz" --terminal /tmp/ks-strict-terminal-{0,1,2,3}.json --archive "$D"/strict-terminal-{0,1,2,3}.jsonl.gz | cmp - "$D/strict-receipt.json"

The stricter upper bound is not a claim that the exact maximum
is attained, and it does not remove a second registered ID.
