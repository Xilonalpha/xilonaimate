# Coupled affine packets for the XILON proof engine

The previous proof grouped terms once individual gaps became fixed.
This checkpoint also tracks exact **differences** of exponents,
even when the individual gaps are still free or unbounded. It
keeps the previous proofs and examples intact and replays all
5,607 pending leaves of the [resumed frontier](../xilon_proof_resume/).
It is not an exhaustive proof of all 87 registered cases.

## Exact rule

An equality is obtained only from two opposite integer inequalities
or a collapsed coordinate interval justified by the earlier checker.
Rational row reduction gives an exact affine normal form for every
exponent. Terms with the same free linear part differ by a constant.
If their difference is nonintegral, no integer point realizes the
cell. Otherwise the terms form a packet: carry their coefficients
exactly once, independently of the unknown common shift. If fixed
offsets are far apart, the existing sparse band evaluator avoids
allocating an integer whose width depends on the gap.

Each original exponent gives a separate upper and lower endpoint
for the packet's common shift. Intersect these intervals.
For a signed phase comparison, bound each exact packet with the
endpoint favorable to the desired direction. For a positive weight
comparison, the packet yields positive binary tokens. Applying
leading-bit ancestry to all such tokens gives the exact upper
bound rule: the minimum number of tokens that could supply the
leading bit bounds from below the number spent there. No assumption
of independent original gap variables enters these inequalities.

A second bound uses a single row to limit a packet's shift.
Write g=l+u, where l is the certified vector of lower endpoints.
For a monomial on a set S with objective sum(u_i for i in S),
and a row a·u <= b-a·l with coefficients in {-1,0,1}, add the row coefficients to
the objective and subtract its right-hand side. Every negative
coefficient now sits at a position outside S and is bounded by
the position's known upper endpoint, if available. This gives
a valid improvement even without a new equality. It uses no
floating-point decision and introduces no bound on a free gap.

For context on addition chains and binary weight, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).
No outside solution is used.

## Archives

- `frontier.jsonl.gz` records each of the 5,607 prior pending
  leaves, keyed by its registered ID and its paths in both source
  trees. The first pass closes 4,538 leaves, including 4,102
  directly by the affine packet weight rule.
- `deep.jsonl.gz` tries a finer partition of selected unresolved
  leaves with the lowest existing weight ceiling. It records
  partial and closed trees separately. The verifier retains
  their remaining coverage obligations.
- `receipt.json` is the authoritative merged proof receipt,
  including the one-row checks and aggregate upper limits.
  Lower bounds are replayed from the unchanged, verified witness
  archive; none is inferred from a search budget.

Reproduce from the repository root, with the original registry CSV:

    python3 xilon_affine_packets/replay.py --ledger /path/to/registru.csv --archive xilon_affine_packets/frontier.jsonl.gz --deep xilon_affine_packets/deep.jsonl.gz > /tmp/ks-affine-packets.json
    cmp /tmp/ks-affine-packets.json xilon_affine_packets/receipt.json
    (cd xilon_affine_packets && python3 -m unittest -v)

The replay also checks the previous archives on which these paths
depend. The tests compare exact packet intervals against independent
dyadic evaluation, exercise nonintegral contradictions and check
that known witnesses stay under the certified caps.
