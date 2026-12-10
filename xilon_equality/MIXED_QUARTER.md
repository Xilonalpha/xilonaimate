# The quarter boundary for consecutive-phase operands

Use the hypotheses of [MIXED_PHASE.md](MIXED_PHASE.md): the
first nonliteral rise is B=A+R, with operands from phases
t and t-1; g=lambda(A)-lambda(R). Normalize by the power of
two dividing A. Put m=2^(t-2), M=2m, N=4m, and d=N-weight(B).

**Theorem.** For t>=4, at g=m+1 and d in {0,1}, only equality
occurs, and the normalized inputs are precisely

    A=(2^M-1)(1+2^h),   R=(2^M-1)2^(h-g),   h>=M+g.

For t>=5, at g=m, equality is also classified completely. The
family above (now g=m) still occurs; the only additional family is

    A=(2^m-1)(1+2^h)(1+2^k),
    R=2^(k-m)(2^m-1)(1+2^h),
    m+1<=h<=2m-1,   k>=h+2m.

For g=m, d=1, this proof excludes deficit one whenever the
phase-t operand has deficit less than m. The case where it
has exactly m is not asserted closed.

## Prefix reduction

As in MIXED_PHASE.md, with e_A=N-weight(A), e_R=M-weight(R),
the exact count C=M+d-e_A-e_R is at least g+1. Also A has
at least g leading ones. In the first stated range e_A<m;
in the second we make that hypothesis (automatic at d=0).
There is a pure product of distinct binomial gaps for A:
prefix rigidity gives purity and a repeated gap would
cost N/4=m. The odd part of R removes the actual last
chronological gap j, so its slot relative to A is j-g.

Consider the ordered gaps of A and the first departure from
the dyadic list. [HALF_SHIFT.md](HALF_SHIFT.md) gives leading
run <=2u when the expected gap is u. If at most three gaps
remain, each is at least u+i for i=1,...,number remaining.
For three gaps the product of their normalized factors is at
most (1+x/2)(1+x/4)(1+x/8), x=2^(-u). Multiplying by
(1-x) yields a deficit strictly larger than x/8 (all subsequent
coefficients of the product after the linear term are negative).
The leading run is therefore <=u+2. At g=m+1 the first
departure cannot be before the penultimate slot (earlier
u<=m/2). At g=m, t>=5, an antepenultimate departure has
u=m/2 and gives u+2<m; any still earlier has 2u<m.
Thus a departure is last or penultimate in the ranges covered.

If it is last, or there is none, A=(2^M-1)(1+2^h) with h>=M.
The carry argument from MIXED_PHASE.md applies here unchanged:
with k0=M-g<=m allowed extra carries below the top of R,
removing a dyadic core gap forces M-k0+1>k0 extra carries.
Removing h gives either at least M-1>k0 extra carries if
h<M+g, or exactly M total carries if h>=M+g. This gives
only d=0 and the stated family.

If the departure is penultimate, A=(2^m-1)(1+2^h)(1+2^k)
with k>h>=m+1. For g=m+1, the leading run requires
normalized distance to 2, divided by 2, at most x/2 for
x=2^(-m). If h>=m+2, the normalized product is bounded
by (1-x)(1+x/4)(1+x/8), after division by 2; its deficit
is greater than x/2. Therefore h=m+1. The condition then
forces 2^(-k)>x^2/2, by expanding
1-(1-x)(1+x/2)=x/2+x^2/2. Hence k<=2m.
But the two middle m-bit blocks overlap in that range.
The carry starts at k and continues through k+m-1, then
stops at k+m, before the next block at h+k. Thus exactly
m bits are lost, contradicting e_A<m.

At g=m, an overlap k<h+m would cost exactly m carries by
the same argument. Thus k>=h+m, and the four disjoint blocks
of A start at 0,h,k,h+k, each of length m. Then e_A=e_R=0,
so the rise has at most 2m+1 carries. Write r=h+k-1
for the leading column of R. The m+1 columns from r through
A's top are mandatory.

## Four-block carry classification at g=m

If j=h, R has length-m blocks ending at h-1 and r.
They overlap the preceding A blocks exactly when h<=2m-1.
In that case the first overlap carries through h-1 and
then at h, yielding at least m+1 carries by column h if one
counts from h-m (the start of the R block). This is
disjoint from the mandatory upper path and exceeds budget.
If h>=2m, there is no overlap or carry at all. So j=h
is excluded.

If j=k, R has length-m blocks ending at k-1 and r.
If its low block overlaps the A block at h, a carry
starts at k-m (since k>=h+m), proceeds through k-1
and also through k, giving m+1 carries below r. Therefore
k>=h+2m is required. Then there is no low overlap, and
the upper overlap exists exactly when h<=2m-1. In that case
there are exactly 2m carries starting at h+k-m and ending
at the top of A. This yields the additional equality family.

Finally suppose j is a dyadic core gap. The four R layers
end at -1,h-1,k-1,r. If a carry enters column k, it
continues through the m-bit block there. Together with a
carry below k and the mandatory m+1 above, this exceeds the
budget (r>=k+m). Thus the upper carry path starts at or
above k, from A's upper pair of blocks and R's last layer.
Translate those two A blocks and that R layer down by k:
the corresponding inputs are present in the lower half
of the addition, with possibly extra bits. The outgoing
carry recurrence is monotone in both inputs, so it forces
at least another m+1 carries below r (the translated
mandatory interval is [h-1,h+m-1]). The two groups cost
at least 2m+2, again impossible.

## Realization and scope

The two-block family uses the construction in MIXED_PHASE.md.
For the four-block family, build the dyadic core 2^m-1 in
phase t-2, use gap h to obtain the phase-(t-1) base, record
its shift k-m while doubling to shift k, and use the undoubled
base to form A in a small step. Adding that earlier shift
gives the classified first rise. The proof uses
[Thurber's carry identity](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and independent structural lemmas, not the global population
bound. Compare [Clift's small-step catalogs](https://additionchains.com/SmallStepEnumeration.html).
No priority claim is made.

    python3 xilon_equality/mixed_quarter.py --test | cmp - xilon_equality/mixed_quarter_regression.json

**Follow-up.** [MIXED_QUARTER_EDGE.md](MIXED_QUARTER_EDGE.md)
closes the previously open deficit-one case at g=m and extends
the exact-quarter classification to t=4.
