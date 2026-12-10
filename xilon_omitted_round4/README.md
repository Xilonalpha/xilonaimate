# Exact backward mantissa propagation

This continuation starts with precisely **35,031** omitted configurations
from [the preceding authenticated archive](../xilon_omitted_round3/receipt.json).
It leaves the closed active register and all earlier files intact.
Neither Clift's proof nor an unverified claim is used as a premise.

**Verified now:** 8,081 newly certified configurations across 7,144 heads. **Remaining:** 26,950.

## Bounds used in this wave

For a retained addition (U_v=U_p+2^{-g_i}U_q), let
(r\leq 2^{-g_i}\leq s). Forward interval addition yields
(L_v\ge L_p+rL_q) and (H_v\le H_p+sH_q), where a new bound is
intersected with the previous one. Backward subtraction yields
[
 L_p\ge L_v-sH_q,quad H_p\le H_v-rL_q,qquad
 L_q\ge (L_v-H_p)/s,quad H_q\le (H_v-L_p)/r .
]
The last bound is used only if (r>0). When both operands use the
same source, divide by (1+2^{-g_i}) instead; both reciprocal bounds
are then monotone. These are necessary inequalities even when the
operands share ancestors, because each interval contains the actual
value rather than postulating independent choices of values.

Chronological order is strict. If
(z=L_{v-1}-H_p>0), it implies (2^{g_i}<H_q/z). Thus the upper
integer gap bound is (\lceil\log_2(H_q/z)\rceil-1), including
the exact power-of-two boundary. This complements the non-strict
bounds from both output binades. The preceding physical-copy
windows continue to constrain all gaps.

The dynamic variant uses normalized integer units of
(2^{-40}), rounding lower bounds down and upper bounds up.
When a very long shift falls outside this representation, zero is a
safe lower contribution and at most one unit is a safe upper
contribution; this weakens an inference, it does not exclude any
large exponent. Likewise a sparse mantissa upper bound is rounded
up. Finite iteration counts and exponent-independent arithmetic
therefore do not impair the validity of any closing certificate.

The C++ solver logs each new physical or mantissa cutoff. The
Python verifier reconstructs each logged cutoff from the bound
box at that point. Independently generated tests sample actual
integer chains, then check every implied interval contains the
actual gap. A false cutoff at a feasible box is also rejected
by the proof kernel.

## Reproduction and count discipline

Use the canonical omitted manifest and predecessor archives described
[in the first reconciliation](../xilon_omitted_reconcile/README.md).
The preceding batch's archive and all earlier keys are authenticated
before checking new proof records. A short completed record is counted
by its exact number of continuations, not by the number of attempted
branches. Repeated keys in different portfolios are counted once.

The supplied compressed remainder has its decompressed SHA-256 authenticated by the pinned preceding receipt. For an independent regeneration from the original archives use `python3 xilon_omitted_round4/scope4.py --regenerate`. From the repository root:

```sh
R=xilon_omitted_round4
mkdir -p "$R/work" xilon_omitted_reconcile/work
cat xilon_omitted_reconcile/certificates/canonical-manifest.xz.part-* |
 xz -dc > xilon_omitted_reconcile/work/omitted.jsonl
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round4-families.xz
python3 "$R"/screen4.py verify /tmp/round4-family-replay.xz /tmp/round4-families.xz
python3 "$R/test_backlinks.py"
python3 "$R/test_grid.py"
```

Compare scope and counts with the [cumulative receipt](receipt.json).
The reproducible threshold is the same as in prior waves: a head
ending at the second rise at position (h) is bound at (2^{h-2}),
which transfers to 512 after any admissible continuation to eleven
retained operations. This is not a reduction of arbitrary chains
to eleven operations. For structural search context, see
[Thurber (1999)](https://epubs.siam.org/doi/abs/10.1137/S0097539795295663).
