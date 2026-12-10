# Sorted-tail transfer to three more registered configurations

This checkpoint does not change the original source inventory.
For each newly verified ID, the proof covers all admissible
nonnegative integer gaps in its exact geometry and prescribed
phase, with no numerical cutoff on any exponent. The historic
excluded case with certified bound 511 remains separate.

## The proof mechanism

The last operations after the graph's mixed core are all pure
binomial multiplications, with positive gap variables independent
of the core's copy geometry. Sort those gaps, leaving the core
and its first rise untouched. The normalized terminal value is
identical. The original prescribed second rise forces the core
value below 4, while the terminal product is at least 4. Thus
there is an earliest crossing k in the sorted suffix. Check
the two exact phases of that prefix and show its weight is at
most 2^(k-2). Each remaining factor multiplies this bound by at
most two, so the complete eleven-operation weight is at most 512.

The new producer exploits sorted suffixes during phase tests.
For a tentative lower bound on a tail gap, every later gap shares
that bound, which decreases the favorable upper endpoint of the
normalized product. Conversely, an upper bound on a tail gap
also bounds all earlier tail gaps, which increases the favorable
lower endpoint. The Python verifier checks the necessary sorted
rows themselves and reevaluates the exact dyadic phase on the
first omitted integer. It also checks the fixed-coefficient
packing of every selected core prefix. A computational resource
limit only fails to generate a proof.

The larger prefixes are split on two core gaps into the five
regions 0, 1, 2, 3 and >=4. A difficult region can be refined
on the first two pure gaps into 1, 2, 3 and >=4; the verifier
requires those two pure operations before it admits the refined
partition. It requires the complete Cartesian partition or a
complete exact proof on the unsplit region, not duplicate or
overlapping credit. Open or absent partitions cannot close an ID.

Prior terminal partial trees are not needed in this batch.
All sorted crossing positions are replayed from these archives.
For context on small steps and reduced addition chains, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).
No external Knuth–Stolarsky result is assumed.

## Reproduce

From the repository root, with the original registry CSV at
`$LEDGER`:

    D=xilon_sorted_rises
    cat "$D"/batch-case-2.jsonl.gz.part-* > /tmp/ks-batch-case-2.jsonl.gz
    files=("$D/batch-case-1.jsonl.gz" /tmp/ks-batch-case-2.jsonl.gz "$D/batch-case-3.jsonl.gz")
    for i in 1 2 3; do
      python3 "$D/partition.py" --ledger "$LEDGER" --offset "$i" --count 1 --archive "${files[i-1]}" > "/tmp/ks-batch-$i.json"
    done
    python3 "$D/batch_receipt.py" --ledger "$LEDGER" --proofs "${files[@]}" --checks /tmp/ks-batch-{1,2,3}.json | cmp - "$D/batch-receipt.json"

The optional GMP producer can be rebuilt with the command in
[README.md](README.md). Replay does not need GMP or a numerical
solver. The source ledger, old receipts, and prior certificates
remain unmodified. The theorem is scoped to the listed registered
graphs, not all chains with nine small steps.
