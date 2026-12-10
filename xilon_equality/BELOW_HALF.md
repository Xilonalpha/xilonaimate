# First separation below half: exact classification

Use the hypotheses of [HALF_SHIFT.md](HALF_SHIFT.md): both
operands of the first nondoubling rise have phase t>=3 and
are shifts of the same odd value A. Set M=2^(t-1), N=2M,
D=2^M-1. Let the shift separation now be g=M-1, and
let d=N-weight(B) be the deficit of the rise.

**Theorem.** For d in {0,1}, the possible A are exactly:

| Deficit | Odd anchor A | Parameters |
| --- | --- | --- |
| 0 | D(1+2^h) | h=M or h>=2M |
| 0 | P+2^b D | j a power of two, 1<=j<=M/2; P=D/(1+2^j); b>=2M-1-j |
| 1 | D(1+2^(M+1)) | no free parameter for fixed t |

All listed cases are realizable and require no use of the general
population inequality. The new equality family has prefix weight
3N/4; the first rise repairs this deficit completely.

## 1. Prefix possibilities

Write e=N-weight(A). The carry budget is C=N+d-2e>=g+1=M,
hence e<=M/2. A rise also forces at least g leading ones in A.

If e<M/2, rigidity gives a distinct-factor pure product.
The leading-run proof in HALF_SHIFT.md forces the sorted gaps
except the last to be the dyadic list for D: a departure before
the final gap gives leading run <=M/2+1<M-1 for t>=4.
For t=3 the same conclusion follows from the short mantissa
argument in [MIXED_PHASE.md](MIXED_PHASE.md): the only extra
candidate 459 has e=2, outside this branch.
So A=D(1+2^h), h>=M, is itself saturated.

If e=M/2 the exact three-quarter lemma from
[HALF_BOUNDARY.md](HALF_BOUNDARY.md) gives either a distinct
pure product (excluded by the same leading-run argument)
or an expansion with distinct columns

    S = {0,b,c} + T,  0<b<c,
    T = subset sums of t-2 positive binomial gaps,
    H=max(T),  G=max(S)=c+H.

Each column has exactly one such label. The three ternary
layers have cardinality M/2 each. Set r=G-g.

## 2. Saturated prefix: exact product calculation

The support of D(1+2^g) is [0,M-2] together with {2M-1}.
Multiplying by (1+2^h) always produces the indicated rise.
The only possible overlap between the two raw supports is at
2M-1, occurring exactly for M+1<=h<=2M-1.
At h=M+1 its successor is empty, so this is exactly one
carry. For h>=M+2 in that overlap range its successor is
occupied, so there is more than one carry. Outside the overlap
range there are no carries. This gives the first and third rows.

## 3. Three-quarter prefix, d=0

The carry path has exactly M columns, from G through G+g.
It starts at G, so S contains [r,G] and the only pair in S
at distance g is (r,G). Also [r-g,r-1] is empty.

The two labels in this unique pair must differ in all
binomial choices and in the ternary choice: changing a shared
choice makes another pair. Thus r is either 0 or b. Zero
would put the entire support in the top M columns, incompatible
with 3M/2 bits. So r=b>g (because 0 is occupied), and
H=g+b-c<g. The lower layer lies below the top interval, and
the two upper layers fill its M columns with no extras.
Consequently (1+2^(c-b))P=D for the binary product P
with support T. Uniqueness of dyadic gaps tiling the interval
then gives j=c-b a power of two and H=M-1-j.
The empty band below the top is equivalent to H<b-g, or
b>=2M-1-j. This proves the second row.

Conversely, construct P using its t-2 dyadic factors, insert
the missing gap j to obtain D at phase t-1, and double D
up to shift b. Add the previously retained P: this is a small
step since P lies strictly below the shifted block. The
resulting A has the specified band and unique overlap, so the
same-phase rise has deficit zero.

## 4. Three-quarter prefix, d=1 is impossible

