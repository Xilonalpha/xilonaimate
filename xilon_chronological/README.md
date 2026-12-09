# Exact symbolic replay for latest-operand reduced graphs

This checkpoint covers only the filtered 11-node graph inventory. It tests
whether a graph can reach 513 binary ones with its two prescribed reduced
rises (and nine reduced small steps). It is not a census of nine-small-step
chains, and an unresolved branch gives no exclusion.

## Why the search covers unbounded gaps

For graphs in this batch, every node uses the latest reduced source.
The current full-chain peak is that source followed by a run of doublings.
The latest-source summand must use the peak. With no intervening doublings
the source has only one copy. Otherwise every older-source copy is below
the undoubled latest source and hence below half the peak; using a shifted
latest-source copy below the peak could not increase the peak. In the equal
source case, the smaller summand is a shifted copy with positive gap, since
consecutive doublings are not among the reduced operations.

Write each reduced value normalized by its leading power of two. At step
(i), with older source (a), normalized values evolve as
(X_i=(X_{i-1}+2^{-g_i}X_a)/2^{r_i}), where (r_i) is the prescribed
reduced rise bit. For a mixed node, a lower bound for (g_i) is the sum of
the earlier rise bits from (a+1) through (i-1), plus the minimum lengths
of intervening pure doubling runs (excluding the run attached to (a)).
Each pure step's positive gap is a lower bound for its preceding doubling
run. These are necessary constraints only: feasibility is not a witness.

For each gap the replay enumerates every admissible integer below 7 plus
a symbolic branch for all greater values, with the appropriate minimum.
In a tail branch the multiplier (2^{-g_i}) is a new formal variable.
For every subset of these variables, the algorithms add the corresponding
dyadic coefficients exactly. Every coefficient stays exactly on a
(2^{-80}) grid (at most eleven shifts by six and two rises); a second
implementation uses (2^{-100}). An upper bound for the normalized value
is obtained by substituting the smallest tail gaps, rounding upwards; a
lower bound is the constant coefficient. The sum of binary weights of the
coefficients bounds the actual weight, by subadditivity and invariance under
binary shifts. Bits carried between groups cannot increase that sum.

At a rise, if the smaller argument is at leading-level gap (g), then
its normalized contribution is strictly less than (2^{1-g}).
The peak must therefore have more than \(g\) ones: a normalized value
with at most \(g\) ones is no larger than \(2-2^{1-g}\) for \(g\ge1\).
Also, the lower argument has no bit above position \(-g\); the carry
must start at or below that position and pass bit zero. This removes
at least \(g+1\) ones from the combined pre-carry weight, yielding the
weight sum minus \(g+1\) as another upper bound. The same inequalities propagate through
unassigned steps using only known minimum gaps. The cap for a normalized
value of weight at most (w) is (2-2^{1-w}). At a mixed gap of zero,
the older normalized argument must be strictly smaller than the peak.
A branch survives unless a necessary condition fails; a work-budget hit
counts as unresolved.

The two checkers use different implementations of the coefficient sum
(maps and merged sorted vectors), dyadic scales, and opposite branch orders.
The rerun uses no precomputed prefix caps in either checker. Both checkers
must exclude every recorded ID and keep the 512-ones control feasible when
the target is lowered to 512.

## Reproduce

First reproduce the `xilon_distinct` registry per the root guide, then run:

```sh
cd xilon_chronological
c++ -O3 -std=c++17 verify.cpp -o verify
c++ -O3 -std=c++17 recheck.cpp -o recheck
python3 ledger.py ../xilon_distinct
```

See `summary.json` for the verified count. The manifest contains only
confirmed post-baseline exclusions, keyed to the preceding public ledger.
