# Single-node conditional window: negative pilot

Partitioning one reused node's leading prefix into four intervals in a
7-bit window produced no exclusions beyond the unconditioned 7-bit pass.
The exercise used the 20,322 rows from the pre-extension checkpoint,
with the earlier fixed-grid prefix caps. This is not a new exclusion
certificate or an exhaustive test of branching strategies.

The check compares scan.cpp with branch.cpp on identical input. The
five output pairs were (94, 512), (160, 512), (1015, 512), (3285, 511),
and (3407, 511) in both cases. All five are already in the 10-bit
checkpoint. Do not count them again.

Each branch constrains an intermediate prefix; the four intervals cover
the whole leading-prefix domain. The pilot only attempts branching if
the unconditioned final upper bound is at most 580. This threshold limits
work, not the domain of a proof.
