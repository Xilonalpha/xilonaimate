# XILON PROOF ENGINE: certified carry-cell decisions

This checkpoint preserves the earlier project artifacts and adds
a reversible, proof-producing threshold decision procedure. It uses
no theorem of Clift about Knuth–Stolarsky. Compare the independent
certificate paradigm in [Cheung, Gleixner and Steffy](https://arxiv.org/abs/1611.08832)
and the general small-solution argument in [Papadimitriou](https://publications.csail.mit.edu/lcs/pubs/pdf/MIT-LCS-TM-152.pdf).
None is a premise of the claims below.

## No exponent grid

The specialized frontend starts from the [exact one-omission geometry](../xilon_motif_exact/)
for the 87 cases. Its decision tree branches only on the integer difference
of two affine monomial exponents. A split D<=k versus D>=k+1 covers all
integer values. A complete carry leaf has an ordered list of exponent
forms and verified labels 0 through K-1 (exact distance) or >=K
(separated bands) for all adjacent forms. A representative point supplies
an order to try, but is not used as evidence that the whole cell has
that order. The verifier derives the labels and computes the exact
phase signs and terminal binary weight.

A branch can also close early by exact interval bounds, a phase
contradiction, or a digit-weight cap. For the latter, fix coordinates
whose endpoints agree and group monomials by their remaining masks.
The groups are scaled by unknown powers of two, so the sum of their
separately computed weights is an upper bound. An empty rational
relaxation is certified by an explicit nonnegative integer linear
combination of valid rows whose coefficient vector is zero and
whose right-hand side is negative. GCD division rounds each
right-hand side down, preserving the integer solutions.

The complete fallback `linear.py` also handles infeasibility with
a nonempty rational relaxation. Equalities are eliminated using
unimodular integer transformations and exact divisibility checks.
Ordinary Fourier elimination projects exactly if one sign side
has unit coefficients (or no bounds). Otherwise choose a coordinate
and one side of bounds: for each choice of other coordinates, take
the least feasible integer coordinate for lower bounds, or greatest
for upper bounds. Some selected bound then has slack between zero
and its coordinate coefficient's absolute value minus one. For each
such bound and slack, substitute the corresponding equality, lowering
dimension. Every branch is either checked by a certificate or explicitly
recorded as pending. Numerical hints are optional; no floating-point
solver outcome is trusted by the verifier.

In an unrestricted threshold run, each comparison has finitely many
split boundaries (independent of the maximum gap), and the fallback
integer solver reduces dimension. Therefore the algorithm terminates
mathematically without an exponent-wise sweep. This is not a promise of
a practical running time. A budgeted run is not an exhaustive proof.
Maximum search uses threshold decisions and returns an attaining gap
tuple plus a matching certified upper bound. A family's maximum is the
maximum over all of its registered IDs, including their own phase and
geometric constraints; the local polynomial shape alone is not enough.

## Frozen frontier

The checked pilot covers all 87 registered IDs at threshold 512 in
the sense that it records a partial tree for each, **not** that all
their domains were proved. It verifies 3,159 closed branches:
612 interval contradictions, 825 integer-row conic contradictions,
991 phase closures, and 731 weight closures. There are also 3,339
pending branches. No entire ID has been closed by this run.

The second archive improves the attained lower bounds for the
12 algebraic shapes. Its heaviest independently replayed chain
has **448** ones with nine small steps. This is not an upper bound.
The receipt lists an interval for each shape. Its conservative
upper bounds propagate at least one carry at each rise plus the
distance between the smaller leading operand and the preceding
peak. No shape's maximum is claimed exact in this checkpoint.

## Arbitrary fixed reduced length and rise positions

Let f>0 count retained operations, let d_i be the length of the
doubling run just before operation i, and let g_i be the normalized
exponent gap of its minor operand. These are n=2f nonnegative
integer variables. Let p>=q be the sorted parent blocks for the op.

The major summand must use its block's peak. Otherwise, when the
block has a doubling, both summands are at most half that peak;
when it has no doubling the block has only one copy. The minor copy
exists exactly if the sum of d_t for q<t<=i is at most g_i and
g_i is at most the sum for q<=t<=i. Let a_i be the sum of d_t for
p<t<=i. With U_0=1, use the recurrence

    U_(i+1) = 2^(-a_i) U_p + 2^(-g_i) U_q.

Test U_(i+1)>U_i, and the prescribed absolute normalized levels
2^r_i<=U_i<2^(r_i+1). The upper bound U_(i+1)<2U_i then follows
from the actual operand order: if q<i, that block is strictly
below the current base; if p=q=i, require g_i>=1 so the minor
operand is not the peak. These conditions are sufficient:
reconstruct the minor copy index as sum(d_t, q<=t<=i)-g_i and
induct on chronological operations. This allows multiple omissions
and does not exclude equal old operands. An ordinary consecutive
doubling never contributes a small step; the endpoint small-step
count is f-r_f. f=0 is the trivial powers-of-two case.

Each monomial has 0/−1 exponent coefficients: a dependency path
never reuses a minor gap, and major edges use disjoint intervals
of doubling indices. For each index the monomial uses at most
one of d_i and g_i. Use signed comparisons for chronology and
binades and a positive polynomial for every intermediate weight.
All comparison term counts are at most max(3*2^(f-1),2^f+1), so
K=f+1 separates the bands exactly. The resulting integer cell
coefficients are in {-1,0,1}; the absolute right-hand sides are
at most K after deleting constant rows (normalized monomials are
nonpositive and the fixed nonnegative anchors follow exponent 0).

Apply the [bounded representative argument](../xilon_carry_cells/)
with n=2f and B=f+1. A universal simple bound is n(f+2)H with
H=floor((n-1)^((n-1)/2)). One can sharpen H in this model:
a difference row in each pair (d_i,g_i) is one of 00, ±10, 0±1,
(1,−1), (−1,1); the copy rows also have this property. In each
cofactor, map the unit vectors of each complete pair of columns
to unit vectors at 60 degrees, scaling its determinant by
sqrt(3)/2. Transformed rows have length at most sqrt(f),
including the one unpaired column. Hadamard gives

    H = floor(sqrt(f^(2f−1) * 4^(f−1) / 3^(f−1))).

The finite representative preserves **all** levels and intermediate
Hamming weights. It also preserves the number of binary carries at
each retained addition, namely the sum of the two operand weights
minus the output weight. This is a fixed-f theorem. It does not by
itself bound f for a fixed number of small steps.

## Reproduce

From the repository root, with the original registry CSV:

    OPTIONS="--ledger /path/to/registru.csv --prior xilon_one_skip/root-receipt.json --witnesses xilon_proof_engine/incumbents.jsonl.gz"
    python3 xilon_proof_engine/frontier.py $OPTIONS --archive xilon_proof_engine/frontier-512.jsonl.gz > /tmp/ks-proof-engine.json
    cmp /tmp/ks-proof-engine.json xilon_proof_engine/receipt.json
    gzip -dc xilon_proof_engine/incumbents.jsonl.gz > /tmp/ks-engine-incumbents.jsonl
    python3 xilon_motif_exact/replay.py --ledger /path/to/registru.csv --receipt xilon_one_skip/root-receipt.json /tmp/ks-engine-incumbents.jsonl | cmp - xilon_proof_engine/incumbent-receipt.json
    (cd xilon_proof_engine && python3 -m unittest -v)

Use `--nodes 0` for the unbudgeted threshold algorithm, and
`--maximize-family A B C` for an exact-family search without a
time guarantee. A completed family proof is independently checked
by `--check-family FILE`. No source register is rewritten.

## Exact transport continuation

The [resumable independent transport verifier](../xilon_sorted_rises/CHECKPOINT.md)
conserves checked transport cuts across runs without giving credit to
unfinished branches. Completed trees still use the separate strict archive
verifier.

## Whole-family proofs and inventory scope

- [Affine equality quotient](../xilon_family_invariants/README.md) provides
  reusable Hamming caps on explicit equality subfamilies.
- [Complete f=11 coloured-superset audit](../xilon_exhaustivity_live/README.md)
  reconstructs the omitted scope without modifying the original inventory.
- [Second-rise prefix transfers](../xilon_sorted_rises/FAMILY-HEADS.md)
  eliminate whole families of omitted continuations with checked proofs.

## Historical source recovery

The [historical archive audit](../xilon_archive_reaudit/README.md)
binds the recovered Git snapshot and member manifests. Its two exact
integration tracks are the [mixed quotient](../xilon_archive_reaudit_methods/README.md)
for omitted configurations and the [historical-removal replay](../xilon_archive_reaudit_db/README.md).
They maintain separate counts from the active case register and give
no credit to the external conditional ledger.
