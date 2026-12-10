# Exact deficit laws for two block families

Write t>=3 for the phase, M=2^(t-1), D=2^M-1. Let B be
the first nondoubling rise, obtained from two shifts of the same
odd anchor A, with separation 1<=g<M. The local deficit is
2M-weight(B). These are exact laws for the two specified input
families, not an assertion that all anchors have these forms.

## 1. Two full blocks

For A=D(1+2^h), h>=M, the deficit is

    d = h-M     if M<h<=M+g,
        0       otherwise.

In fact D(1+2^g)=2^(M+g)+(D-2^g). Its support is one top
bit x=M+g and a low interval [0,M-1] with a single hole at g.
In B, take two copies of that support separated by h. Their
low intervals are disjoint, and the top bit of the upper copy
is strictly above all other occupied columns. The only possible
overlap is between x and the shifted low interval. At h=M
this is the hole; for h>M it occurs precisely when h<=M+g.
A carry started at x then moves through the occupied interval
and stops at the shifted hole h+g. That accounts for exactly
h-M carries and hence the stated deficit. The next leading
level is reached in every case. The dyadic chain builds D in
phase t-1; adding its h-shift is small and builds A in phase t.

For each fixed t,g, the construction realizes every deficit
from zero through g. It also classifies all anchors in the
range g>=M/2+2 **if** their pre-rise deficit is strictly less
than M/2: [prefix rigidity](PROOFS.md) gives a distinct-factor
pure product (a repeated gap would cost M/2), and
[leading-run rigidity](HALF_SHIFT.md) forces every sorted gap
but the last to be dyadic, because a rise needs g leading ones.

## 2. A separated three-quarter prefix

Let j be a power of two in [1,M/2], let P=D/(1+2^j), and put
H=M-1-j, the leading column of P. Take A=P+2^b D with
b>=H+g+2. The deficit is the following exact arithmetic function:

    K = M/(2j),    g = 2j q + r,    0<=r<2j,

    d = j max(0,K-q)        if r<j,
        0                   if r=j,
        j max(0,K-q-1)      if r>j.

Indeed the low product P(1+2^g) ends below column b, so the
upper product 2^b D(1+2^g) contributes its fixed M ones
independently. Thus d counts the carries in P+2^g P.
The support of P consists of K blocks of j ones followed by
j empty positions. For r<j, the shifted block starts at
residue r in each of the K-q common periods. The carry starts
there and lasts exactly j columns, ending before the next
period. For r>j, the shifted block wraps into the next
period. In each of the K-q-1 common next periods its
wrapped portion starts the carry at residue zero; the original
block keeps the carry going for exactly j columns. For r=j
the supports are disjoint. The finite end periods without an
overlap generate no carry.

To realize A, first build P as the dyadic product with gap j
omitted; retain it, then use gap j to reach D at phase t-1.
Double D b times and add P, a small step by the separation.
A has exactly 3M/2 ones. Now apply the same-phase lift of
gap g; the isolated upper block produces the required rise.
Therefore these are explicit witnesses even when b is arbitrarily
large.

In particular, for j=1 and g=M-2 the deficit is exactly one
for every t>=3, despite starting at three quarters of the
weight bound. The case g=M-1 gives equality for every omitted
dyadic gap in the separated regime, in agreement with
[BELOW_HALF.md](BELOW_HALF.md).

## Scope and reproducibility

These formulas compute the entire deficit, not just zero and one,
without enumerating the exponents. The bounds on h and b are
hypotheses; in particular this does not classify interacting blocks
or all legal prefixes. The carry identity is classical:
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
The dyadic factorization is classical in
[Brauer's addition-chain work](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf).
No priority claim is made for the formulas.

    python3 xilon_equality/block_laws.py --test | cmp - xilon_equality/block_law_regression.json
