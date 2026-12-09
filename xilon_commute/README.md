# Commuting pure steps and affine-cell pilot

The verified checkpoint advances from 2,450 to **2,448** open reduced
graphs. Two graph exclusions were independently replayed. A separate
affine-cell pilot is also included; no graph was counted from that pilot.

## Commuting consecutive pure small steps

A pure operation on the current source multiplies it by
(2^D(1+2^{-g})), where (D) is the run of consecutive doublings and
(1\le g\le D). For two consecutive pure small steps, swap the
two pairs ((D,g)). The product, total number of doublings, and value
after the pair are unchanged. Both steps remain small: the normalized
value increases within the pair and its unchanged endpoint is below
the next power of two. This swap is allowed only if neither source
is used again after its respective immediate operation. Other graph
dependencies are therefore unchanged.

Adjacent swaps permit a representative with nondecreasing gaps in any
eligible run. The two checkers impose that order (a lower bound on
the following gap, also on the unbounded tail). For a previous tail,
only its known lower endpoint is imposed, so no ordered assignment
can be omitted. Of the 2,450 open graphs at the start, 2,429 have at
least one eligible pair; this condition is not on its own an
exclusion. The combined scan confirms the two listed IDs only.

Rebuild the preceding `xilon_fraction_state` registry per the root
guide. From the repository root:

```sh
for b in commute recommute; do
  c++ -O3 -std=c++17 "xilon_commute/$b.cpp" -o "xilon_commute/$b"
done
python3 xilon_commute/replay_ledger.py xilon_fraction_state
```

The runner validates the known 512-ones chain with nine small steps
and replays both implementations at target 513.

## Exact affine-cell pilot (not counted)

A reduced value is expanded as powers of two at affine integer
exponents in the lengths of doubling runs and the selected copy
shifts. Each linear case fixes an exponent ordering and explicit
relative differences within the relevant blocks. The exact scorer
from `xilon_fraction_state/separation.py` checks the sign of each
necessary order/normalization comparison and computes the final
weight. Variant `normalized_arrangement.py` implements this in
coordinates relative to each node's prescribed leading level and
substitutes identities forced by the latest-operand geometry.
On the 512-ones control this represents the selected cell by 39
distinct linear conditions rather than 138. Both describe the
same control value and validate the cell even after a billion
additional initial doubling steps and a corresponding shift of
the root copies. They are not exhaustive searches over that graph.

`cell_pilot.py` (optional system `libz3`) picks an integer model
of the copy constraints, then blocks a region with an exact invalid
sign or insufficient weight. A sign certificate preserves internal
spacings of the leading nonzero block and any higher zero blocks;
lower terms need only be far enough below to be dominated. A
weight rejection needs only internal block spacings: arbitrary
mutual shifts cannot increase weight beyond the sum of individual
block weights. Thus blockers can cover more than one complete cell.
The small two-pure-step control, with rise bits 0 and 1 and target
weight 3, terminates after 28 blockers on the test setup. It also has an
independent elementary bound: the rise requires both pure gaps to
equal one, since otherwise the normalized product is at most
(3/2\cdot5/4<2). The odd product in the remaining case is 9,
of weight 2. Four open inventory graphs each hit the 24-case pilot
budget. Neither incomplete nor solver-only results enter the ledger.

```sh
(cd xilon_commute && python3 -m unittest -v test_arrangement)
python3 xilon_commute/cell_pilot.py --normalized --limit 500
python3 xilon_commute/cell_pilot.py --normalized --ledger xilon_fraction_state/registru.csv --limit 24 --count 4
```

Solver model order can vary with its version. The unit tests compare
against direct arithmetic for small concrete profiles, check
generalized obstructions on samples, and validate the exact
512-ones control.
