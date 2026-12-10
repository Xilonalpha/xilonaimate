# Coupling the original and quotient mantissas

The two-rise ledger already bounds Hamming weights in normalized
dyadic addition chains. For a positive dyadic (X) at binary level
(L), write its mantissa (m(X)=2^{-L}X), in ([1,2)). With
weight at most (w), its exact upper bound is (2-2^{1-w}):
the (w) largest possible set bits occupy the first (w) positions.

At a checked dominator (r), let (N_v=m(U_v/U_r)). On each
admissible quotient-level row, the original and quotient phases
determine (epsilon_vin\{0,1\}), with
(m(U_v)=m(U_r)N_v/2^{epsilon_v}).
If (epsilon_v=1), the two upper bounds must have product at
least 2, or this row is impossible. If it is zero, the quotient
mantissa is at most the original mantissa because (m(U_r)ge1).
Upper mantissa bounds are propagated by exact dyadic addition and
the mandatory lower bounds on shifts, then intersected with the
weight bound. This is a joint check; neither a numerical grid nor
a solver result is used.

A second exact rule charges carries whenever the output level is
above the levels of *both* operands, even if it is equal to the
previous chronological peak. The smaller operand's highest
possible column determines the minimum length of the carry chain
into the leading output bit. This rule is applied only when its
strict comparison is proved by the enumerated quotient levels.

The producer enumerates monotone switch locations within binades;
the verifier uses Boolean offset assignments, rejects impossible
chronological rows, and recomputes every cap using rational arithmetic.
The same previously checked binomial lemma is the only algebraic
auxiliary bound. The two formulations agree for the entire archived
set. Historical inspiration: normalized arithmetic and local transport
in the uploaded XILONAI archive. [Thurber and Clift (2021)](https://www.sciencedirect.com/science/article/pii/S0012365X20303861)
is context only, not a proof premise.

## Reproduce

With the canonical omitted manifest and the exact archive sequence OLD
for the [mixed-quotient ledger](README.md) (including certificates.xz
as its last entry):

    R=xilon_archive_reaudit_methods
    python3 "$R"/mantissa_wave.py "$MANIFEST" "$R"/ledger-receipt.json \
      --old "${OLD[@]}" | xz -T1 -5 -c > /tmp/ks-mantissa.xz
    cmp /tmp/ks-mantissa.xz "$R"/mantissa.xz
    python3 xilon_exhaustivity_live/ledger_wave.py "$MANIFEST" "$R"/ledger-receipt.json \
      --old "${OLD[@]}" --new "$R"/mantissa.xz |
      cmp - "$R"/mantissa-receipt.json

    PYTHONPATH=xilon_sorted_rises:"$R" python3 "$R"/test_mantissa.py

The two formulations agree on the archive; the independent integer
chain sample additionally checks 4,341 genuine two-rise heads.