Here exactly one extra outgoing carry occurs at a column w<G.
It starts at an overlap (no preceding carry below G). The
top interval [r+1,G] is occupied, because propagation above G
requires the shifted operand's top g bits to be ones.

**If w<G-1.** There is an overlap at G to start the
upper path, and column w+1 must be empty in both shifted
inputs to stop the earlier carry. In particular S contains
[r,G]. The only distance-g pairs end at w and G.
The labels of (r,G) cannot share the ternary choice
(three possible pairs) or two or more binomial choices
(at least four pairs). If they share one gap s, both select it
because G selects all gaps. Flipping it makes w=G-s.
If s<=g+1 then w+1 lies in [r,G], a contradiction.
If s>g+1 the entire lower copy for this factor ends at
G-s<r; the upper copy has only 3M/4 columns, too few for
[r,G]. Thus no binomial choice is shared and r is 0 or b.
As before r=0 is impossible; if r<=g then the bit 0
shifts to g in [r,G], and would make an early overlap
whose successor g+1 is still occupied, a contradiction.
So r=b>g and H<g. The two upper layers fill [r,G], as
in section 3. The lower layer itself has span H<g and
the upper interval has just one internal pair at distance g.
Hence any extra overlap must shift a lower bit into [r,G],
where its successor is occupied (it is below G). Contradiction.

**If w=G-1 and r is occupied.** There are exactly two
distance-g pairs, at G-1 and G. The same 3/4-layer counting
excludes shared ternary choices and two shared binomial choices
for (r,G). Also r>g: otherwise the overlap from shifting 0
to g must be at G or G-1, forcing r=0 or r=1, and the
whole support would have at most M+1<3M/2 columns.
If there is no shared binary choice, r=b and H<g, so
r-1 is absent. But the pair ending at G-1 requires it.
If there is a shared binary choice, its gap is 1 (the only
other pair ends one column below G). Now r=b+1;
the alternative r=1 was excluded. The zero layer has top
H<=g because H=g+b+1-c, so lies below r. The upper two
layers must fill the M columns of [r,G], but they also
contain b=r-1, giving too many columns. Contradiction.

**If w=G-1 and r is absent.** The unique distance-g pair
is (r-1,G-1); its labels share no choices. To lower G by
one, either a single binomial gap 1 was removed, or the
ternary choice was changed from c to b=c-1. Both cannot
occur, since all labels are distinct.

* In the first case the label of r-1 selects only the
  gap 1 and ternary choice 0 or b. Thus r=2 or b+2.
  In fact r>g: if r<g, shifting 0 ends at g in the
  occupied top interval and forces r=1; if r=g, shifting
  the bit 1 gives g+1 in the top interval and cannot end
  at G-1 for g>=3. Hence r=b+2. Since c-b>=2
  (otherwise the gap 1 gives duplicate labels), H<=g<r.
  The upper layers must supply the M-1 top columns
  and also b,b+1 below them, exceeding their size M.
* In the second case the lower label uses no binary gap
  and ternary choice 0 or c. Thus r=1 (too few columns)
  or r=c+1. In the latter case H=M and the required top
  interval is [c+2,c+M]. The upper layers have both
  base columns c-1 and c below it, so they cannot fill
  the interval alone: c<=M-2 is necessary for the lower
  layer to contribute. If c<=M-3, shifting 0 to g=M-1
  hits the top interval below the allowed overlap at G-1.
  If c=M-2, shifting c-1 to 2M-4 hits that interval
  below G-1. Both contradict uniqueness.

This exhausts the possible single extra carry.

## Reproduction and scope

The classical carry identity is from
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
Compare [Clift's inventories](https://additionchains.com/SmallStepEnumeration.html);
no priority claim is made. Only this separation and this specified
first rise are classified here.

    python3 xilon_equality/below_half.py --test | cmp - xilon_equality/below_half_regression.json
