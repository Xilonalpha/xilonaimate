# Shared exact constraints for pure prefixes

These rules restrict sets of copy-gap assignments shared by whole
families of reduced graphs. They are **not graph exclusions**.
A pure prefix of length m and r reduced rises requires the product
of its m exact dyadic factors `1+2^(-g_i)` to lie in
`[2^r,2^(r+1))`. Every gap is an integer at least one.

- A subset of small upper thresholds gives a lower bound for
  the product, since all other factors exceed one. If that
  lower bound reaches the upper endpoint, the entire threshold
  box is impossible.
- A full tuple of lower thresholds gives an upper bound. If
  it lies strictly below the required lower endpoint, the
  entire box is impossible.

The catalogue uses sorted thresholds to encode these constraints with
counts of gaps under or over given values. This uses commutativity of
the product, **not** the assumption that an order swap is legal in the
underlying graph. Only finitely many boxes are generated; all gap
values outside that catalogue remain unrestricted. Tests compare
against direct rational arithmetic, including unbounded-gap
instances. This profile shares normalization work across families
without imposing any cutoff on a mathematical gap.

```sh
(cd xilon_prefix_profiles && python3 -m unittest -v test_profiles)
python3 xilon_prefix_profiles/pilot.py --limit 80
python3 xilon_prefix_profiles/pilot.py --ledger xilon_commute/registru.csv --limit 65 --count 6
```

The two-pure-step one-rise control has only gaps (1,1) and final
weight two. With the new profile constraints the cell pilot closes
this control after one blocker, versus 28 on the same setup without
them. The six residual inventory instances hit their 65-cell
budgets; none was counted as an exclusion. The low-level
root-copy/guarded-commutation scan on all 2,448 residual graphs
also produced no new accepted candidates.
