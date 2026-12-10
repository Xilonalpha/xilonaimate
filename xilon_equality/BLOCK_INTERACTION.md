# Exact interaction law for periodic and full blocks

Let t>=3, M=2^(t-1), D=2^M-1, and let j be a power of
two with 1<=j<=M/2. Write P=D/(1+2^j), and put
H=M-1-j, the leading column of P. Consider the same-phase
anchor A=P+2^b D with b>=H+1, and shift 1<=g<M.
This removes the separation assumption b>=H+g+2 used in
[BLOCK_LAWS.md](BLOCK_LAWS.md): the two blocks of A are
disjoint, but their products can overlap.

**Theorem.** The operation B=A(1+2^g) is a first nondoubling
rise in a legal chain, and its deficit is

    d = C(j,g) + E(U),
    U = floor(P(1+2^g)/2^b),
    E(0) = 0,    E(U) = g-v2(U) for U>0.

Here C(j,g) is the periodic carry formula in BLOCK_LAWS.md
and v2 counts trailing zero bits. In particular 0<=U<=2^g
and the interaction never improves the deficit. It changes
the deficit by zero iff U=0 or U=2^g, and by one iff
U=2^(g-1). This gives exact criteria for d=0 and d=1 across
this entire interacting family.

## Proof

As before, construct P in phase t-2 and D in phase t-1,
then make A by a small, disjoint addition at offset b.
Expand B as L+2^b Q with L=P(1+2^g), Q=D(1+2^g).
The leading column of Q is M+g, so B has at least that
leading column plus b. Since B=A+2^g A<2(2^g A),
it rises by exactly one. This is the first nonliteral rise.

Write L=L0+2^b U with 0<=L0<2^b. Since P<2^b,
L<2^b(1+2^g), hence U<=2^g. The low g columns of Q
are all ones and column g is empty, because
Q=2^(M+g)+D-2^g. Adding a nonzero U<2^g starts one
carry at its first occupied column v2(U) and propagates it to
the hole, using exactly g-v2(U) carries. The incoming carry
at any later column below g propagates regardless of the next
bit of U, since the Q bit is one. When U=2^g its single
one fills the hole and no carry occurs. Thus adding the full
and periodic products costs exactly E(U) additional bits.
Before their interaction, their weights sum to
M+(M-C(j,g)), so the exact formula follows.

## Computing U without constructing P

Put z=b-(M-j)>=0. Then the following expression is exact:

    q = M-j
    delta = 1 + (2^(g-q) if g>=q else 0)
    U = floor((2^j(1+2^g)-delta) / (2^z(1+2^j))).

Substituting P into the definition of U gives the numerator
2^j(1+2^g) minus (1+2^g)/2^q. For an integer denominator,
taking the floor of a quotient is unchanged by flooring
its numerator first. The ceiling of the subtracted fraction
is exactly delta, proving the expression. When j,g,z are
small this computes U even if M is too large to represent
a number with M binary digits.

## Sharp illustration

For j=g=1, C=0 and P*3=D. At the smallest permitted
b=M-1, U=1, so the interaction alone creates deficit one.
At b>=M the interaction disappears and the same construction
saturates. This works for every t>=3. For t=3 the interacting
case is A=125 and B=375, with six and seven ones,
respectively. This low-phase example is illustrative, not
presented as a new endpoint.

The proof refines the classical [carry identity of Thurber](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
inside this specified family. The general classification
of near-extremal chains remains out of scope. Verification
of the arithmetic formulas is reproducible; no claim of
priority is made.

    python3 xilon_equality/block_interaction.py --test | cmp - xilon_equality/block_interaction_regression.json
