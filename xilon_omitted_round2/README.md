# Exact continuation of the omitted-configuration audit

This wave starts from the immutable **41,029** remaining records, with
canonical manifest and previous archive hashes checked before every
replay. It leaves the zero active registry and the original source
archives untouched. No result by Clift is used as a proof premise.

The search reuses the normalized mixed-DAG quotient and crossed-order
rules. A second-rise prefix of length (h) is certified at
(2^{h-2}), which implies the bound 512 after any admissible
continuation to eleven retained operations. Its exact continuation
count is determined from the immutable manifest. Graph keys present in
any earlier certified archive are rejected before this wave counts
anything. The pure search budget affects which proofs are found, not
which exponents a complete proof covers.

One experimental canonical domain further permutes isolated
two-step trinomial modules within a binade. The first step builds
(U(1+x)), and the second (U(1+x+y)). If the intermediate node is
not read outside the module, exchanging (x,y) retains the boundary
and stays in the same binade. Identical adjacent modules may commute
if their intermediate boundary is also not read elsewhere.
Constraints touching moved gaps are dropped before reimposing the
new order; constant-factor positivity keeps the other phase levels
unchanged. The small pilot on 1,800 eligible heads found no complete
certificate at a 260-node limit and contributed no exclusions.

The [separate joint run-profile proof](RETAINED-RUNS.md) refines
height and coefficient-weight estimates while retaining the same open
general bound. Profile counts do **not** enter this inventory.

**Verified now:** 2,462 newly certified configurations across 1,248 heads. **Remaining:** 38,567.

## Replay the omitted-family certificates

Use the canonical omitted manifest and predecessor archives described
[in the preceding wave](../xilon_omitted_reconcile/README.md). Their
archive hashes are pinned. From the repository root:

```sh
R=xilon_omitted_round2
mkdir -p "$R/work" xilon_omitted_reconcile/work
cat xilon_omitted_reconcile/certificates/canonical-manifest.xz.part-* |
  xz -dc > xilon_omitted_reconcile/work/omitted.jsonl
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round2-families.xz
python3 "$R"/screen2.py verify /tmp/round2-family-replay.xz /tmp/round2-families.xz
```

Compare the exact counts against [the cumulative receipt](receipt.json).
Producers and checkers use integer and dyadic arithmetic. The archived
proofs, not the numerical search budgets, determine coverage.
