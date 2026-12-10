# Exact two-arm reductions in the ten-case roster

The input scope is the SHA-256-pinned ten-case roster of
`xilon_active_complement/receipt.json`. This is not a full inventory
certificate. Omitted inventory and historical recertification are separate.
No theorem of Clift is a premise.

Let the first mixed arm be (A=RP+xR), the second (B=(1+y)RP),
and the next node (C=B+zA). Here (P) is the binomial bridge
between the common dominator (R) and its later descendant; (x,y,z)
are inverse powers of two. The strict chronology (A<B) gives
(x<yP). If the upper bound on (P) is (2^h), the integer row
(g_y-g_x\le h-1) follows. The checker reconstructs the bridge
from parent indices and checks the upper bound with an independent
integer numerator/denominator calculation.

When (z=1), the reduced expression for (C/R) is (2P+yP+x).
For a bridge of (d\ge1) binomials this starts with (2^{d+1}+1)
dyadic atoms after the initial factor 2 is carried. Any certified
collision reduces the available atoms to (2^{d+1}) or fewer; the
remaining pure factors multiply that cap by at most 2 each. In
particular, (g_x=g_y) gives the collision at the constant term of
(yP), independently of the size of the gaps.

The strict arm can also use `distinct-motif`. With exterior pure
product (F), terminal expression
(U_n=2FP(1+2^{-g_y-1})+xF) has at most (2^N+2^m) atoms,
with (m) the number of exterior factors and (N=m+d+1).
A repeated exponent among the (N) factors cuts the main term's
cap to (3\cdot2^{N-2}), since ((1+2^{-g})^2) has at most three
ones. For distinct exponents the optimistic product is bounded
by sorting lower endpoints and assigning the smallest available
distinct exponent at each slot. Fixed factors are reserved before
that greedy calculation. Also, a first binary-level rise at position
(t) of the sorted positive distinct exponents consumes at least
(t+1) carries. That loss doubles through each remaining factor.
The checker separately verifies actual inequalities, only with exact
integers/rationals.

Experimental guards additionally implement exact multi-affine corner
bounds, nonnegative combinations of phase/chronology constraints,
and rounding strictly below a rational threshold to an exact sparse
dyadic. These guards are separate from claimed exclusions.
Belta and Habets' [multi-affine rectangles
paper](https://research.tue.nl/en/publications/controlling-a-class-of-nonlinear-systems-on-rectangles/)
was used for context, and [Thurber's addition-chain
paper](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
for comparison on binary carries.

A stronger reduction treats the entire main binomial product as sorted
by its distinct positive exponents. A potentially violating graph has
a subcritical main product. The initial exponents must agree with
(1,2,4,8,\ldots) until the first absent power: a smaller noncanonical
gap immediately raises the binade, with enough carries to compensate
for the whole separate addend. A larger gap cannot raise the binade:
if the missing power is (G), the sum of all possible later
(2^{-g}) is at most (2^{-G}), and their product is strictly below
(1/(1-2^{-G})). The canonical prefix itself is
(2(1-2^{-G})). Thus `canonical_motif.py` grows only the canonical
head and bounds entire remaining branches, with no global gap cutoff.
Each noncanonical continuation is certified independently; unfinished cases are not credited.

The zero second-arm gap is the same reduction with the join and
second-arm multipliers exchanging roles, and the extra shift becoming
the sum of two gap variables. If both gaps are positive, a different
finite partition applies. For distinct pure gaps a product (R\ge2)
encounters a first noncanonical factor with gap (a<G). The identity
\[
(2^G-1)(1+2^a)=2^{G+a}+(2^G-1-2^a)
\]
keeps exactly (G) ones, cutting the pure product's cap in half.
When (R<2), unequal join gaps and the derived chronology row give
a normalized output below 4; equal join gaps have their own algebraic
proof. Thus only pure exponent equality slices require individual
certificates. Their overlap is harmless: the graph is counted once.

## Verified checkpoints

The active roster is closed: all ten graph certificates were independently
replayed, and there are no unresolved branches. The final roster is
recorded in [active-receipt.json](active-receipt.json). This does not
close the separately omitted 50,772 configurations or the unrestricted
nine-small-step conjecture.

Two branches in each of 49 exact partitions, spanning all ten graphs,
were verified: the impossible direction by the derived chronology row,
and the equality branch by a certified atom collision. The third
direction was still open at this earlier checkpoint, which did not
change the active count. The full inherited-layer replay and a separate changed-path-only
replay agree on all 49 partial partitions. The latter never issues
complete-graph credit.

## Reproduction

Run `python3 xilon_active_ten/test_ten.py`. To replay the archived
proof over the two frozen layers:

```sh
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
python3 xilon_active_ten/replay_ten.py verify base.xz parent.xz \
  xilon_active_ten/certificates/motif.xz
```

A `chrono-open` certificate explicitly remains pending, even when
both the impossible strict arm and the equality arm have been
checked. A closed graph must have no uncovered frontier branch.

For the complete-graph batches, replay each archive separately (they
share the same base but are disjoint in graph ID). With Bash:

```bash
mkdir -p proof-replay
for n in {01..09}; do
  cat xilon_active_ten/certificates/batch-$n.xz.part-* > proof-replay/batch-$n.xz
  python3 xilon_active_ten/replay_ten.py verify base.xz parent.xz \
    proof-replay/batch-$n.xz > proof-replay/batch-$n.receipt
done
python3 xilon_active_ten/merge_verified.py proof-replay/combined.xz \
  proof-replay/batch-*.xz > proof-replay/active-receipt.json
cmp proof-replay/active-receipt.json xilon_active_ten/active-receipt.json
```

The merge rejects overlapping ID sets, mismatched archive hashes,
incorrect origins, and any batch that still has an open branch.
