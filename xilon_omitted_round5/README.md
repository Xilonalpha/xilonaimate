# Exact differences of normalized intermediate values

This continuation authenticates the **26,950** omitted configurations
from [round four](../xilon_omitted_round4/receipt.json). Results are in
[the independently replayed receipt](receipt.json). The active and
historical registers are not modified. The proof uses no external
Knuth–Stolarsky result as a premise.

Let $U_v$ be the value of vertex $v$ after removing the running
doubling factor. A retained addition satisfies
$U_v-U_p=2^{-g_i}U_q$. For any certified interval on $U_q$ and
any gap box $g_i\in[\ell_i,h_i]$, this gives two inequalities on
the *same difference* $U_v-U_p$. We round the lower side down
and the upper side up, in units of $2^{-40}$. For unbounded
$h_i$, the lower-side contribution is simply zero.

A directed edge $a\to b$ with weight $c$ represents
$U_b-U_a\le c$ in the grid units. We also include the binades
with respect to a zero vertex and the chronological inequalities
$U_{v-1}\le U_v$. Path addition preserves validity even when
the expressions share a source. A negative cycle is a contradiction.
A shortest path gives refined lower or upper bounds on $U_v-U_p$;
these are converted back to integer gap bounds using the exact
floor of the base-two logarithm of a positive rational. All
rounding is outward, and large exponents are never discarded.
The producer uses Floyd–Warshall and the independent checker uses
Bellman–Ford on its own edge list. All other proof nodes are
checked by the frozen predecessor kernel.

For context on structural pruning and reduced chains, see
[Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).
The difference argument above follows directly from the XILONAI
recurrence. It is not a reduction to eleven retained operations.

## Replay

From the repository root:

```sh
R=xilon_omitted_round5
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round5-families.xz
python3 "$R"/receipt5.py /tmp/round5-families.xz
python3 "$R"/test_transport_dbm.py
```

The exact residual input is bundled and checked against the pinned
round-four receipt. To reconstruct it instead from the previous
archives run `python3 "$R"/scope5.py`. Each proof bounds a head at
its second rise, with threshold $2^{h-2}$ for a head of length
$h$; the bound propagates to 512 at eleven retained operations.
Exact continuation multiplicities are taken from the authenticated
scope, and a head appearing in several search shards is counted once.
