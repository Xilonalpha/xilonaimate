# Binomial quotients on the omitted eleven-operation universe

The recovered binomial audit suggested a reusable shortcut. We
reimplemented the numerical check using an explicit integer stack and
binary searches at monotone endpoints. The archived scripts were read
and compared but are not executed by this verification. No conditional
exclusion from them is included.

## Mathematical bound

For normalized values (U_v), a retained step with both parents (p)
has (U_v=U_p(1+2^{-g})), with nonnegative integer gap (g).
Follow any consecutive path of (m) such same-parent steps backwards
to an ancestor (r). Then (U_v/U_r) is a product of the corresponding
(m) binomials. Factors with gap zero are exactly 2; removing them
subtracts the same amount from the factor count and from the binary
level. This does not change the Hamming weight or the difference
(s=m-\lfloor\log_2(U_v/U_r)\rfloor).

The auxiliary exact enumeration certifies the bound (2^s) for the
product for every (0\leq s\leq 12). The number of positive-gap factors
at a fixed (s) is finite: the product is at most ((3/2)^m), and its
level requires it to be at least (2^{m-s}). Sort the gaps; at a
partial product whose weight is already small enough, each remaining
factor can at most double the weight. Otherwise, when its current
normalized value is below the lower phase bound, the common upper
envelope of all remaining factors decreases strictly to 1. An exact
integer binary search finds the last possible next exponent; the
entire infinite complementary tail is pruned. If that strict
gap-to-threshold argument fails, the checker stops rather than
accepting the branch.

If the binary levels of (U_v,U_r) are (L_v,L_r), the quotient
level is at least (L_v-L_r-1); for (r=0) it is exactly (L_v).
The quotient is also at least 1. Thus the product bound and
submultiplicativity of Hamming weight yield a bound for (U_v)
from a previously bounded (U_r). Combine it with the existing
first-rise and mandatory-transport bounds. The producer walks
forward over all pure roots, whereas the verifier reconstructs each
path backwards. Direct length-eleven heads end at the actual
terminal operation; shorter heads use the previously checked
second-rise transfer theorem.

## Replay

Regenerate the v2 omitted manifest and the prior archives as in
the [sixth-wave README](../sixth-wave/README.md). These commands
continue in that same temporary directory T.

    E=xilon_exhaustivity_live
    R="$E/recovered-files-wave"
    cat "$R"/quotients.xz.part-* >"$T/quotients.xz"
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/sixth-wave/receipt.json \
      --old "$E"/strict-heads.xz "$T"/old.xz "$T"/next.xz "$T"/seven.xz "$T"/len7_retries.xz "$T"/len8.xz "$T"/ordered.xz \
        "$T"/pack-*.xz "$T"/retry-pack-*.xz "$T"/r8-pack-*.xz "$T"/r9-pack-*.xz "$T"/r10-pack-*.xz "$T"/r9b-pack-*.xz "$T"/c9-pack-*.xz "$T"/c10-pack-*.xz \
      --new "$T"/quotients.xz |
      cmp - "$R"/receipt.json
    python3 "$R"/active_bounds.py | cmp - "$R"/active-receipt.json

The new archive lists each complete head and its bound. Replay
independently recomputes the quotient calculation and derives
the continuation count from the hash-bound manifest. The active
receipt is separate: tightening an upper bound is not closing a
case. None of these calculations uses Clift's result.
