# Read-only audit of the historical upload

Pinned source: [0680621](https://github.com/Xilonalpha/xilonaimate/commit/06806216187688fe259ccb5cb3109a50bddd9d1c).
The full tree is not truncated. The upload is retained unchanged.
Archive path aliases are deduplicated by Git blob and all regular ZIP
members are read, CRC-checked and SHA-256 hashed. The members manifest
also records which structured data parsed. The seven standalone files
added in that commit are separately bound by their exact Git blob and
SHA-256 hashes. Syntax validation and mathematical verification are
different: in particular, parsing an SMT input or an older ledger is
not proof of the associated claim.

## Scope and results

- [Physical receipt](physical-receipt.json): 31 archive paths, 24 unique
  archives, 4,362 file occurrences, 2,722 unique member contents. The
  compressed JSONL manifest records the file-level coverage.
- [Database and ledger reconciliation](../xilon_archive_reaudit_db/README.md):
  original archive SQLite integrity, CSV equivalence and exact ID
  deduplication. Reused legacy delta lists are not trusted. Conditional
  exclusions are not counted.
- [Binomial quotient](../xilon_exhaustivity_live/recovered-files-wave/README.md)
  and [mixed common-ancestor quotient](../xilon_archive_reaudit_methods/README.md):
  standalone mathematics and strict arithmetic replay, not execution of
  old scripts or use of Clift.
- For xilon646/649, the separate program rebuilds terminal polynomial
  factors, validates the necessary collision criterion and reproduces
  84,006 finite controls. For xilon653 the separate C++ program
  recomputes 196 relations, 13,020 feasible pairs above the cap
  and 2,525,880 tested third-relation extensions with an identical
  histogram. These are **conditional structural statements**:
  they do not prove that a particular open graph realizes those
  relations, and they credit zero graph exclusions.

## Reproduce the physical and standalone checks

Pick a fresh directory, save the recursive tree at the pinned revision
as `tree.json`, and place each unique ZIP under
`zips/<git_blob>.zip`; [physical-receipt.json](physical-receipt.json)
lists exact public paths and object IDs. Save the seven standalone
inputs at their pinned names in `standalone/`.
From the repository root, with that directory at `$T`:

    R=xilon_archive_reaudit
    python3 "$R"/physical.py "$T"/tree.json "$T"/zips --members "$T"/members.jsonl |
      cmp - "$R"/physical-receipt.json
    cat "$R"/member-manifest.xz.part-* | xz -dc | cmp - "$T"/members.jsonl
    python3 "$R"/standalone.py "$T"/standalone | cmp - "$R"/standalone-receipt.json
    g++ -O3 -std=c++17 "$R"/relations653.cpp -o "$T"/relations653
    "$T"/relations653 | cmp - "$R"/relations653-receipt.json

This audit does not replace rechecking every legacy SMT obligation in
an independent proof checker. The separate closure receipts enumerate
the exact scopes for which new proof credit has actually been earned.

At this checkpoint the three reconciled historical recertification
passes reduce the separate pending cohort from 2,742 to 583. The
mixed proof improves the omitted-configurations ledger from 63,188
to 51,754. The separate active register is 73 after the independent
[priority replay](../xilon_exhaustivity_live/recovered-files-wave/priority.md).
These are distinct scopes, not three estimates of the same count.
