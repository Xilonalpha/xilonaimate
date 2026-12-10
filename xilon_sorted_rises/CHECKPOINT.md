# Exact resumable transport certificates

The extractor is not a second closure policy. A pending leaf supplies no
proof, even when its ancestors did. The strict archive command rejects
pending leaves.

For a fixed topology, first rise, crossing prefix and slice, use the same
linear rows and normalized polynomial throughout. The checker replays every
parent cut by exact integer/dyadic arithmetic and both children of each
split. It may return the resulting box at a pending leaf; this box
contains every input still capable of exceeding the threshold along that
path. It need not contain inputs already proved safe by an ancestor.
A continuation keeps all prior cuts, then appends the new trace at that
leaf. No constraint introduced by the producer is accepted on trust.
The final strict checker replays the complete grafted tree from the
original raw domain, rejects any pending node and independently checks
whole-slice coverage.

    D=xilon_sorted_rises
    g++ -O3 -std=c++17 "$D/head.cpp" -lgmpxx -lgmp -o /tmp/xilon-checkpoint
    python3 "$D/checkpoint.py" --ledger "$LEDGER" --binary /tmp/xilon-checkpoint \
        --skip previously-generated.jsonl --nodes 1800 --rounds 1 > continued.jsonl
    (cd "$D" && python3 -m unittest -q test_mass)

The producer takes additional integer lower/upper endpoints only when
invoked in checkpoint mode; legacy candidate production is unchanged.
The continuation files are inputs to the existing mass freezer and exact
archive verifier, not themselves coverage receipts.

Literature comparison: [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
uses the binary carry count to study addition chains.
[Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200)
give graph- and vector-chain pruning bounds. Neither is used as a proof
premise in the checkpoint or closure implementation.

## Reproduce the two additional whole-case closures

These archives were obtained from the mass search before the checkpoint
refactor, and are kept independently of the checkpoint experiment.

    D=xilon_sorted_rises
    C="$D/mass_data/continued"
    for w in 3 4; do
      python3 "$D/mass.py" --ledger "$LEDGER" --archive "$C/wave$w.xz" > "/tmp/ks-wave$w.json"
      cmp "/tmp/ks-wave$w.json" "$C/wave$w-check.json"
    done
    cat "$D"/mass_data/wave2.xz.part-* > /tmp/ks-mass-wave2.xz
    python3 "$D/mass_receipt.py" --ledger "$LEDGER" \
      --proofs /tmp/ks-mass-wave2.xz "$C/wave3.xz" "$C/wave4.xz" \
      --checks "$D"/mass_data/check-?.json /tmp/ks-wave3.json /tmp/ks-wave4.json \
      | cmp - "$D/mass-receipt-2.json"

The two new proofs have 115 exact slices each and 218,000 checked nodes
together. The original source-83 scope now has 9 whole cases closed at
512 and 74 open. Original archives and receipts are unchanged.

Integration from a deliberately exhausted 100-node run:

    python3 "$D/checkpoint_demo.py" --ledger "$LEDGER" --binary /tmp/xilon-checkpoint

Expected: three checked pending regions on the initial run, then a strict
287-node closed proof with zero pending nodes. This is a regression
fixture inside wave 3, not an extra closure.

The separate screening-complete.json is a producer-status snapshot, not
a proof receipt. It attempted all 15,259 current plan slices from the
original 83-case mass basis (including all of the 76 cases open at the
start of this continuation). Only the independently replayed complete
case proofs are credited.
