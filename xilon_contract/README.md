# Bidirectional interval contraction

This checkpoint starts from commit `7310b89`, with 2,595 open graph IDs in
the restricted reduced inventory. It verifies 17 further exclusions
(12 with new contraction modes and five from additional adaptive-tail
replays) and leaves 2,578. Results from unexhausted relaxed branches are
not counterexamples; exhausted branches are not exclusions.

For already assigned gap classes, write the normalized step equation as
`2^r X_i = 2^(-h) X_b + 2^(-g) X_a`. The modern modes bound the left
side from the summands, then propagate in reverse by subtracting an
outward enclosure for one summand and rescaling the other. When the old
gap is a tail, its factor is enclosed using the current minimum and
maximum gap implied by the geometric constraints; the upper gap may be
unbounded. A lower endpoint is rounded down and an upper endpoint rounded
up. Finite rescaling can be clipped above the normalization interval
without excluding a possible normalized value. A no-rise step still
requires strict increase. Interval sweeps may stop before convergence:
this retains a relaxation, rather than excluding additional branches.

When a positive difference forces the old term above a threshold, its
gap has a finite upper bound; conversely a small permissible difference
gives a lower bound. The implementation uses conservative integer binary
log bounds to add these necessary inequalities to the geometric system.
The gap-contraction modes may then fold factors proved fixed. A fold
that would discard a coefficient bit is skipped. Finally, the
leading-prefix carry bound from `xilon_range_refined` is applied to the
contracted intervals. None of these checks places an arbitrary upper
bound on a long gap.

## Reproduce

Rebuild the `xilon_endgame` base ledger, retaining its compiled adaptive
checkers. From the repository root:

```sh
for b in contract gap_contract recontract; do
  c++ -O3 -std=c++17 "xilon_contract/$b.cpp" -o "xilon_contract/$b"
done
python3 xilon_contract/replay_ledger.py xilon_endgame
```

The runner validates the 512-ones control and requires both
implementations for every manifest entry.
