# Historical inventory reconciliation

The exact historical-upload revision is
[`0680621618`](https://github.com/Xilonalpha/xilonaimate/tree/06806216187688fe259ccb5cb3109a50bddd9d1c),
root Git tree `36fd7d9c4e3c8cec0a3ea3afebdfb598920e38d9`.
The physical inventory is 31 ZIP paths, 24 distinct Git blobs, and
4,362 non-directory ZIP member occurrences after deduplicating archive
paths. All 17 ledger files and all 15 CSV registries were reconciled.
The three SQLite copies are bitwise identical. The canonical database
passed SQLite's integrity check and has 12,194 graph rows and 39,198
phase-labelled IDs. Its 8,559 IDs absent from the refined inventory
are exactly the IDs in the separate historical-removal audit.
All 30,639 refined IDs and their formal weights agree with SQLite.
The SHA-bound omitted-candidate manifest contains 135,359 original
phase-labelled IDs; all 25,797 with the second rise at operation 11
are outside SQLite. Early-second-rise phases were not in that SQLite
scope and are not compared as if phase-free.

The union of **historically asserted** independent exclusions in the
uploaded ledgers/CSVs is 10,354; every one already appears in the later
28,191-exclusion registry snapshot. These are status claims, not
mathematical proof evidence added here. None intersects the current
73 active IDs or 8,559 historical-removal IDs. The historical union of
conditional labels has 799 IDs; only two intersect the current active
73. The third former overlap has the separate priority replay and
was not added from the old conditional label. Three uploaded ledger
snapshots declare 134, 153, and 37 changes but share a stale 328-ID
delta list; recompute set differences and never sum those fields.

## New independent check on the historical removals

Using the previously checked binomial-quotient rule, dual forward
and backward implementations agree on all 2,742 formerly pending
historical IDs. They give 372 fresh certified upper bounds at or below
511. This leaves 2,370 historical removals to recertify. This pass
reconstructs the older historical status partitions and matches
their prior checked counts and ID digest. It does not import historical
status claims as proof premises. Those 372 IDs are from the
disjoint database-minus-refined set: they cannot be credited against
the active 73 or the remaining 63,188 omitted cases. No outside
eight-step theorem is used.

## Reproduce

Collect ZIPs from the pinned tree as `<git-blob-SHA1>.zip`; the
check authenticates each byte sequence by the Git blob hash and size.
Regenerate the v2 omitted manifest using the
[exhaustivity audit](../xilon_exhaustivity_live/README.md).
The underlying SQLite can be extracted from any of the three exact
copies listed in the reconciliation receipt.

```bash
python3 xilon_archive_reaudit_db/reconcile.py \
  --tree /tmp/pinned-tree.json --zips /tmp/pinned-zips \
  --manifest /tmp/ks-omitted.jsonl |
  cmp - xilon_archive_reaudit_db/reconciliation-receipt.json
python3 xilon_archive_reaudit_db/history_quotient.py \
  --db /tmp/checkpoint410.sqlite |
  cmp - xilon_archive_reaudit_db/history-quotient-receipt.json
```

## Mixed-quotient follow-up

Recompute the preceding pure certificate first. On its 2,370 still
pending historical IDs, both formulations of the mixed quotient give
the same bounds. Exactly 63 further previously pending IDs have bounds
at most 512, leaving 2,307. Total historical recertification in this
audit is 435; these IDs are still disjoint from the independently
tracked omitted and active scopes.

    python3 xilon_archive_reaudit_db/history_mixed.py \
      --db /tmp/checkpoint410.sqlite |
      cmp - xilon_archive_reaudit_db/history-mixed-receipt.json

## Whole terminal-head replay

A final pass applied the exact colored-domain head checker to the
2,307 still-pending historical IDs. It verified 1,724 entire terminal
heads at limit 512 (35,334 exact proof nodes), leaving 583. Total
historical recertification over the three passes is 2,159. The terminal
checker regenerates the incoming scope and verifies its digest;
the pure and mixed quotient IDs are excluded before replay.

    python3 xilon_archive_reaudit_db/history_heads.py \
      --db /tmp/checkpoint410.sqlite |
      cmp - xilon_archive_reaudit_db/history-heads-receipt.json
