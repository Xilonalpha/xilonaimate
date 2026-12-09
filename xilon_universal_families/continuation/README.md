# The latest-parent subregister is closed

At the previous checkpoint, 1,358 cases were still open in the
filtered eleven-operation register. This continuation gives complete
independent certificates for another **1,200 IDs across 100 terminal
families**. **158 IDs remain.** Every remaining ID has exactly one
retained addition that does not read the latest reduced value;
that addition is never the terminal operation.

This is completion of the latest-parent part of the **registered
inventory**, not a theorem for every eleven-operation chain.
The proofs use the [pure-tail induction](../README.md) with the
project's own checked binary-product certificates, not an external
Knuth–Stolarsky theorem.

## Inventory audit beyond the register

The independent catalogue counts 16,055 live topologies above the
formal capacity threshold at eleven operations. Of those, 11,935
are latest-parent topologies, and 2,562 of these do not occur in the
historical raw SQLite seed. Terminal-polynomial transfer from the
108 universal families proved over these two checkpoints verifies
1,363 of the 11,935 latest-parent topologies, including **15 outside
the raw SQLite seed**. Those fifteen are not among the 1,200 register
exclusions. The shapes counted here are an abstract necessary-condition
superset, not a census of physical chains or claims of realizability.
The scope script matches every credited source by exact terminal
polynomial and gap-constraint equality.

## Reproduce

Use the original 2,448-open CSV described in the
[reproduction guide](../../REPRODUCE.md). First checkpoint:
[1,358 open](../tail-receipt.json). The new archive is one compressed
stream split into numbered parts.

    (cd xilon_universal_families/continuation && sha256sum -c SHA256SUMS)
    cat xilon_universal_families/continuation/certificates-*.xz.part | xz -dc > /tmp/ks-tail-next.jsonl
    python3 xilon_universal_families/replay_tail.py --ledger /path/to/registru.csv --prior xilon_universal_families/tail-receipt.json --out-ledger /tmp/ks-tail-next.csv /tmp/ks-tail-next.jsonl
    python3 xilon_universal_families/scope_lift.py --database /path/to/checkpoint410.sqlite xilon_universal_families/tail-receipt.json xilon_universal_families/continuation/receipt.json

The independent replay may also use --fraction-endpoints instead of the
exact integer endpoint evaluator. The expected new ledger and scope
counts are in receipt.json, residual-audit.json and scope.json.
The [merge script](../merge_receipts.py) reconciles disjoint verification
runs against a frozen source, checking the same IDs and source proof
nodes that appear in the aggregate archive. Earlier proof archives
and the historical CSV remain intact.
