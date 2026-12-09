# A block-order obstruction and the remaining one-omission cores

This independent checkpoint audits a necessary condition before doing
any digit-weight arithmetic. It does **not** change the 87-case
registered frontier. The calculation ranges over chronological live
topologies above formal weight 512, independently of the distribution
of small steps or of the two rises. For terminology and context, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0).
Neither result is a premise.

## Block-order criterion

A reduced block consists of its base and all immediately following
doublings; its peak is its last value. Every value of an earlier block
is strictly smaller than every value of a later block.

In any increasing retained addition with sorted parent blocks
`(p,q)`, at least one summand must be the peak of block `p`. If
block `p` contains one value, the claim is immediate. Otherwise
each nonpeak in that block is at most half the peak, and each
summand from an earlier block is even below the base, hence below
or at most half the peak. Without the peak, the sum is at most the
peak, which already occurred before the retained addition.

Now take any two retained additions in chronological order with
parent pairs `(p,q)` and `(p',q')`. If `p' <= p` and `q' < q`,
the second first summand (its block peak) is at most the first
block peak, and the second other summand is strictly lower than the
first other summand. Consequently the second sum is strictly lower
than the first: no increasing chain realizes the topology. Equality
of the minor block indices alone does not justify such a cut.
The proof also covers nonconsecutive additions and multiple omissions.

## Inventory replay

The eleven-operation audit compares the complete topology sets
from the repository's forward and reverse enumerators. It also checks
the criterion twice, using a prefix maximum and direct ordered pairs.
Of 16,055 topologies, **1,765** are impossible by this criterion;
**430** of those are absent from the source database. Of the 3,354
single-omission topologies, 1,204 are impossible by this criterion.
At twelve reduced operations, the two complete enumerations agree
on 1,904,504 topologies and both versions of the block-order test
reject **554,567**. The comparison uses injective integer keys and
checks the formal weight and obstruction status of every topology.

    python3 xilon_one_skip_motif/audit.py --size 12 > /tmp/ks-one-skip-motif-12.json
    cmp /tmp/ks-one-skip-motif-12.json xilon_one_skip_motif/receipt-12.json

These are counts of **uncoloured topologies in the audited superset**,
not new eliminations from the 87 registered cases, and not counts
of historically certified eliminations.

    python3 xilon_one_skip_motif/audit.py --db /path/to/checkpoint410.sqlite --ledger /path/to/registru.csv > /tmp/ks-one-skip-motif.json
    cmp /tmp/ks-one-skip-motif.json xilon_one_skip_motif/receipt.json

See [original input provenance](../xilon_inventory_audit/) and the
[87-case receipt](../xilon_one_skip/root-receipt.json). Inputs are read-only.

### Re-auditing historical removals

The same rule proves 2,320 of the 8,559 historical exclusions.
Of these, **1,392** had no independent certificate in the previous
mantissa audit. The combined historical audit now certifies
**3,641**, leaving **4,918** historical removals to re-audit.
No original report or registry entry has been changed. The new
count uses the archived historical report by default. To replay
the earlier certificates separately:

    gzip -dc xilon_history_audit/history.json.gz >/tmp/ks-historical-proof.json
    python3 xilon_history_audit/check.py /tmp/ks-historical-proof.json

The new receipt records the digest of the sorted new IDs and the
digest of the historical input. These figures are distinct from
both the uncoloured topology counts and the open registry.


## A shared local polynomial for the 87

Number reduced operations from zero. The sole omission is at
operation r, and m=r-1. Let q be its minor parent and h the preceding
operation's minor parent, with h<q and q equal to m or m-1. There
are only pure latest-parent operations before m. Their normalized
value at vertex m is ABC, where A, B and C are products of the
binomials (1+2^(-g_i)) on [0,h), [h,q), and [q,m), respectively.

Let x,y,z be the dyadic multipliers of operations m,r,r+1. The
first two branches are A(BC+x) and AB(C+y). The next step always
rejoins them and is exactly

    A[(1+z)BC + yB + zx].

The first rise occurs after vertex m, so ABC<2. Every prefix
factor is at least one, and B contains at least one strictly
positive binomial increment. Thus 1<B<2. Strict increase at the
omission is equivalent to yB>x, which for positive dyadic powers
is equivalent to the integer inequality g_m>=g_r. This removes
the signed polynomial order test in every one of the 87 cases.

For 18 cases, there is one more addition, of a shifted copy of
the branch AB(C+y), before the pure tail. Its contribution inside
the brackets is wB(C+y). The tail multiplies by further binomials.
The audit expands the formula as a polynomial and independently
compares its monomial coefficients to the original graph recursion
for each of the 87 IDs.

After removing the common factor A and the pure tail, only **12
shapes of the local polynomial** occur. This does not equate their
feasible gap domains or their rise positions. A local proof can
transfer only after those constraints and the effect of the removed
factors have been checked. None of the 87 is credited as excluded here.
