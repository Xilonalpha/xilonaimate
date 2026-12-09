# Continued window and adaptive-tail replay

Start with the 2,927 open graphs in `1739ddd`. This checkpoint independently
verifies **332** further exclusions, leaving **2,595** in the restricted
inventory. It does not settle the unrestricted nine-small-step problem.

- **225**: completion of both cutoff-8 window passes from
  `xilon_range_refined`, with all previously published IDs removed.
- **93**: both implementations of the refined window bounds. Recompute
  each operand's normalized interval using the current joint geometric
  constraints, then apply the leading-prefix carry bound described in
  `xilon_range_refined/README.md`. The available window widths are 4, 6,
  9, 12, 15, and 18; skip windows that would need too many prefix pairs.
- **14**: both implementations of adaptive tail splitting. If a
  geometrically valid branch reaches its last node without an exclusion,
  split its still-symbolic gaps below 18 into singletons and keep a
  residual class containing all applicable gaps at least 18. Assigning
  a gap exactly strengthens the geometry and makes its shift an exact
  common-denominator dyadic operation. Coefficients with the same
  remaining symbols are then added before their binary weights are
  counted. Integer range bounds for the normalized values use outward
  rounding. The residual class is not assumed empty; an unresolved
  branch or an exhausted work budget is never an exclusion.

The proof is with respect to the same fixed reduced graph inventory.
All IDs here are disjoint from the preceding unconditional ledger.

## Reproduce

First reproduce the `xilon_range_refined` registry per the root guide
and leave its window checkers compiled. From the repository root:

```sh
for b in deep_window_geometry deep_window_regeometry; do
  c++ -O3 -std=c++17 "xilon_endgame/$b.cpp" -o "xilon_endgame/$b"
done
for b in adaptive adaptive_regeometry; do
  c++ -O3 -std=c++17 "xilon_endgame/$b.cpp" -lgmpxx -lgmp -o "xilon_endgame/$b"
done
python3 xilon_endgame/replay_ledger.py xilon_range_refined
```

The runner validates the 512-ones control and checks every listed ID
with both implementations for its mode at threshold 513, then rebuilds
the registry and summary.
