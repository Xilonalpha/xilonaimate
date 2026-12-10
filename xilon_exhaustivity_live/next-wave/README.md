# Additional exact second-rise prefix proofs

This continuation uses the same independent recurrence and the same
digest-bound v2 omitted manifest as the first family sweep. It
certifies omissions only, not the historical open register.

The replay checks the strict and weak previous archives and their
union, checks every arithmetic node in this new archive, and removes
overlap by exact (head, first rise) pairs. Each head ends at the
second rise, so its length fixes that rise. Unfinished producer jobs
are excluded from the archive and earn no credit.

Run after reproducing the omitted manifest as described in the
[parent inventory README](../README.md):

    E=xilon_exhaustivity_live
    D=xilon_sorted_rises/mass_data/continued
    cat "$D"/family-heads.xz.part-* > /tmp/ks-family-heads.xz
    cat "$E"/next-wave/heads.xz.part-* > /tmp/ks-new-heads.xz
    cat "$E"/next-wave/len7.xz.part-* > /tmp/ks-len7-heads.xz
    python3 "$E"/next_wave.py /tmp/ks-omitted.jsonl "$E"/receipt-doublings.json \
      "$E"/strict-heads.xz "$E"/strict-heads-receipt.json \
      /tmp/ks-family-heads.xz "$D"/family-heads-check.json \
      "$E"/head-union-receipt.json /tmp/ks-new-heads.xz \
      --extra-archive /tmp/ks-len7-heads.xz |
      cmp - "$E"/next-wave/receipt.json

See [the general second-rise prefix theorem](../../xilon_sorted_rises/FAMILY-HEADS.md)
for why each head proof covers all corresponding continuations.

The producer screened every head of length at most seven in the v2
omitted manifest (1,020 of lengths 3–6 and 2,719 of length 7).
The main archive also contains the certified tail of the earlier
600-job, multiplicity-ordered screen. The exact length-seven
archive omits previously verified heads. Failed searches, and
proved heads from the old sweep, are not treated as new credits.

For optional provenance, compile the producer as in the main
theorem page. Use its Python driver with `--nodes 8500 --limit 4000
--max-length 6` or `--nodes 8500 --limit 4000 --min-length 7
--max-length 7`. The two options `--shards 4 --shard N` may be used
to split either run into four parts.

Combining the per-length counts from the audit, first union and this
receipt gives complete proofs for all 1,020 surviving omitted
families with second rise by operation 6. At length 7 it proves
2,661 of 2,719 such heads, leaving 58. These counts apply to the
eleven-operation omitted scope only, not to the full conjecture.
