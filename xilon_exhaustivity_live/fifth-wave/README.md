# Deep continuation at eight, first complete screen at nine

The deeper pass at the eighth retained operation was run on the 488
families still unresolved in the fourth-wave receipt, with a producer
budget of 36,000 nodes per head. The separate screen at nine tested
all 16,502 open heads at 420 nodes per head. Budgets leave pending
heads and do not restrict the exponent values of a checked proof.

To reproduce, first regenerate the v2 omitted manifest and the prior
archives, as in the [fourth wave](../fourth-wave/README.md). These
commands assume that manifest at /tmp/ks-omitted.jsonl and that the
previous archive variable T and files still exist from that procedure.

    E=xilon_exhaustivity_live
    for A in "$E"/fifth-wave/r[89]-pack-*.xz.part-00; do
      B=${A%.part-00}
      cat "$B".part-* >"$T/${B##*/}"
    done
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/fourth-wave/receipt.json \
      --old "$E"/strict-heads.xz "$T"/old.xz "$T"/next.xz "$T"/seven.xz "$T"/len7_retries.xz "$T"/len8.xz "$T"/ordered.xz "$T"/pack-*.xz "$T"/retry-pack-*.xz \
      --new "$T"/r8-pack-*.xz --jobs 8 --length 8 |
      cmp - "$E"/fifth-wave/receipt8.json
    python3 "$E"/ledger_wave.py /tmp/ks-omitted.jsonl "$E"/fifth-wave/receipt8.json \
      --old "$E"/strict-heads.xz "$T"/old.xz "$T"/next.xz "$T"/seven.xz "$T"/len7_retries.xz "$T"/len8.xz "$T"/ordered.xz "$T"/pack-*.xz "$T"/retry-pack-*.xz "$T"/r8-pack-*.xz \
      --new "$T"/r9-pack-*.xz --jobs 4 --length 9 |
      cmp - "$E"/fifth-wave/receipt.json

Each exact replay checks archive hashes and regenerates the family
multiplicities from the canonical omitted universe. All credited
proofs check the complete head and transfer to every continuation in
their eleven-retained-operation class. The historical register is not
altered.

## Experimental signed chronology cut (not needed by these archives)

Every realizable normalized step has U_(i+1)>U_i. On a certified
gap box, expand their difference, cancel equal monomials and keep
signed integer coefficients. Bound every positive term at its lower
gap endpoints and every negative term at its upper gap endpoints.
An infinite upper endpoint makes a negative monomial's supremum
zero; no finite exponent threshold is assumed. The signed dyadic
sum is an exact upper bound. If it is nonpositive, chronology is
impossible throughout the box. Only nonlatest major steps need
this check; latest-major steps already increase strictly.

The Python checker independently recomputes this signed bound and
rejects a guard applied to a positive upper bound or a latest-major
step. The optional generator flag is `screen_wave.py --chronology`.
These additions were tested against independently evaluated rational
values. [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200)
provide background on reduction and exact search; their mathematical
result on Knuth–Stolarsky is not used.
