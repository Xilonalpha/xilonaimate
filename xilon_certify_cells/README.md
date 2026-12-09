# Pilot generator for relative-exponent proof trees

This generator uses the existing XILONAI model of integer affine exponents
and produces trees for the existing [independent checker](../xilon_proof_kernel/).
It does not load an external mathematical result. It seeks a valid
integer point in the current branch, sorts the exponents there, and uses
the resulting exact gaps or provable separations to propose a leaf.
When a bound is not yet provable, it splits into complementary integer
inequalities. Negative and positive terms are also tried with a monotone
sign envelope. Binary transports are scored exactly inside each block.

Z3 proposes branch points; SciPy proposes multipliers. Neither is trusted
for a verdict. Every multiplier is rationalized and checked with exact
integer arithmetic; the proof kernel replays the final tree, including
both halves of every split. A solver UNSAT without a replayable certificate,
a budget limit, or a numerical candidate is **not** an exclusion.

At a fixed graph each exponent difference has finitely many relevant
sorted cases: its exact difference within the carry window, or one of
the two unbounded tails. This establishes a finite symbolic partition;
it does not assert that this pilot successfully searches all of it or
supplies a complete integer infeasibility procedure. A primary precedent
for separating computational discovery from rigorously checked arithmetic
certificates is [Cheung, Gleixner and Steffy](https://arxiv.org/abs/1611.08832).

```sh
# Requires Python, NumPy, SciPy, and system libz3 only for generation.
OPENBLAS_NUM_THREADS=1 python3 xilon_certify_cells/search.py --budget 80
# Verification of the saved trees requires only Python.
for f in xilon_certify_cells/controls/*.json; do
  python3 xilon_proof_kernel/check.py "$f"
done
```

All three synthetic controls replayed. A six-graph residual pilot is
recorded in `residual-results.jsonl`; none was certified. This experiment
does not alter the independent register.

The regression tests also check that the genuine weight-two equality case
is not excluded and that a deliberately exhausted branch budget is not
reported as proof.
