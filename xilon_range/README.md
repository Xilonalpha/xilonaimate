# Larger-range chronological replay

This checkpoint starts from the published ledger with 16,222 reduced
configurations remaining (commit `6187c62`). It considers only graphs in
which every reduced addition uses the latest reduced source. The complete
remaining latest-operand family was given to a first checker; its
exclusions were queued for a second checker. The manifest contains only
the intersection of completed exclusions from both implementations,
matched by canonical graph ID. This is not a classification of all
nine-small-step addition chains.

Both checkers use the proof described in
[`xilon_chronological/README.md`](../xilon_chronological/README.md).
They use cutoff 6 in this batch: each smaller admissible gap is tested
exactly, and all larger admissible gaps remain in an unbounded symbolic
branch. The vector implementation uses a 62,000-node budget and the map
implementation a 160,000-node budget. Hitting a budget is not an
exclusion. Neither replay uses earlier prefix weight caps.

## Reproduce

Rebuild the base `xilon_chronological` ledger following the root guide
and leave the two compiled checkers in that directory. Then run:

```sh
python3 xilon_range/ledger.py xilon_chronological
```

This checks the 512-ones control at cutoff 6, independently replays all
new graph IDs with both checkers, and writes the new registry and ledger.
`summary.json` reports the number of exclusions by mixed-addition count
and the minimum and maximum formal weights in this particular batch.
