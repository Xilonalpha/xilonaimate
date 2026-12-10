# Structural starting point

## Quantities and scope

For a strictly increasing addition chain $a_0=1,\ldots,a_r=n$,
write $w(a)$ for binary Hamming weight,
$\lambda(a)=\lfloor\log_2 a\rfloor$, and $s_i=i-\lambda(a_i)$.
A small addition keeps the leading binary level unchanged; a big
addition increases it by one. Let $s=s_r$,
$D_i=2^{s_i}-w(a_i)$, and $D=D_r$.
Write $f$ for the number of additions other than immediate doubling
of the current element. The case $f=s$ means every big step is a
literal doubling. The sharp weight condition $w(n)=2^s$ is stricter
than equality in the rounded logarithmic lower bound: for $s\ge1$,
the latter corresponds to $2^{s-1}<w(n)\le2^s$ for a shortest chain.

These notes work with specified chains and predecessor pairs. They
do not assume that every chain is star, every vertex is live, or
every equality chain has $f=s$.

## A weighted deficit identity for arbitrary chains

If a small addition $v$ with $s_v=t$ has parents $p,q$, set

$$ L_v=(2^{t-1}-2^{s_p})+(2^{t-1}-2^{s_q})\ge0. $$

Let $C_v$ be the number of outgoing binary carries in that addition.
Each carry decreases the count of ones by one, so
$D_v=D_p+D_q+L_v+C_v$. The exact carry identity appears in
[Thurber (1973), Lemma 1](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
An immediate doubling leaves $D$ unchanged.

Starting at the endpoint, expand each small vertex to its two parents,
follow literal doubles as single links, and stop at 1 or a big
nonliteral vertex. Let $\mu_v$ count occurrences of vertex $v$ in this
backward expansion; both occurrences count when small-step parents
coincide. Substitution of the exact identities gives

$$
D=\sum_{\text{live small }v}\mu_v(L_v+C_v)
 +\sum_{\text{cut }u}\mu_u D_u.
$$

No universal inequality is used in this identity. If the cut deficits
are nonnegative (checked directly for a concrete witness, or by the
general inequality applied to the prefixes), equality requires all
live small vertices to be carry-free with both parents in phase
$t-1$, and every live cut vertex to saturate. Conversely those
conditions imply equality. For $D=1$ and nonnegative cut deficits,
exactly one charge of size one appears, at multiplicity one:
one live carry, one stale-parent charge (possible only at small phase
$t=2$, with one parent in phase zero), or one deficit-one cut vertex.
This is a decomposition, not a classification of the cut vertices.
Clift's [proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md)
also describes path multiplicities across cuts; path counting itself
is not a novelty claim.

### Borrow-gap bound at a live nonliteral rise

For a live cut vertex $v$ with parents $p,q$, put
$b=\lambda(a_v)-\min(\lambda(a_p),\lambda(a_q))$. The carry into
the new leading column must propagate from the smaller leading
column or below, so $C_v\ge b$. Indeed above the smaller top bit
one operand contributes no ones, so outgoing carry requires incoming
carry at every intervening column. With nonnegative cut deficits
the identity gives $D_v\le\lfloor D/\mu_v\rfloor$. Using
$C_v=w(a_p)+w(a_q)-w(a_v)$ gives

$$
 b+D_p+D_q
 \le 2^{s_p}+2^{s_q}-2^{s_v}+\lfloor D/\mu_v\rfloor .
$$

In particular, at equality and with nonnegative parent deficits,
$b\le 2^{\min(s_p,s_q)}$. Also a saturating nonliteral rise must
have a parent with the same small-step count as the result; otherwise
the two parent budgets sum to at most $2^{s_v}$, yet at least one
carry is required. The exact replayer checks these ingredients on
concrete cut witnesses. This gives a search restriction, not a
description of all possible rises.

## Sharp rigidity in the $f=s$ subfamily

If $f=s$, consecutive literal doublings within each small-step phase
do not change weight. The maximum weight among all available values
after $k$ small steps is at most $2^k$, by subadditivity.

Suppose at small step $k\ge2$ one parent predates phase $k-1$.
Then its weight is at most $2^{k-2}$, and the other parent's is at most
$2^{k-1}$. The running maximum after that step is at most
$3\,2^{k-2}$, including all old vertices. Each later small addition
can at most double the maximum. Thus $w(n)\le3\,2^{s-2}$.

Consequently if $s\ge2$ and $D<2^{s-2}$, **every** small step uses
two shifts of the same previous phase base. Up to an overall power of
two the endpoint is a product $\prod_i(1+2^{g_i})$ with $g_i>0$.
There are no equal-shift additions in such a factor: an equal pair
would give a doubling, which either was already attained or is a big
step. The parent shifts have the same weight. In chronological factor
order,

$$ D=\sum_{i=1}^{s}2^{s-i}C_i. $$

Thus for $D>0$ no carry is possible with more than
$\lfloor\log_2 D\rfloor$ remaining small additions. At $D=0$ the
product is carry-free, equivalently all subset sums of the gaps are
distinct. Conversely distinct subset sums make the normalized product
$\prod_i(1+2^{-g_i})<2$: its largest exponent is 0 and all lower
monomials are distinct. All earlier normalized partial products are
also below 2. Hence the usual factor construction realizes exactly
$s$ small steps. The cases $s=0,1$ in this subfamily are immediate.

The three-quarters threshold is sharp, without a shortestness
assumption: $1,2,4,5,7$ has $s=f=2$, one stale parent and weight 3.
Appending separated binary-copy factors multiplies the weight by two
at each new small step. For each such factor choose its shift larger
than the binary length of the current endpoint so it adds a disjoint
copy without a nonliteral leading-level rise.

## A complete deficit-one criterion in this subfamily

In the pure product, a pair of equal subset sums whose subsets differ
on $h$ indices after cancelling common indices yields $2^{s-h}$
disjoint **occurrence pairs**: freely select a common subset of all
other indices. The pairs may land at the same exponent, but their
occurrence labels never repeat. Each pair forces an outgoing carry
among the initial columns, since the total carry count is at least
the sum of half the initial multiplicities rounded down. Thus
$D\ge2^{s-h}$.

For $D>0$ any colliding pair has Hamming distance at least
$s-\lfloor\log_2 D\rfloor$ in the subset incidence cube. If
$s>3\lfloor\log_2 D\rfloor$, three subsets at one exponent are
impossible: the sum of their three pairwise distances is at most
$2s$, but would exceed $2s$ under this lower bound. This is a
uniform structural sieve for fixed deficit, not an enumeration.

For $D=1$, every colliding pair must therefore be complementary.
Any collision is at the midpoint $b=\frac12\sum_i g_i$; there can be
at most two subsets there because a subset has a unique complement.
The deficit is exactly one **if and only if** that unique
complementary collision exists and $b+1$ is not a subset sum.
There is then one carry at $b$, stopping at $b+1$. If that neighbor
is occupied, the carry continues and the deficit is larger. This
criterion also ensures the normalized product is below 2: the top
monomial at $\sum_i g_i$ is not involved in that lone carry.
The factor construction therefore gives exactly $s$ small steps.
For $s\ge3$, $D=1<2^{s-2}$ forces the factor structure in $f=s$,
so this is a full criterion **in that structural subfamily**.

As a constructive check, take gaps $2,4,\ldots,2^{s-1}$ and final
gap $2^s-2$. The first subset sums are all even from 0 to $2^s-2$.
The two shifted sets meet only at $2^s-2$, with the next odd position
empty. This gives defect one for every $s\ge2$. It is a control
family, not a novelty claim.

## What survives in unrestricted chains

After the last big nonliteral step, let the exact maximum previously
available weight be $M$, and let $m$ small steps follow. The same
running-maximum argument shows that **if** $w(n)>3\,2^{m-2}M$
for $m\ge2$, all but possibly the first of these small steps use
two shifts of the latest phase base. This form is independent of
any global inequality. If $M\le2^{s-m}$, it applies whenever the
global deficit is below the quarter threshold. The hypothesis on
$M$ can be checked for each concrete chain; the universal
inequality only supplies the analogous universal corollary.

The unrestricted frontier is the nonliteral-big cuts, not the last
few carry-free factors. There is no general monotonicity of prefix
deficit: the chain $1,2,3,5,8,13,26,39$ has deficits
$0,0,0,0,1,1,1,0$. Also $1,2,3,6,12,15,24,39$ saturates and its
step to 24 cannot be star: $24-15=9$ never occurred.

The known four-one equality example 23 is prime, so a global
binomial-product classification is false already at two small steps.
This obstruction persists for any number $s\ge2$ of small steps:
start with the equality witness for 23 and append separated factors
as above. The resulting odd endpoint remains divisible by 23 and
saturates. Since 2 has order 11 modulo 23, no factor $1+2^g$ is
divisible by 23, so the endpoint cannot be a pure binomial product.
This is an elementary guardrail, not a priority claim.

### Deficit one outside all pure binomial products, for every $s\ge3$

There is a concrete family with one nonliteral big step. Use anchor
39 via $1,2,4,8,12,13,26,39$. It has two small steps and weight
four; its bit support is $S=\{0,1,2,5\}$. Let $m=s-2\ge1$.
For the first $m-1$ appended factors use gaps
$16,32,\ldots,16\cdot2^{m-2}$ (empty if $m=1$); their sum is
$L=16(2^{m-1}-1)$. For the last factor take gap $L+3$.

The intermediate subset sums are the grid $0,16,\ldots,L$; the
full set is this grid together with its translate by $L+3$.
The only pair of distinct grid points in the union at distance
at most 5 is $L,L+3$. The only pair of anchor bits at distance 3
is $2,5$. Thus the labelled binary terms have exactly one collision,
at $L+5$. Position $L+6$ is empty: the first grid's terms have
ended, and the first translated copy contributes precisely at
$L+3,L+4,L+5,L+8$. The one carry therefore stops below the top
term $2L+8$. All appended operations are small: the preceding
ones add disjoint copies; at the last one the leading binary bit
is still the expected sum of the preceding leading bit and its
literal doubling shift. The endpoint has $4\cdot 2^m-1=2^s-1$
ones. For $m=1$ this gives 351.

The endpoint is divisible by 13 but not by 5. The order of 2 modulo
13 is 12, so any binomial $1+2^g$ divisible by 13 must have
$g\equiv6\pmod {12}$ and consequently be divisible by 5.
None of the appended gaps is $2\bmod4$, and 39 is not divisible
by 5. Thus the odd endpoint is not a product of binary binomials,
even without fixing the number of factors. The exact replay checks
the construction; this proof holds for all $m\ge1$, not just the
sample parameters. By the known global inequality these witnesses
are shortest, since $2^s-1>2^{s-1}$. That optimality corollary is
separate from the independent construction and digit-count proof.
Priority for this family has not been established.

**Next mathematical target.** Classify possible saturated or
deficit-one cut histories when the live graph has at most one
nonliteral big step, uniformly in $s$. Use the borrow-gap bound,
weighted deficit accounting and explicit counterexamples as guards;
then ask what survives with multiple such cuts. The unrestricted
classification is not settled by these initial results.
