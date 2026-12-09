# A finite certificate for binary-binomial products through nine effective small steps

Let $v(N)$ be the population count of a positive integer $N$, and let $\lambda(N)=\lfloor\log_2N\rfloor$. For $m\ge0$, let $r_i\ge1$ be integers, $P=\prod_{i=1}^{m}(1+2^{r_i})$, $R=\sum_i r_i$, and $s=m+R-\lambda(P)$. If $0\le s\le9$, then $v(P)\le2^s$.

## Reduction to a finite certificate

Set $D=m-s$. The parameter condition is equivalent to
$2^D\le P/2^R<2^{D+1}$. Since $1\le P/2^R\le(3/2)^m$, no case has $m<s$. For $m\ge22$, $(3/2)^{22}<2^{13}$ and the ratio $(3/2)^m/2^{m-9}$ decreases by a factor $3/4$ per increment of $m$. Therefore $s\le9$ is impossible for $m\ge22$.

Fix $s\in\{0,\ldots,9\}$ and $m\in\{s,\ldots,21\}$. Sort the exponents and write $P_k=\prod_{i\le k}(1+2^{r_i})$ and $R_k=\sum_{i\le k}r_i$. The checker validates a rooted tree of sorted prefixes with three rules:

1. **Weight leaf.** If $v(P_k)2^{m-k}\le2^s$, all completions satisfy the bound. Indeed, $v(a+b)\le v(a)+v(b)$ and multiplication by a power of two preserves $v$.
2. **Normalized-level leaf.** If $P_k/2^{R_k}\ge2^{D+1}$, every completion exceeds the allowed normalized level.
3. **Branch.** Pick an integer $t$ at least as large as the smallest feasible next exponent and check $(P_k/2^{R_k})(1+2^{-t})^{m-k}<2^D$. Every completion whose next exponent is at least $t$ then has normalized product too small. Verify every remaining next exponent individually.

The strict inequality in the third rule is essential. The checker verifies the coverage and all inequalities using exact integers and fractions. The certificate includes all roots for each $s$ and $m$ in the finite range and checks an explicit addition chain attaining equality at $s=9$. No bound on exponent size is assumed. The proof is for the stated product family; it does not classify general optimal addition chains.

## Sharpness

Taking $r_i=2^{i-1}$ for $1\le i\le9$ gives $P=2^{512}-1$ and $s=9$. The checked chain for $9(2^{512}-1)$ gives a second equality example, with 11 operations left after consecutive doublings are removed.

## Reproduce

From this directory, run `python3 verify_binomial.py` (Python 3.10+, no third-party packages). The verifier reads `binomial_certificate.json`; `binomial.py` regenerates it separately.
For the public formulation of this family see [Neill Clift's 2023 question](https://mathoverflow.net/questions/456657/can-the-ideas-of-convex-optimization-be-used-to-prove-a-bound).
