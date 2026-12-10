# Recovered method: mixed quotients at graph dominators

The older common-ancestor archive suggested examining a common
factor of every ancestor on a reduced dependency subgraph.
Unlike the historical argument, this implementation does not
use an external result for quotients with few small steps.
It works on the normalized, increasing, two-rise sequence
already used by the active proof engine.

## Sound bound

Write (U_v=U_p+2^{-g_v}U_q) at retained operation (v),
where (pge q), all (g_v) are nonnegative, and (U_0=1).
Let (E_v) be the number of specified rises by (v), i.e. the
binary level of (U_v). The ordered-gap geometry proves
(g_vge C(q,v)), where (C(q,v)) counts mandatory doubling
blocks (t) satisfying (q<t<v); a block is mandatory when its
immediate reduced successor takes both operands from it.

A vertex (r>0) dominates a target (v) if every backwards path
from (v) to (0) goes through (r). Expand the recurrence only
until (r). Thus every retained vertex (b) of that stopped
subgraph has (U_b=U_r Q_b), with (Q_r=1) and positive dyadic
(Q_b). It obeys the same recurrence and original gap lower
bounds. No assumption is made about realizability of an
enumerated quotient level row. We need only cover the actual row.

Its level is (L_b=E_b-E_r-arepsilon_b), where
(arepsilon_bin{0,1}) and (arepsilon_r=0): divide the two
normalized mantissas in ([1,2)). The retained quotient values
increase strictly since division is by a fixed positive number.
For consecutive vertices (mathit{prev},b) in the stopped subgraph,
both parents of (b) are no later than (mathit{prev}) and the
minor factor is at most 1; hence
(Q_{mathit{prev}}<Q_ble 2Q_{mathit{prev}}).
It follows that (L_b-L_{mathit{prev}}in{0,1}).
In any one original binade, (arepsilon) is nonincreasing.
It vanishes in the root binade.

At a quotient rise the major's level must equal that of
(Q_{mathit{prev}}), or both summands lie strictly below
(2^{L_{mathit{prev}}}). At least
(1+L_{mathit{prev}}-L_q+C(q,b)) carries are needed: the lower
operand's leading bit lies at (L_q-g_b); the carry into
(L_{mathit{prev}}+1) must begin at or below that leading bit.
The exact Hamming identity subtracts the number of binary carries
from the sum of input weights. The identity applies to positive
dyadics after multiplying by a common power of two. At a quotient
nonrise the checker simply uses subadditivity.

Along a same-parent tail with (m) factors, the ratio of
quotient values is a binomial product, with level at least
(max(0,L_b-L_a-1)) when the tail starts at (a), or exactly
(L_b) when it starts at (r). Use the separately replayed
auxiliary product theorem and submultiplicativity of Hamming
weights. Maximizing over the admitted quotient rows gives a
bound (B), and then (w(U_v)le w(U_r)B).
Taking the minimum over the available dominators is sound since
each bound holds for every admissible normalized input. Ordinary
first-rise and carry bounds are retained from the current engine.

The generator uses the intersection recurrence for dominators and
enumerates per-binade switch positions. The checker recomputes
domination by a stopped traversal, enumerates Boolean offsets,
and rejects rows inconsistent with the chronological constraints.
Neither formulation uses a historical result file as evidence.

Context only: [Thurber and Clift (2021)](https://www.sciencedirect.com/science/article/pii/S0012365X20303861),
not a proof premise.

## Reproduction

Use the usual canonical omitted manifest and the exact archive
sequence for the immediately preceding recovered-files receipt,
including its own quotient archive. Then:

    R=xilon_archive_reaudit_methods
    python3 "$R"/certify.py "$MANIFEST" "$PRIOR" --old "${OLD[@]}" | xz -T1 -5 -c > /tmp/ks-mixed-quotients.xz
    python3 "$R"/certify.py "$MANIFEST" "$PRIOR" --old "${OLD[@]}" --archive /tmp/ks-mixed-quotients.xz
    PYTHONPATH=xilon_sorted_rises python3 "$R"/test_mixed.py

The checker validates identity, multiplicity, deduplication, and
the Hamming bound for each head. It never credits a missing,
conditional, or resource-exhausted certificate.

The same certificate is also integrated in the cumulative engine ledger.
After reproducing all predecessor archives in the previous command and
putting their paths in the shell array OLD in the exact recorded order:

    python3 xilon_exhaustivity_live/ledger_wave.py "$MANIFEST" \
      xilon_exhaustivity_live/recovered-files-wave/receipt.json \
      --old "${OLD[@]}" --new "$R"/certificates.xz |
      cmp - "$R"/ledger-receipt.json

Future ledger runs can use this cumulative receipt and append the
mixed-quotient archive digest in that same order, without recounting any
head certified by the earlier pure-quotient wave.
