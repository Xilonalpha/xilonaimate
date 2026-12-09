# Joint leading-prefix replay

This checkpoint starts from commit `b1262c7`, with 2,578 open graphs in
the restricted reduced inventory. The new manifest records **120**
further exclusions with both checkers, leaving **2,458**. These are
not results for the unrestricted nine-small-step problem.

## Joint prefix constraints

For a fixed width (K), the state of node (i) is the same integer
prefix (P_i=\lfloor 2^KX_i\rfloor) wherever it is used. It is not
chosen afresh for each operand occurrence. A gap (g) maps this prefix
to (\lfloor P_i/2^g\rfloor); the discarded fraction lies in the
dyadic interval from ((P_i\bmod 2^g)/2^g) inclusive to that value plus
(2^{-g}) exclusive. These intervals give an outward test for whether
the addition can carry from below the window. All admissible
finite relevant shift classes are enumerated. Once the gap exceeds
(K+2), the shifted prefix is zero and a single enclosing fractional
interval covers the entire remaining tail.

If the raw output prefix is (S), the normalized output prefix is
(S\mathbin{\gg}r_i). A no-rise step cannot decrease the prefix of
the previous peak. For each permissible triple, the old window weight
bound from `xilon_range_refined` is applied to the two summands and
the carry. Forward sweeps propagate upper weight bounds indexed by
prefix; reverse sweeps discard operand prefixes without compatible
output states. The weighted reverse sweep also propagates necessary
lower weights from the required terminal weight 513. If
(w_i\le w_p+w_q-d), a requirement (w_i\ge L_i) and upper bounds on
the summands imply (w_p\ge L_i+d-U_q) and symmetrically for (q).
If the summands come from the same source, the common source weight
must be at least (\lceil(L_i+d)/2\rceil). Requirements are minimized
over compatible triples, then intersected with existing requirements.
A very wide relation may be skipped; this retains a relaxation and
can never create an exclusion.

## Reproduce

Rebuild the `xilon_contract` registry per the root guide and keep its
results available. From the repository root:

```sh
for b in joint weighted_joint rejoint; do
  c++ -O3 -std=c++17 "xilon_joint_prefix/$b.cpp" -o "xilon_joint_prefix/$b"
done
python3 xilon_joint_prefix/replay_ledger.py xilon_contract
```

The runner validates the 512-ones control and requires both
implementations for every manifest entry. A budget hit or a
feasible relaxation does not count as an exclusion.
