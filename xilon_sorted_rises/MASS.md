# Large run on the 83-case independent frontier

This run uses the sorted pure suffix argument from [BATCH.md](BATCH.md).
The source is the independent 83-case frontier, excluding the four
cases previously proved whole. Every remaining case is in the
producer inventory. A coarse run tests every case; the fine producer
and the replay keep numerical budgets separate from proof status.

## Mass cover and transport strengthening

The first rise still lies within the fixed core: for a graph whose
first rise is later in its pure suffix, sort only the binomials
strictly after that rise. They preserve the entire core and final
value. If nothing follows the core, use the original phase directly.
Otherwise certify every possible first crossing of 4 in the sorted
suffix, then multiply its digit-weight cap by at most two per
remaining factor. The checker requires every prefix and every exact
subdivision before crediting a whole configuration.

Fine jobs split two core gap coordinates into integer ranges
0,1,2,3,>=4. Selected large regions have an additional exact
partition on the first two gap coordinates. A generator may
subdivide an unsuccessful slice further; a `cover` certificate
checks each complementary integer interval, with the final interval
running to infinity. A coarse proof may replace its entire prefix
partition only if it passes the same arithmetic verifier.

The kernel also exploits both rising additions. If a positive
normalized sum reaches 2^h, its major operand was below 2^h,
and the aligned minor has strict upper bound 2^(h-L), then the
major operand is strictly above 2^h-2^(h-L). For any c<=L, its
c leading bits therefore occupy the entire head of exact mass
2^h-2^(h-c). Their combined ancestry must consume at least the
minimum number of available positive tokens that can supply this
mass. Large-gap limits and copy relations are handled by exact
dyadic enclosures. This inference works for a mixed final update
as well as for a binomial factor; it does not apply the
binomial-only identity to a mixed update.

The proofs use no external Knuth–Stolarsky result. For context on
binary weight, see [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0)
and [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
The status of the unrestricted nine-small-step problem is not
determined by the filtered register.

## Reproduce the optional producer

    D=xilon_sorted_rises
    g++ -O3 -std=c++17 "$D/head.cpp" -lgmpxx -lgmp -o /tmp/xilon-mass-head
    python3 "$D/mass.py" --ledger "$LEDGER" --binary /tmp/xilon-mass-head --coarse --nodes 500
    python3 "$D/mass.py" --ledger "$LEDGER" --binary /tmp/xilon-mass-head --nodes 18000

The Python verifier is independent of GMP and does not trust
resource exhaustion or floating-point results. It certifies
both children of every split and all exact endpoint cuts.

## Replay the frozen verified batch

From the repository root, with the original registry CSV at
`$LEDGER`:

    D=xilon_sorted_rises
    cat "$D"/mass_data/wave2.xz.part-* > /tmp/ks-mass-wave2.xz
    for s in 0 1 2 3 4 5 6 7; do
      python3 "$D/mass.py" --ledger "$LEDGER" --archive /tmp/ks-mass-wave2.xz --shards 8 --shard "$s" > "/tmp/ks-mass-check-$s.json"
    done
    python3 "$D/mass_receipt.py" --ledger "$LEDGER" --proofs /tmp/ks-mass-wave2.xz --checks /tmp/ks-mass-check-{0,1,2,3,4,5,6,7}.json | cmp - "$D/mass-receipt.json"

The archive contains only whole verified-ID covers. The separate
`mass_data/screening.json` includes the coarse producer status
for every active case and crossing prefix, not claims of proof.
