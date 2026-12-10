# Whole-layer screen at the eighth retained operation

The prior exact ledger left 6,964 omitted head families whose second
rise is at operation 8. This sweep schedules every such head, beginning
with those with the most continuations. It does not update the separate
historical active register. Only exact, independently replayed C++
certificates receive credit. Two proofs for the same head are never
added together.

The main sweep uses the existing ordered profile, with the strict
chronological bounds and compulsory-doubling inequalities proved in
the [third wave](../third-wave/README.md). It screens ranks 0–2599
with a budget of 1800 nodes and the remaining ranks with 800. The
budget affects which trees the producer can find, not the range of
the integer gaps a checked proof covers.
The retry uses the same ranked plan but only the 1,297 remaining
heads, with an independent budget of 9000 producer nodes. Its proofs
are archived separately, so only the new certificates are replayed
in the second command.

## Replay the archive

Regenerate the v2 omitted manifest by the inventory audit. Commands
below assume it is /tmp/ks-omitted.jsonl and the current directory is
the repository root.

    E=xilon_exhaustivity_live
    D=xilon_sorted_rises/mass_data/continued
    T=/tmp/xilon-fourth
    mkdir -p "$T"
    cat "$D"/family-heads.xz.part-* >"$T/old.xz"
    cat "$E"/next-wave/heads.xz.part-* >"$T/next.xz"
    cat "$E"/next-wave/len7.xz.part-* >"$T/seven.xz"
    for A in len7_retries len8 ordered; do
      cat "$E"/third-wave/"$A".xz.part-* >"$T/$A.xz"
    done
    for A in "$E"/fourth-wave/pack-*.xz.part-00 "$E"/fourth-wave/retry-pack-*.xz.part-00; do
      B=${A%.part-00}
      cat "$B".part-* >"$T/${B##*/}"
    done
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/third-wave/receipt.json \
      --foundation "$E"/next-wave/receipt.json \
      --old "$E"/strict-heads.xz "$T"/old.xz "$T"/next.xz "$T"/seven.xz "$T"/len7_retries.xz "$T"/len8.xz "$T"/ordered.xz \
      --new "$T"/pack-*.xz --jobs 6 --length 8 |
      cmp - "$E"/fourth-wave/receipt-screen.json
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/fourth-wave/receipt-screen.json \
      --old "$E"/strict-heads.xz "$T"/old.xz "$T"/next.xz "$T"/seven.xz "$T"/len7_retries.xz "$T"/len8.xz "$T"/ordered.xz "$T"/pack-*.xz \
      --new "$T"/retry-pack-*.xz --jobs 7 --length 8 |
      cmp - "$E"/fourth-wave/receipt.json

The replay regenerates the universe from its digest-bound manifest,
checks older archive hashes and their exact union, verifies every newly
archived tree and recomputes transfer multiplicities. Replaying the
previous receipts separately also rechecks earlier proof arithmetic.
The same ledger driver can generate the deterministic plan using
`--plan 8` in place of its `--new` option. The screen and freezer
utilities are optional: resource-exhausted records carry no evidence of
closure. Background comparison only: [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).
No external Knuth–Stolarsky result is a proof premise.
