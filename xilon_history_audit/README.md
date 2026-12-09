# Historical XILONAI exclusions: independent partial replay

This supplements the inventory audit in the [coverage note](../xilon_proof_kernel/COVERAGE.md). It uses
only the XILONAI input database and reports. No Knuth–Stolarsky prefix bound,
external proof, solver, floating-point operation or exponent cutoff is used.
The [original project's reproduction seed](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/artifacts/XILONAI_intrari_reproducere.zip)
contains the same report inputs.

| Historical IDs | Count |
|---|---:|
| Unique excluded IDs across the 24 reports | 8,559 |
| Occur in a report whose source permits the six- or eight-step prefix fence | 1,679 |
| Have positive recorded `prefix6` or `prefix8` reasons | 583 |
| Now independently shown infeasible by the mantissa certificate | 2,249 |
| Of those 2,249, also present in a fence-capable report | 29 |
| Of those 2,249, also have an explicit positive prefix reason | 3 |
| Not independently certified by this audit | 6,310 |

The flags describe possible use of a premise and evidence of a premise check,
respectively. They do not prove any ID requires that premise. An unflagged ID
is not automatically independent. A null certificate means this audit has not
settled it, not that the configuration is feasible. These are historical
removals from the 39,198-row seed; the 2,249 do not reduce the later open count.

## Proof of the arithmetic bound

Fix the eleven ordered non-consecutive-doubling operations and prescribed
rise positions encoded by a seed ID. For operation `i` let `d_i` be the length
of the run of consecutive doublings immediately before it, `P_i` the base-2
level at the peak of that run, and `r_i` its prescribed level increase (0 or 1)
above `P_i`. Normalize every reduced value `A_i` to
`M_i = A_i / 2**floor(log2(A_i))`; then `1 <= M_i < 2` and `M_0 = 1`.
A doubled copy of `A_k` has the same normalized mantissa; the largest
possible source level for such a copy is `P_(k+1)`.

When both operands of operation `t` come from the immediately preceding
block, they cannot both be the peak (that is the removed doubling), nor both
be lower (their sum would not exceed the peak). They must be distinct, one at
the peak and one below it. Therefore `d_t >= 1` for exactly the steps marked
as *mandatory* in this verifier; other steps may also have doublings.
This reasoning applies only to the immediately preceding block; the verifier
does not impose a distinct-copy requirement on equal older parents.

At operation `i`, the level deficit of an operand from block `k` relative to
the new output is at least
`r_i + sum(r_t, k+1 <= t < i) + count(mandatory t, k+2 <= t <= i)`.
Indeed, the exact difference between `P_i` and `P_(k+1)` telescopes to the sums
of those rises and the intervening actual doubling runs. At a mandatory
operation, the second operand from the immediately preceding block has one
additional level of deficit. Sum the predecessor mantissa upper bounds
scaled by these two dyadic coefficients. If the result is strictly below
one, the configuration is infeasible. Otherwise that sum, capped at two,
is a valid bound for the next operation. Induction proves each certificate.
This direct chronology test does not constrain terminal Hamming weight or
claim that the underlying inventory is exhaustive.

The use of level-defined steps accords with
[Thurber (1973), p. 229](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift, The Crouton Algorithm, pp. 1–2](https://additionchains.com/crouton.pdf).
The exact inequality and replay here are derived above and need no theorem
from either reference.

## Reproduce

Pass the extracted `xilon411` directory containing `checkpoint410.sqlite`
and `results*.json` to `audit.py`; then replay the independent certificates:

```sh
python xilon_history_audit/audit.py /path/to/xilon411 /tmp/history.json
python xilon_history_audit/check.py /tmp/history.json
gzip -dc xilon_history_audit/history.json.gz | cmp - /tmp/history.json
```

The audit records report SHA-256 digests and each ID's report numbers, possible
prefix fences, explicit prefix reason counts, and new certificate when issued.
The independent checker uses fixed-denominator integer arithmetic with
prefix sums instead of the generator's rational arithmetic. It checks all
issued certificates; the audit performs the independent input membership
reconciliation.
