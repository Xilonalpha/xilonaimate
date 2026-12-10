# A sharp gap bound near binary-weight saturation in addition chains

*XILONAI research note. Working draft, 10 December 2026.
Not peer reviewed; no priority claim.*

**Abstract.** Let the first non-doubling level increase in an
increasing addition chain use operands from consecutive small-step
phases $t$ and $t-1$. If its output has binary weight $2^t-1$,
the gap between the leading binary levels of its operands is
strictly less than $2^{t-2}$, for every $t\ge4$. Conversely
each nonnegative gap below that threshold is attained. The proof
uses only exact binary carry counts and structure before the
first non-doubling rise; the global Knuth–Stolarsky inequality
is not a premise.

## 1. Statement and conventions

A labelled addition chain is a strictly increasing sequence
starting at 1 in which each value is the sum of two specified
earlier values (the same value may occur twice as an operand).
Put $\lambda(x)=\lfloor\log_2 x\rfloor$ and let $w(x)$
count the ones in the binary representation of $x$.
A step is *small* if $\lambda$ stays unchanged, and a *rise*
otherwise. A literal double is a value equal to twice its
immediate predecessor. The phase at any point is the number of
small steps taken so far.

**Theorem.** Suppose $t\ge4$, $B=A+R$ is the first
rise that is not a literal double, and $A,R$ are in phases
$t,t-1$, respectively. Write $g=\lambda(A)-\lambda(R)$.
There exists such a chain with $g$ and $w(B)=2^t-1$
if and only if $0\le g<2^{t-2}$.

This quantifies over explicit chains, not just endpoints or
shortest chains. It classifies attainable gaps, not all chains
at each gap. Throughout put $m=2^{t-2}$, $M=2m$,
$N=4m$, and $D_u=2^u-1$. We sometimes divide both
operands by the largest power of two dividing $A$. Relative
binary columns can then be negative; carries and weights are
invariant under a common shift back to integer columns.

## 2. Three elementary prefix facts

**Carry budget.** At a sum of two binary integers the weight
loss is exactly the number $C$ of outgoing carries
([Thurber, Lemma 1](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)):
sum the binary recurrence over its columns. For a rise, the
carry must travel from the smaller leading level through the
larger, hence $C\ge g+1$. Before the first nonliteral rise,
phase $j$ has weight at most $2^j$, by subadditivity at a
small step and invariance under doubling. Set
$e_A=N-w(A)$ and $e_R=M-w(R)$. A deficit-one rise gives

$$
 C=M+1-e_A-e_R\ \ge\ g+1,\qquad g\le M.
$$

For a rise the mantissa $A/2^{\lambda(A)}$ exceeds
$2-2^{1-g}$, since $R/2^{\lambda(A)}<2^{1-g}$.
Consequently $A$ has at least $g$ leading ones. If
$C=g+1$, the only overlap is at the leading column of $R$,
and $A$ has at least $g+1$ leading ones: above that overlap
only $A$ can propagate the carry.

**Prefix rigidity.** Before the first nonliteral rise, each
phase has a single base followed by its literal shifts. If
a small step at phase $j$ uses an operand from phase at most
$j-2$, the weight cap in phase $j$ is
$2^{j-1}+2^{j-2}$, and at most doubles in each later phase.
Thus $e_A<m$ forces every small step through $A$ to add two
shifts of the preceding base. Its odd part is a product of
$t$ factors $1+2^h$, with total exponent sum $G$ equal
to its leading column. The odd part of $R$ deletes the actual
chronological last factor $1+2^j$; in normalized coordinates
$R$ is shifted by $j-g$. Here and below a gap is positive.
If two factors have the same gap, exchanging the two equal
choices gives $m$ disjoint pairs of coincident labelled
terms, so $e_A\ge m$. In the strict case all gaps are distinct.

**Leading-run bound.** In a pure product with distinct
sorted gaps, consider the first departure from $1,2,4,\ldots$.
If the expected gap is $u$, put $x=2^{-u}$.
The preceding normalized product divided by 2 is $1-x$.
The next gap cannot be less than $u$: for $u\ge2$ it
would multiply by at least $1+2x$ and overshoot 1; for
$u=1$ gaps are positive. Therefore the remaining gaps
are at least $u+1,u+2,\ldots$. Their reciprocal powers
sum to at most $x$; the normalized deficit from 1 is
strictly larger than $1-(1-x)e^x\ge x^2/2$, so the
leading run has length at most $2u$. If only two gaps
remain this improves to $u+1$, since
$(1-x)(1+x/2)(1+x/4)<1-x/4$. With three it improves
to $u+2$, by the same calculation with $1+x/8$.

