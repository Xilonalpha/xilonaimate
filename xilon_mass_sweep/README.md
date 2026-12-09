# Larger two-rise sweep of the registered graphs

This is an additive independent XILONAI checkpoint, not a proof of
the entire eleven-operation class. For addition-chain and binary-weight
context see [Clift's Crouton paper](https://www.additionchains.com/crouton.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).
No external conjecture proof is a premise.

Starting from the 2,430-open checkpoint, the inventory audit checked
2,272 latest-parent IDs and 158 other IDs. Their terminal polynomials
and mixed-gap inequalities give 108 algebraic families of latest-parent
cases; the largest has 364 IDs. The audit independently verifies every
reported variable bijection, exact polynomial equality, and equality of
the lower gap bounds and mixed-gap constraints. The member IDs may have
different rising prefixes. This equivalence does not transfer a cert
that depends on those phase boundaries and does not itself close any ID.

The compiled GMP search is an untrusted certificate generator. A
700-node triage budget was tried on the 2,257 latest-parent IDs not
already earmarked by complete trees for this checkpoint. The other
15 latest-parent IDs were already in the candidate-tree queue. There
was no complete tree from that shallow sweep. Resource and budget
limits never count as exclusions. A targeted deeper pass and the
structural tests run separately. The non-latest-parent IDs still
require an appropriate checker.

## Frozen proof archive

The archive contains both the previous 18 certificates and the
newly verified trees. Replay them in one pass on the preserved
2,448-open CSV, as in [the two-rise guide](../xilon_two_rise/README.md),
substituting this archive for that guide's certificate input:

    xz -dc xilon_mass_sweep/certificates.jsonl.xz > /tmp/ks-wave.jsonl

The independent Fraction checker closes only the IDs in its receipt.
This replay verifies the ten-operation theorem archive for the
first-rise transfer instead of trusting a count. The optional CSV
export creates a new file without changing the historical input.

## Reproduce the search and grouping

    python3 xilon_mass_sweep/inventory.py --ledger /path/to/registru.csv --prior xilon_two_rise/receipt.json
    g++ -std=c++17 -O3 xilon_mass_sweep/sweep.cpp -o /tmp/xilon-sweep -lgmpxx -lgmp
    python3 xilon_mass_sweep/prepare.py --ledger /path/to/registru.csv --known xilon_mass_sweep/receipt.json > /tmp/xilon-jobs
    /tmp/xilon-sweep 700 < /tmp/xilon-jobs > /tmp/xilon-search.jsonl
    (cd xilon_packet_budget && python3 -m unittest -v test_packet_budget)

The preparation command above skips all IDs from the latest receipt.
To recreate a pre-publication queue instead, supply the preceding
receipt and the corresponding candidate files with repeated --known.

## Verified result

The 560-job deeper compiled pass produced six trees, all of which
replayed with the independent checker. Another 17 IDs closed in the
targeted Python pass, bringing this checkpoint to **23 new
exclusions** over the previous 2,430-open checkpoint. The cumulative
archive holds 41 independent exclusions on the original baseline;
**2,407 IDs remain** in the filtered 30,639-entry ledger. None of the
eight formerly conditional IDs was recertified by this batch.

The terminal-only universal family search and binade-budget
component test are experimental tools. They do not contribute any
unverified exclusions. In particular no terminal-only proof for the
364-ID family is claimed here.
