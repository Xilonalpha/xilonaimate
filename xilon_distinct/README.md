# Collisions and chronological bounds for binary factors

At an addition whose two operands are copies of the immediately previous
reduced node, the larger copy is the current chain peak: two strictly
smaller shifts of the same value could not sum to more than the peak.
The smaller copy is displaced down by some positive e. After removal
of a power of two the operation multiplies by (1 + 2^e).

* Equal exponents in two factors force one collision: the product has at
  most three ones. If one of three exponents is the sum of the others,
  the product has at most seven. Regroup terms using the DAG and use
  v(A+B) <= v(A)+v(B) and v(AB) <= v(A)v(B). When such a relation
  alone would prevent 513 ones, it may be forbidden in all branches.
* Keep upper and lower bounds on the normalized value A/2^floor(log2 A).
  It must belong to [1,2). A fixed binomial gives a multiplier
  (1 + 2^(-e)) divided by two if the reduced addition rises. A tail
  e >= K contributes an upper multiplier (1 + 2^(-K)), a lower
  multiplier 1, and a binary-weight multiplier at most 2.
* The masks variant groups contributions by the pure factors on their
  paths and uses the exact weight of the product of fixed factors in
  each group. The symbolic variant enumerates the gap between the old
  operand and the preceding peak when every addition uses the latest
  source. For each tail parameter, its negative power of two is kept as
  a formal symbol. Shifts in a common symbolic coefficient can be added
  exactly. The sum of coefficient digit sums bounds the actual digit
  sum. The constant coefficient bounds the value from below;
  substituting minimum possible gaps bounds the value from above.
* All upper endpoints are rounded up and lower endpoints rounded down.
  A branch limit means the computation returns unresolved; a feasible
  abstraction is not a witness.

Reproduction (C++17, GNU MP for the independent symbolic verifier,
Python 3.10+): reconstruct the preceding xilon_dyadic ledger using
the repository reproduction instructions. Then, in xilon_distinct:

    c++ -O3 -std=c++17 replay.cpp -o replay
    c++ -O3 -std=c++17 replay_extra.cpp -lgmpxx -lgmp -o replay_extra
    python3 ledger.py ../xilon_dyadic

This independently recomputes rational prefix caps and replays the
IDs in verified.tsv. summary.json states the result. A reference
control with nine small steps and exactly 512 ones stays feasible
when the target is lowered to 512.

Background: [Thurber and Clift, Addition chains, vector chains, and
efficient computation](https://doi.org/10.1016/j.disc.2020.112200)
and [Clift's statement of the product subproblem](https://mathoverflow.net/questions/456657/can-the-ideas-of-convex-optimization-be-used-to-prove-a-bound).

## Conditioning on the number of doublings

The dynamic variant uses an extra consequence of the same binomial
representation: if the gap in a pure consecutive addition is e, the
preceding block of consecutive doublings has length at least e. In
particular, assigning e > 1 may make an old source strictly farther
away than the static assumption of one doubling.

For older source a and later source b, the gap from the end of block a
to node b is the sum of reduced rises between a and b plus the lengths
of all intervening doubling blocks. The verifier substitutes the
branch-specific lower bound for each of those lengths. This decreases
the upper normalized contribution of old operands and, when there is
a carry across a level, increases the minimum length of that carry.
An unassigned or large exponent only provides a lower bound; no
large-exponent branches are removed from the domain.

The published manifest uses only basic and dynamic. The other modes
are retained as experimental directions and do not contribute to
the checkpoint tally. These are exclusions in the restricted 11-node
inventory, not a proof of the unrestricted conjecture.