## 3. Upper bound: the strict-prefix case

Assume $g\ge m$ and $d=1$. For $g>m$ we have
$e_A<m$. Start with this strict-prefix case, including
$g=m$ when the prefix is strict.

By the leading-run bound, a departure can occur only in
one of the last two positions. Indeed an antepenultimate
departure has $u=m/2$, whose bound $u+2<m$ holds for
$t\ge5$; at $t=4$ the maximum product for that departure
is $(3/2)(9/8)(17/16)(33/32)<15/8$, insufficient for
four leading ones. An earlier departure has $2u<m$.

If the ordered gaps first depart last, or never depart,
the odd part of $A$ is $D_M(1+2^h)$, $h\ge M$;
the two blocks are disjoint, and both operands are saturated.
If $g=M$, the budget forces the minimum carry path, requiring
$M+1$ leading ones; this forces $h=M$. Then $R$ has
leading column $M-1$ and its second-highest bit is one or two
columns lower (the smallest remaining dyadic gap). Both belong
to the full $A$-block, contradicting uniqueness of overlap.
If $m\le g<M$, set $k_0=M-g\le m$. The leading
column of $R$ is $h+k_0-1$. If the deleted factor is
a core dyadic gap $j<M$, the lower block of $R$ ends
at $k_0-1$, inside the first block of $A$; this forces
$M-k_0+1>k_0$ carries below the leading level of $R$,
more than the budget allows. If the deleted gap is $h$,
$R$ is a full interval of $M$ bits ending at $h+k_0-1$.
If its lower end is below $M$, the overlap gives at least
$M-1>k_0$ extra carries. Otherwise there are exactly
$M$ carries in the upper block, so the deficit is zero.

In the penultimate-departure case,
$A=D_m(1+2^h)(1+2^k)$ with $m+1\le h<k$.
The two-gap bound immediately implies $g\le m+1$.
If the leading run is at least $m+1$, the deficit of the
normalized product from 1 is at most $x/2$, $x=2^{-m}$.
If $h\ge m+2$ it is greater than $x/2$, by the bound
$(1-x)(1+x/4)(1+x/8)$. So $h=m+1$. The expression
$1-(1-x)(1+x/2)=x/2+x^2/2$ then forces
$2^{-k}>x^2/2$, hence $k\le2m$.
The middle blocks overlap and carry from column $k$
through $k+m-1$, with no further carry. This costs $m$
bits, impossible in the strict case.

It remains here to treat $g=m$, in which the same
middle-block overlap would cost $m$ bits whenever
$k<h+m$. Consequently $A$ has four disjoint blocks of
length $m$ at $0,h,k,h+k$, with $k\ge h+m$.
Write $r=h+k-1$ for the leading column of $R$.
The mandatory carry path from $r$ has length $m+1$;
the two saturated operands give the budget $2m+1$.

* If the deleted gap is $h$, $R$ has full blocks
  ending at $h-1$ and $r$. For $h\le2m-1$ the
  lower overlap starts at $h-m$ and propagates through
  $h$, giving at least $m+1$ carries below $r$.
  For $h\ge2m$ neither block overlaps any $A$ block,
  so there is no rise.
* If the deleted gap is $k$, its lower block ends at
  $k-1$; if that block meets the block of $A$ at $h$,
  the carry starts at $k-m$ and propagates through $k$,
  again exceeding the budget. Otherwise $k\ge h+2m$.
  The upper overlap now exists iff $h\le2m-1$, and when
  it does there are exactly $2m$ carries, giving equality.
* If the deleted gap is a core gap, $R$ has four layers
  ending at $-1,h-1,k-1,r$. A carry entering column
  $k$ would persist through the entire $m$-bit block at
  $k$, giving at least $1+m+(m+1)$ carries. Without
  such an incoming carry, the mandatory path comes from
  the two upper $A$ blocks and the last $R$ layer.
  Translate these by $-k$. The corresponding inputs
  are present below, and carry propagation is monotone in
  the input bits. Hence another $m+1$ carries occur
  in $[h-1,h+m-1]$, disjoint from the upper path.
  This too exceeds the budget.

In each case there is no deficit-one rise.

## 4. Upper bound: the exact three-quarter prefix

The only remaining possibility is $g=m,e_A=m,e_R=0$.
The carry budget is exactly $m+1$, so the only overlap is
at $r=\lambda(R)$, and $A$ contains $[r,G]$, where
$G=\lambda(A)=r+m$ in normalized coordinates.

