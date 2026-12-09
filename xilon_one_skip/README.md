# The first one-omission certificate batch

The 158 residual registered eleven-operation graphs each have
one retained addition that does not read the preceding reduced
vertex. This independent batch eliminates 71 of them by an
order contradiction, leaving 87. Four of the eight formerly
external-conditional IDs are now independently covered.
No external Knuth–Stolarsky result or smaller-case weight theorem
is used for these 71 exclusions.

## Short structural proof

Take a retained addition that reads two copies from the immediately
preceding reduced block. Write A for the base of that block and P
for its last (largest) copy. Since every copy except P is at most
P/2, a strictly increasing addition must use P. Its other copy is
at least A. Thus the new value is at least P+A.

Suppose the next retained addition bypasses that new value, reads
one value from the block of A, and the other from a strictly older
block. The first is at most P. The older one is strictly below A.
Their sum is strictly below P+A, so it cannot make a strictly
increasing chain. Intervening doublings cannot help. This rejects
every topology of the stated form, at any exponent sizes or rise
positions.

The full verifier also replays the same contradiction as a pair
of opposite integer gap inequalities for each of the 71 IDs.
Both independent checks produce the identical ID set. For context on
star/nonstar terminology, see [Clift (2011)](https://doi.org/10.1007/s00607-010-0118-8).
That work is not used as a premise.

## Reproduce the frozen release

    python3 xilon_one_skip/short_replay.py --ledger /path/to/registru.csv --prior xilon_universal_families/continuation/receipt.json --receipt xilon_one_skip/root-receipt.json
    python3 xilon_one_skip/check.py --ledger /path/to/registru.csv --prior xilon_universal_families/continuation/receipt.json --out-ledger /tmp/ks-one-skip.csv xilon_one_skip/root.jsonl

The source CSV is the original 2,448-open reconstruction and is
never overwritten. The prior continuation receipt accounts for the
already published 2,290 independent exclusions. The optional export
applies both sets to a separate file.

The broader prototype additionally supports exact order, geometric
copy-cycle, and phase predicates. Its search limits and unfinished
branches are not counted in this release. The filtered registry is
not an exhaustive census of all eleven-operation chains.
