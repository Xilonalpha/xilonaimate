# Two-rise boxes in the eleven-operation register

This is a new independent XILONAI replay for registered latest-parent
graphs. It uses no external result on Knuth–Stolarsky. Compare for
background [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage's 1975 note](https://doi.org/10.1016/0304-3975(75)90008-0)
on binary-weight lower bounds. Neither is a premise of this replay.

## Conditional arithmetic and the transfer that is now proved

For an eleven-operation graph with the latest reduced vertex read
at each step, use the same normalized recurrence as the
[ten-operation proof](../xilon_family_transfer/README.md).
For first rise j and second rise at eleven, positivity makes the
four phase boundaries exact:

    U_(j-1) < 2 <= U_j,       U_10 < 4 <= U_11.

The first-rise prefix of length j has weight at most 2^(j-1).
If its formal weight is below that cap, no nontrivial fact is needed.
Otherwise the live latest-parent prefix extends with pure
latest-parent operations to length ten, retaining formal weight
above the threshold when multiplied by the number of copies.
Thus its first-rise prefix belongs to the certified catalogue.
The verifier independently replays all 378 prefix certificates
from the ten-operation theorem; it does not trust a count or a log.

A binary addition that raises the leading level forces transports.
If the operands' leading levels differ by d, the carry must start
at the minor operand's leading position or lower, and must pass
through each position to the new leading bit. At least d+1 carries
occur. If a non-rising step has equal operand leading levels, at
least one carry occurs. Each carry reduces the formal digit count
by one. In the normalized recurrence, the physical level gap of
the minor operand at operation i+1, in zero-based coordinates, is
g_i + [i>=j] - [p_i>=j]. These facts let the checker bound all
prefix weights and remove a *full unbounded* final-gap tail when
it would force too many carries to allow weight 513.

Each complete box tree also checks the four exact phase signs,
mixed gap constraints, and only the symmetries preserving those
phase polynomials. The terminal leading-bit transport uses
threshold 4 (not 2). Exact independent product certificates and
factor guards provide additional leaves. Integer-complement
splits cover the remaining domain without an exponent cutoff.

## Reproduce

First reproduce the source 2,448-open ledger as described in
[REPRODUCE.md](../REPRODUCE.md) at the preceding checkpoint. Its
reproducible CSV is an input, not a file overwritten by this replay.

    xz -dc xilon_gap_domains/base.jsonl.xz > /tmp/ks-base.jsonl
    xz -dc xilon_gap_domains/boxed.jsonl.xz > /tmp/ks-boxes.jsonl
    xz -dc xilon_factor_packets/delta.jsonl.xz > /tmp/ks-packets.jsonl
    xz -dc xilon_family_transfer/stages.jsonl.xz > /tmp/ks-stages.jsonl
    xz -dc xilon_two_rise/certificates.jsonl.xz > /tmp/ks-two.jsonl
    python3 xilon_two_rise/check.py --base /tmp/ks-base.jsonl --boxed /tmp/ks-boxes.jsonl --boxed /tmp/ks-packets.jsonl --ten /tmp/ks-stages.jsonl --ledger /path/to/registru.csv --out-ledger /tmp/ks-updated.csv /tmp/ks-two.jsonl
    (cd xilon_two_rise && python3 -m unittest -v test_two)

The receipt lists exact verified IDs and the source ledger digest.
This closes only those IDs. It neither certifies the original
inventory exhaustivity nor closes the eleven-operation class.

## Verified register update

This frozen batch independently excludes **18** previously open IDs.
The independent ledger moves from **2,448 to 2,430**, or 28,209
unconditional exclusions within the filtered 30,639-ID denominator.
None of the eight formerly conditional IDs was recertified by this batch.
Historical archives, including the source CSV and past proof artifacts,
are unchanged. Other tested branches without completed certificates
are not counted.
