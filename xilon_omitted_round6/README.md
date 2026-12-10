# Round six: exact residual certificate replay

The input scope is the **25,990** configurations still open in
[round five](../xilon_omitted_round5/receipt.json). The independently
checked delta is recorded in [receipt.json](receipt.json). No external
result on Knuth–Stolarsky is a premise. The bound at the second rise,
for a head of length $h$, is $2^{h-2}$. It gives the bound 512 after
continuations to eleven retained additions. This does not show that
every shortest chain with nine small steps fits in that inventory.

## Replay

From the repository root:

```sh
R=xilon_omitted_round6
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round6-families.xz
python3 "$R"/receipt6.py /tmp/round6-families.xz
python3 "$R"/test_ratio.py
```

The archive is assembled in canonical key order. The work queue keeps
only a complete certificate and only one representative for every
authenticated colored head. Exact continuation multiplicities come
from the scope, not from search counters.

## Multiplicative ratio constraints

In addition to the prior additive difference bounds, we implemented
an exact verifier for bounds on ratios of positive normalized values.
If $D(a,b)$ upper bounds $U_b/U_a$, ratios compose as
$U_c/U_a\le D(a,b)D(b,c)$. The right-hand side is a new
candidate bound. A cycle product below one is impossible. The
recurrence
$U_v/U_p=1+2^{-g_i}(U_q/U_p)$
induces bounds in both directions. Conversely, bounds on both ratios
give integer bounds on $g_i$ by exact floor logarithms. For $p=q$,
the ratio of the two sources is exactly one.

The C++ producer rounds upper bounds outward on the $2^{-30}$ grid
and the Python verifier uses exact rational path products. At very
large exponents the rounded lower contribution may be zero; no
large exponent is thereby excluded. A new search rule does not
count as an exclusion until the full branch proof is checked.

For context on structural pruning, see
[Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).

To regenerate the producer on a machine with a C++17 compiler and GMP,
run `sh xilon_omitted_round6/build_ratio.sh`. The archive verifier
does not compile or run the producer.
