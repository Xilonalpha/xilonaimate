# Joint prefix fractions and an exact block-scoring primitive

This checkpoint starts from commit `6fb5a59`, with 2,458 open graphs in
the restricted reduced inventory. Eight additional distinct graphs
are excluded by two implementations, leaving 2,450. The unrestricted
nine-small-step case remains open.

Two exclusions come from jointly maintaining a possible fractional
remainder for each integer leading prefix. At a fixed prefix, shifting
a summand by an exact gap (g) divides its remainder interval and
adds the low bits of the prefix to that fraction. The shift classes
above the window precision remain unbounded. For a fixed carry and
output prefix, the two operand remainders determine a linear
interval constraint on the output remainder. This constraint can
also be propagated back to either operand. Bounds are rounded
outward, and incompatible triples are removed. A hull is taken
over all supporting triples, so skipped or coarse relations
cannot introduce an exclusion. The other six exclusions use a
wider range of integer-prefix widths with the earlier weight rules.

## Reproduce the replay

Build the preceding `xilon_joint_prefix` registry per the root guide:

```sh
for b in fraction refraction wide_prefix rewide_prefix; do
  c++ -O3 -std=c++17 "xilon_fraction_state/$b.cpp" -o "xilon_fraction_state/$b"
done
python3 xilon_fraction_state/replay_ledger.py xilon_joint_prefix
```

The runner validates the 512-ones control and requires both
implementations for every listed graph at threshold 513.

## Next direction: finite relative-exponent cases

The separate `separation.py` module scores one prescribed ordering
and adjacent-gap case exactly, without evaluating powers whose
absolute exponents may be huge. It is not counted in the eight
exclusions. Write (M) for the sum of absolute coefficients and set
(L=\lceil\log_2 M\rceil) when (M>0). If the highest exponent in
a lower block is (u) and a following block starts at (v>u+L),
all terms below (v) together have magnitude at most
(M2^u<2^v). Thus lower blocks cannot carry into higher blocks for
a nonnegative sum. For a signed sum the highest nonzero block
determines the sign. Inside a block all adjacent gaps are explicit
integers in ([0,L]), so exact arithmetic needs only relative shifts.

In a full graph verifier, the exponents are affine forms in integer
gap variables. Sorting term positions and splitting each adjacent
difference into (0,\ldots,L) or (>L) gives finitely many cases,
with separate linear feasibility checks. The current module only
scores a provided case. It does not certify coverage or feasibility,
and an exhaustive implementation may be expensive.

```sh
(cd xilon_fraction_state && python3 -m unittest -v test_separation)
```

The tests compare against direct integer arithmetic on 6,000
deterministically generated inputs, and include very large gaps,
cancellations, empty inputs and cut boundaries.
