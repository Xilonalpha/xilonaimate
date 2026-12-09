# Completion of the larger-range chronological replay

This checkpoint moves from 11,044 to 4,970 open graphs in the same fixed
inventory of 30,639 restricted, reduced configurations. Its 6,074
new exclusions are disjoint from the 5,178 already published in
`xilon_range` (commit `aaa48e7`). Both manifests come from the same
two-pass run; the first checkpoint was taken while the second checker
was still processing the queue. No graph is counted twice.

The first checker looked at all 14,527 latest-operand survivors of
the earlier 16,222-open checkpoint. It proposed 11,300 exclusions.
The second checker confirmed 11,252 across the two published manifests.
The remaining 3,275 latest-operand configurations include 48 candidates
for which the second checker exhausted its budget. The remaining 1,695
graphs are outside the latest-operand family. No unresolved result is
an exclusion, and neither manifest assumes the eight-small-step check
reported by Clift.

Rebuild the `xilon_range` checkpoint via the root guide and keep the C++17
checkers compiled in `xilon_chronological`. Then run from the root:

```sh
python3 xilon_range_completion/ledger.py xilon_range
```

This checks the 512-ones control and independently replays all 6,074 new
graph exclusions. To rerun both complete passes, use
`xilon_range/scan_input.py xilon_chronological/registru.csv` for the
first checker (`recheck 6 62000`). Generate the second checker's input
with the same script and `--passed <first-checker-output>`, using
`verify 6 160000`. The two sorted published manifests together equal
the intersection of certificate successes in these two runs.

This result reduces the restricted inventory; the unrestricted
nine-small-step case remains open.
