# Exact geometric replay of the reduced graphs

This checkpoint starts from commit `d49f3f1`, with 4,970 open graphs in
the restricted 11-addition inventory. It records **2,043** further
verified exclusions, leaving **2,927**. The unrestricted nine-small-step
case is not settled by this computation. All exclusions in this manifest
were replayed by two implementations; 424 of the newly verified graphs
had earlier been on the separate list that used Clift's reported check
through eight small steps. This round verifies them without that premise.

## Doubled copies and levels

Let (A_j) be the leading bit level of reduced node (j), (E_j) the
level at the end of the run of consecutive doublings attached to that
node, and (r_j) the prescribed reduced rise bit. Then
(E_j\ge A_j=E_{j-1}+r_j) for (j>0). An available copy of node (a)
is at a level between (A_a) and (E_a). Its gap (g) below the full
peak before step (i) satisfies
(E_{i-1}-E_a\le g\le E_{i-1}-A_a).
The solvers retain these joint integer difference inequalities, rather
than bounding each step's gap independently. They use different
coordinates for the difference constraints and different polynomial
representations and branch orders.

If both summands are from before the latest reduced source, a doubling
right before the addition is impossible: each summand would be less than
half the peak. The newer summand's level gap is at most one, or zero if
the sum rises a level. When the latest source is used, its newer copy is
the peak; if a latest-source summand used a lower copy, neither summand
could exceed half the peak. For a fixed gap the normalized value's
contribution is just a dyadic shift. Every unbounded gap class is kept
symbolically, not discarded at the cutoff.

## Weight bounds and leading windows

Positive polynomials in the long-gap shifts keep identical symbolic
monomials together, with exact dyadic coefficients. The coefficient
weights add to an upper bound on the actual binary weight, even when
different groups later overlap. At a required carry across the newer
operand's leading level, separation (d) between the two summands
implies a loss of at least (d+1) from the sum of input weights.
Normalized values are in ([1,2)), and a no-rise addition must
strictly exceed the previous full peak. Bounds are all rounded outward.
Some modes re-evaluate earlier tails after future gap constraints tighten
them; signed coefficient differences also provide upper bounds for
strict order comparisons.

The window modes use the integer leading prefixes (a,b) of the shifted
summands, and a carry flag (c\in\{0,1\}) from below the window. The
sum's prefix is (a+b+c). If a carry enters the window, at least two
below-window ones have been removed from the low-part weight: there is
at least one merge below the window and the remaining carry bit is
represented in the prefix. Thus a safe whole-weight upper bound is
the pre-addition weight cap minus (v(a)+v(b)+2c), plus (v(a+b+c)).
The verifier takes the maximum over every prefix pair and carry still
possible under the outward numeric bounds; if a window is too wide it
skips it rather than pruning potentially valid branches.

## Reproduce

First reproduce the `xilon_range_completion` registry per the root
guide and leave the `xilon_chronological` checkers compiled. From the
repository root:

```sh
cd xilon_range_refined
for name in geometry tail_geometry wide_geometry regeometry wide_regeometry window_geometry window_regeometry; do
  c++ -O3 -std=c++17 "$name.cpp" -o "$name"
done
cd ..
python3 xilon_range_refined/replay_ledger.py xilon_range_completion
```

The runner uses the manifest's mode per graph, checks the explicit
512-ones control at target 512, and accepts an exclusion only if both
implementations independently reject at target 513 without exhausting
the budget. An unresolved branch or a feasible relaxation is not an
exclusion or an actual counterexample.
