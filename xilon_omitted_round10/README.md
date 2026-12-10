# Round ten: replay of first-rise-four and first-rise-five certificates

This continuation begins with the **21,332** open configurations in
[round nine](../xilon_omitted_round9/receipt.json). The closed-proof
archive in this round is scoped to the pinned predecessor complement.
Only fully replayed certificates with original continuation
multiplicities are credited in [the receipt](receipt.json).
No external solution is a premise.

```sh
R=xilon_omitted_round10
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round10-families.xz
python3 "$R"/receipt10.py /tmp/round10-families.xz
python3 "$R"/remaining10.py /tmp/round10-families.xz > /tmp/remaining10.jsonl
```

As in the previous rounds, the omitted register and the independent
proof obligation for 12–28 retained operations are separate.

## Separate retained-run result

Extending the conditional growth/population envelope in
[round nine](../xilon_omitted_round9/README.md#separate-improvement-beyond-eleven-retained-additions)
from local length 16 to 18 proves the weight bound 512 for five
additional profiles. The new cases have 22, 23 or 28 retained
operations. The ordinary register does not count these profiles.

The two exact recurrences agreed byte for byte. Reproduce with:

```sh
python3 xilon_omitted_round9/coupled_bits.py --depth 18 \
  --check xilon_omitted_round10/coupled-bits-receipt.json |
  cmp - xilon_omitted_round10/coupled-bits-receipt.json
```

The optional first-run experiment isolates the initial powers of two.
It combines the two normalized roots only when one is exactly twice
the other and retains separate labelled slots for other injections.
This is experimental and contributes no profile or configuration
count to this receipt. `test_coupled_first.py` checks both affine
maps against explicit computations and exercises 2,000 physical
first runs.
