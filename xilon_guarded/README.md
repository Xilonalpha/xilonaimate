# Guarded commutation and root-copy gauge pilot

This is a search-space pilot, not a new exclusion certificate.

The latest-operand geometry allows the common power of two of all
selected root copies to be divided out. In this form the first
zero-shift root copy can be chosen among the finitely many old root
references. The checker enumerates every possible first zero; for a
symbolic tail it uses only the implications it can express without a
cutoff. The exact proof of the symmetry and the guarded two-step
commutation are described in [SYMMETRIES.md](../xilon_proof_kernel/SYMMETRIES.md).

The guarded version retains all cases where a later consumer might
read a start-source copy outside the duration of a swapped run.
Otherwise a lexicographic representative has nondecreasing gaps in
the two pure small steps. This test is performed as a necessary check
on a numerical/geometric relaxation, not as a new claim of coverage.

Rebuild the `xilon_commute` registry, emit the same rows as in earlier
scanner inputs (index, first rise, 11 ordered parent pairs, 11 ignored
legacy weight-cap fields), then run:

```sh
c++ -O3 -std=c++17 xilon_guarded/guard.cpp -o xilon_guarded/guard
xilon_guarded/guard 8 850000 < input.txt
```

All 2,448 residual configurations remained undecided in this pass.
None was added to the ledger. A feasible relaxation is not a
counterexample to Knuth–Stolarsky.
