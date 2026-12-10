# Resuming the XILON carry-cell archive

This checkpoint refines pending leaves of the frozen
[proof-engine frontier](../xilon_proof_engine/frontier-512.jsonl.gz);
it does not regenerate or rewrite the original register, proof archive,
or witness archive. Each replacement is keyed by its registered ID and
its binary path from the previous proof root. The verifier reconstructs
the integer constraints from that path. It rejects duplicate or
nonpending replacements and checks both archives before counting a case.
The focused trials are kept separately; only a stronger conclusion can
replace the first-stage result in the merged receipt.

## Exact strengthening

**Exchangeable exponents.** For each graph the verifier tests each
proposed transposition on the complete geometric row set, the four
phase polynomials, and the terminal polynomial. Symmetric coordinates
can then be sorted within each group. This operation preserves the
phase and weight of every feasible point, though not necessarily its
location in the old proof tree. The old closed leaves are still
checked without adding symmetry. Every representative which is not
in an old closed leaf must be in one of the checked pending leaves.

**Phase endpoints.** Fix all but one gap at the favorable endpoint
of its current interval. In the two upper tests, use lower endpoints;
in the two lower tests, use upper endpoints, treating infinity as
a vanishing dyadic term. Each signed phase polynomial is then exactly
A+B*2^(-g_i), with B>=0. Integer bit lengths and a dyadic comparison
give a new integer endpoint when A<0 and B>0. These are necessary
constraints, so their exact iteration can strengthen the integer
infeasibility checks. The optional arithmetic size limit in the
propagator skips an inference, never excludes a point.

**Leading-bit ancestry.** Group monomials with the same unknown
exponent part and carry their fixed coefficients exactly. This gives
a list of positive binary tokens, each with a computable upper value
using the lower gap endpoints. If a leading bit at 2^k is required,
some subset of the tokens must sum to 2^k under exact binary carries.
If the largest L upper values still cannot supply it, the ancestry
must consume at least L+1 tokens. Every other bit consumes at least
one additional token. The verifier computes this upper bound at
the selected intermediate vertices and the endpoint, together with
ordinary transport lower bounds from the operands' leading positions.

All these rules use integer arithmetic. For background on binary
weight and addition chains, see
[Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0)
and [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).
No external Knuth–Stolarsky result is a premise.

## Verified checkpoint

The archive refines all 3,339 original pending paths. It completely
closes 2,076 of them, including one closure from the focused run.
The other 1,263 original paths have 5,607 new pending leaves in
the merged tree. A total of 2,576 new closed leaves are used by the
merged proof. The upper endpoint improves for 19 individual IDs;
no registered ID is fully closed at 512, and no family maximum is
claimed exact.

## Reproduce

From the repository root, with the original registry CSV:

    python3 xilon_proof_resume/resume.py --ledger /path/to/registru.csv --archive xilon_proof_resume/delta.jsonl.gz --overlay xilon_proof_resume/focused.jsonl.gz --witnesses xilon_proof_resume/lifted-witnesses.jsonl.gz > /tmp/ks-proof-resume.json
    cmp /tmp/ks-proof-resume.json xilon_proof_resume/receipt.json
    (cd xilon_proof_resume && python3 -m unittest -v)

The focused archive reprioritizes differences close to the zero
exponent, so the search resolves short intervals before ordering
more distant monomials; it is not an exponent-grid search.

The receipt distinguishes the **old pending paths closed entirely**
from the new leaf count (some old paths were split into several
smaller paths). Unresolved leaves remain declared pending, and
none of the 87 IDs is closed unless all of its paths are proved.
Family brackets are separate from exact maxima and do not replace
any prior witness.
The optional shift-separation search in `lift.py` improves eight
attaining examples. One family goes from a verified 400 to 416;
the largest observed value is still 448. The older archive remains intact.
