# Omitted families: the ninth and tenth retained operations

This round uses the digest-bound omitted inventory and the existing
ordered-gap profile. It resumes all 9,448 open families at the ninth
retained operation and screens all 32,905 families at the tenth. The
producer work budgets are 2,100 and 190 nodes respectively. A
work budget affects which proofs are discovered, not the exponent
range covered by a proof.

## Replay

Regenerate the v2 omitted manifest and the prior archives as in the
[fifth wave](../fifth-wave/README.md); the following commands continue
in that same temporary directory T. The earlier receipt hashes bind
the whole union used for deduplication.

    E=xilon_exhaustivity_live
    for A in "$E"/sixth-wave/{r,c}[0-9]*-pack-*.xz.part-00; do
      B=${A%.part-00}
      cat "$B".part-* >"$T/${B##*/}"
    done
    OLD="$E/strict-heads.xz $T/old.xz $T/next.xz $T/seven.xz $T/len7_retries.xz $T/len8.xz $T/ordered.xz"
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/fifth-wave/receipt.json \
      --old $OLD "$T"/pack-*.xz "$T"/retry-pack-*.xz "$T"/r8-pack-*.xz "$T"/r9-pack-*.xz \
      --new "$T"/r10-pack-*.xz --jobs 8 --length 10 |
      cmp - "$E"/sixth-wave/receipt10.json
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/sixth-wave/receipt10.json \
      --old $OLD "$T"/pack-*.xz "$T"/retry-pack-*.xz "$T"/r8-pack-*.xz "$T"/r9-pack-*.xz "$T"/r10-pack-*.xz \
      --new "$T"/r9b-pack-*.xz --jobs 8 --length 9 |
      cmp - "$E"/sixth-wave/receipt9.json
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/sixth-wave/receipt9.json \
      --old $OLD "$T"/pack-*.xz "$T"/retry-pack-*.xz "$T"/r8-pack-*.xz "$T"/r9-pack-*.xz "$T"/r10-pack-*.xz "$T"/r9b-pack-*.xz \
      --new "$T"/c9-pack-*.xz "$T"/c10-pack-*.xz --jobs 3 |
      cmp - "$E"/sixth-wave/receipt.json

Every new archive is replayed by the exact independent checker.
The census avoids duplicate head keys and counts exact continuation
multiplicities rather than extrapolating from a sample. The separately
tracked historical open register is unchanged. For background on
reduced chains see [Thurber and Clift (2021)](https://www.sciencedirect.com/science/article/pii/S0012365X20303861),
not used as a proof premise.

## Optional phase-aware geometry

The colored profile adds one necessary inequality before the search.
At a prescribed non-rising step the minor's source may already be at
the current binary level. In that case the major's source is at that
level too (its index is no smaller). With zero relative gap both
operands would be at least the current power of two, forcing a rise.
Therefore the minor's relative gap is at least one. The verifier
regenerates this exact row from the first and second rise positions;
the producer cannot supply extra assumptions. The ordered profile
remains unchanged and is the default.

The last archive increment tests the colored profile on 1,200 ninth-
operation and 2,400 tenth-operation heads unresolved by the ordered
screen. Its budget also differs (4,500 and 600, respectively), so its
closure count does not measure the isolated effect of the new rule.