If the prefix was pure with distinct gaps, the preceding
mantissa analysis applies because the run is at least $m+1$.
The only nonsaturated option is $h=m+1$,
$m+2\le k\le2m$. After normalizing its middle carry,
the support of $A$ is $[0,m-1]$, $[h,2m]\setminus
\{k\}$, and $[k+m,k+2m]$. Deleting $h$ gives
an $R$-block on $[1,m]$, causing an extra overlap.
Deleting $k$ places a bit at $k-1$ in its lower
block. Deleting a core gap $j$ also places a bit at
$k-1$: the core with that gap removed has leading column
$m-1-j$, and its $k$-copy is shifted by $j-m$.
Since $R$ saturates, its raw exponents are distinct and
this bit is present. In both deletions $k-1$ overlaps
an occupied middle column, impossible.

In all other cases, there is a shared core $P$ of
$t-2$ binomial factors, with weight $m$; $R$ is
a shifted binomial multiple of $P$, and $A$ is the
carry-free product of $P$ by a trinomial at offsets
$0<b<c$. To see this, if a stale parent occurs in the
prefix, it must first occur at phase $t$, because $R$
saturates phase $t-1$. At that last small step the
phase-$(t-1)$ operand contributes two shifted copies of
its phase-$(t-2)$ core, and the stale operand one more
(the mass $3m$ forces that stale phase to be $t-2$).
If instead the prefix is pure with a repeated gap $j$,
the repeated pair must contain the last factor, because
$R$ saturates. Replace $(1+2^j)^2$ by
$1+2^{j+1}+2^{2j}$. In either case exactly $3m$
raw terms remain, equal to $w(A)$; hence the ternary
layers are disjoint.

At the unique overlap $r$, the $R$-label selects all
core factors, because it is the leading bit. Any core
choice also selected by the $A$-label could be deselected
in both, making a second overlap. So $r$ is $0,b$, or
$c$. It cannot be zero, since $3m>m+1$. Put
$H=\lambda(P)$. For $r=b$, $H=m+b-c$, so $m$
ones force $H=m-1$ and $c=b+1$, contradicting
disjointness. For $r=c$, $H=m$, and $P$ contains
all columns $0,\ldots,m$ except the midpoint, by
reflection of subset sums. All differences $1,\ldots,m$
occur (for the midpoint difference use $1,1+m/2$).
Hence distinct ternary offsets must differ by more than
$m$. The lower layers cannot fill the midpoint hole
in the highest layer, contradicting occupancy of $[r,G]$.
This completes necessity.

## 5. Constructions: sharpness at every smaller gap

For $1\le g<m$, take $h=m+1$, $k\ge h+m+g$,
$U=D_m(1+2^h)$, $A=U(1+2^k)$, and
$R=U2^{k-g}$. Construct $D_m$ by dyadic binomial
lifts, then $U$ in phase $t-1$, and retain the shift
$k-g$ while doubling to $k$. Adding the undoubled
$U$ gives $A$ as a small step. In the rise the first
overlap occurs at $k$. The shifted upper block of $R$
starts no later than $k+m$, so the carry persists to
$h+k+m-1$. Exactly $h+m=2m+1$ carries occur between
operands with weights $4m,2m$. Thus the deficit is one.

For $g=0$, build $U$ in phase $t-1$ with support the
even grid $0,2,\ldots,4m-2$, using gaps
$2,4,\ldots,2^{t-1}$. Put $H=4m-2$, retain
$R=2^{H-1}U$, and add $U$ as a small step to get
$A$; the supports are disjoint by parity. Then
$A+R=U+2^HU$ has exactly one duplicate column $H$
with empty successor and raises the leading level by one.
This gives a deficit-one rise with the same leading level
on the two operands. Neither construction used another
nonliteral rise before the stated sum.

## 6. Literature and reproducibility

The identity and the general addition-chain framework are
classical: [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf),
[Brauer's Mersenne constructions (1939)](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf),
[Clift's reduced graphs (2011)](https://link.springer.com/article/10.1007/s00607-010-0118-8)
and [Thurber–Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).
[Flammenkamp's work](https://wwwhomes.uni-bielefeld.de/achim/addition_chain.html)
and [Clift's four- and five-small-step catalogs](https://additionchains.com/SmallStepEnumeration.html)
cover fixed phases and can overlap with concrete instances.
They are not cited as evidence that any such instance is new.
[Clift's formal proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md)
concerns proving the global bound via strict violations, rather
than the universal attainable interval for this labelled situation.
A targeted search of the sources above did not identify an
equivalent all-phase gap theorem. This search is not exhaustive;
the full historical catalog-to-witness comparison and external
review are pending.

The [reproduction table](QUARTER_NOTE_AUDIT.md) gives exact
checks and their limits. The mathematical proof above, not
bounded checks or a known global inequality, establishes the
uniform result.
