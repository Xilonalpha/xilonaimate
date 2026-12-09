# Finite carry-cell reduction for the 87 remaining XILONAI cases

This is a finite reduction of the universal weight question, **not an
exhaustive enumeration** and not an exclusion of any registered case.
For each of the 87 exact gap domains, if a tuple with terminal binary
weight above 512 exists, then a tuple with the same phase signs and
the **same weight** exists with every gap at most **12,100,000**.
The statement preserves any weight, not just a threshold violation.

The [exact geometry and dyadic recurrence](../xilon_motif_exact/)
used below come from the project. Compare the general role of
small integer solutions in [Papadimitriou (1981)](https://dspace.mit.edu/entities/publication/9e3bac47-5459-4374-b9f2-2488412c6f05).
The argument here is given directly; no external result on addition
chains or digit weights is invoked.

## 1. Exact ordered carry cells

For each case, collect the exponents of every monomial of the four
phase comparisons (including the subtracted power of two), and
of the positive terminal polynomial. Before substituting the gaps
\(g\), each exponent is a linear form \(-\sum_{i\in S}g_i\) for
a square-free monomial, or a fixed anchor at 1 or 2. Every
polynomial contains the exponent zero; some also contain other
monomials that evaluate to zero. This does not affect the method.

Order all forms by their value at a tuple. For consecutive forms,
record the exact difference in \(0,\ldots,K-1\), or the condition
that it is at least \(K\). The spacing \(K\) is the binary length
of the largest number of formal terms across the five expressions,
counting the negative threshold term as one. In the 87 cases
this number ranges at most to 897, hence \(K\le10\).

Two tuples in the same cell have identical relative exponents in
each band of forms separated by large gaps; the bands may translate.
In any evaluated expression, all terms below a cut at exponent
\(e\) have absolute sum at most \(M2^{e-K}<2^e\), where \(M<2^K\)
is the maximum formal term count. A nonzero higher band has
absolute value at least its lowest power of two. Thus signs of
the four phase comparisons are fixed in the cell. For the
positive terminal polynomial, the binary blocks after carrying
cannot overlap across a cut, so weight is fixed as well. This
remains true for ties, cancellations in a signed expression, and
arbitrarily large gaps.

To replay the outputs from a cell one may replace each large
distance by exactly \(K\) and translate the lowest exponent to
zero. This is a symbolic evaluation, not a claim that the
resulting exponents are realized by a gap vector.

## 2. Small representative of every nonempty integer cell

Encode the ordered differences as linear equalities or inequalities
and include the exact geometric inequalities and nonnegativity.
All coefficients are in \(\{-1,0,1\}\); nonconstant rows have
right-hand sides of absolute value at most \(K\).
Indeed the constant anchors come after the exponent-zero form
under nonnegative gaps, and rows comparing different fixed
constants can be discarded. Small gap labels are exact integer
equalities; a large label is an integer inequality with bound \(K\).

Let \(n\) denote the number of coordinates, \(B\) bound the absolute
right-hand sides, and \(H=\lfloor (n-1)^{(n-1)/2}\rfloor\).
The polyhedron \(P\) is pointed because it lies in the nonnegative
orthant. Write it as the convex hull of its vertices plus the cone
of its extreme recession rays. This representation follows by
homogenizing the inequalities and intersecting the resulting cone
with the simplex where all nonnegative coordinates sum to one.
The slice is the convex hull of its vertices: a nonvertex can be
split along a feasible line until it hits a new tight constraint
in each direction, and induction gives a convex combination.

Each vertex of \(P\) is specified by \(n\) independent tight rows.
Cramer's rule, expansion along the replaced column and Hadamard's
bound on cofactors give each coordinate at most \(nBH\) in
absolute value. Each extreme ray is determined by \(n-1\)
independent homogeneous tight rows. Use its integer cofactor
vector with the feasible sign; every coordinate is between zero
and \(H\). If a starting integer point uses more than \(n\) rays
in a conic representation, remove a dependence while keeping all
coefficients nonnegative, until at most \(n\) rays remain. Subtract
the floor of each remaining coefficient times its corresponding
integer ray. The result is still an integer point in \(P\), and
its coordinates are at most \(n(B+1)H\).

Here \(n=11\), \(B\le10\), and \(H=100,000\). Therefore the entire
unbounded test reduces exactly to gaps in \([0,12,100,000]\), or
equivalently to feasibility of finitely many ordered carry cells.
The box is a theoretical bound, far too large to scan naively.
The useful implementation direction is to prune infeasible
partial cells and avoid enumerating their integer points.

## Reproduce the sample cross-check

    python3 xilon_carry_cells/replay.py --ledger /path/to/registru.csv --prior xilon_one_skip/root-receipt.json --witnesses xilon_motif_exact/witnesses.jsonl xilon_carry_cells/representatives.jsonl > /tmp/ks-carry-cells.json
    cmp /tmp/ks-carry-cells.json xilon_carry_cells/receipt.json

The replay checks 174 points, the 87 original witnesses and one
artificial large-gap point for each topology. The large-gap points
are copy-geometrically admissible stress tests, not necessarily
in the prescribed phase. It recomputes all linear rows and checks
them exactly at both endpoints. It compares compressed cell
evaluation with independent sparse arithmetic at both the source
and the representative. All sampled representatives have gaps
at most 5,269. This is **not** a universal small bound.
The optional `--generate` uses SciPy as a candidate producer only;
the standard replay requires just Python and never trusts a
floating-point feasibility or infeasibility claim.
