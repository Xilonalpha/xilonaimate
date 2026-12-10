# A formerly conditional case, replayed without the condition

The old archive classified this graph only in the separate list
that relied on the external eight-small-step result. That list was
used only to prioritize the graph; none of its conclusions is a
proof premise.

The new proof is a complete sorted-suffix certificate at threshold
512. The verifier regenerates the exact coloured graph and every
crossing and slice from the original registry CSV, then checks the
whole archive. It does not import the archived list. Reproduce:

    R=xilon_exhaustivity_live/recovered-files-wave
    cat "$R"/priority.xz.part-* >/tmp/ks-recovered-priority.xz
    python3 xilon_sorted_rises/mass.py --ledger "$LEDGER" \
      --archive /tmp/ks-recovered-priority.xz |
      cmp - "$R"/priority-receipt.json

Here LEDGER is the unchanged registry CSV identified by the original
[XILONAI mass reproduction instructions](../../xilon_sorted_rises/MASS.md).
The one verified ID is an additional active-register closure, not an
extra omission from the binomial-quotient archive.
