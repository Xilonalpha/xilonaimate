# A sorted pure suffix: proof for one complete registered case

This certificate addresses the graph

    [[0,0],[1,0],[1,1],[3,2],[4,3],[5,5],[6,6],[7,7],[8,8],[9,9],[10,10]]:3

with first normalized rise at reduced vertex 4 and its second
original rise at vertex 11. It does not settle all eleven-operation
chains and does not change any original registry file. Compare the
small-step terminology in [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and the reduced-graph setting in [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).
No external Knuth–Stolarsky result is used.

## Why sorting the suffix covers the original case

After the first five reduced operations, all six remaining
normalized updates multiply by a pure binomial (1+2^(-g_i)).
The copy inequalities make each such gap independent of the
other suffix gaps and positive; the constraints on the core
and its first rise are left unchanged. Sorting these six gaps
preserves the final normalized number by commutativity. It is
not required to preserve the original location of the second
rise. Before this suffix begins, the normalized value is below
4 because the original chain has its second rise at 11.

In the sorted product there is a first prefix k with value at
least 4, where k=6,...,11. At that prefix the previous value
is below 4. The certificates prove Hamming weight at most
2^(k-2) for each k. Multiplying by the 11-k omitted binomials
increases weight by at most 2^(11-k), by shift invariance and
subadditivity. Thus **the original weight is at most 512**.

For k=6,...,10, `early.jsonl.gz` gives complete independent
integer box proofs. Each split covers both complementary
integer intervals. Signed dyadic evaluations certify phase
cuts; geometric row cuts, coefficient packing and transport
bounds certify the remaining leaves.

For k=11, the sorted representative has the original prescribed
phase again. Use the already verified
[terminal-rise cover](../xilon_token_windows/). A previously
certified exchange class does not mix a core gap with a tail
gap (checked by replay), so its core coordinates can be
canonicalized without disturbing the sorted tail. Every
unresolved slice of that cover is then intersected with the
full sorted-tail inequalities and certified in
`terminal.jsonl.gz` and `terminal-gmp.jsonl.gz`.

## Several obligatory leading bits, not just one

Write W for the normalized penultimate value, and t for the
last pure gap. The phase requires W<4<=W(1+2^(-t)).
If t>=L, then W>4-2^(2-L). For any integer c from 1 to L,
the c leading binary bits of W therefore have the exact total
mass 4-2^(2-c). Their ancestry partitions the original
coefficient-packed power-of-two tokens. If even the largest m
upper-endpoint tokens cannot supply this total, at least m+1
tokens are spent on these c bits. This bounds W's weight by
the number of remaining tokens plus c. The implementation uses
a finite subset c<=16 of these valid inferences, not a cutoff
on the exponent domain.

`head.cpp` uses GMP to produce the compact proof trees.
`check_head.py` checks the cuts by comparing the first omitted
integer against each exact phase inequality and redoes the
token census with Python integers. The producer's decisions
and node budget are not trusted. An unfinished run cannot be
promoted to a proof.

## Reproduce

First reproduce the earlier terminal-rise receipts through
`xilon_token_windows` as documented in that folder. Then,
from the repository root with the original registry CSV:

    D=xilon_sorted_rises
    python3 $D/check_head.py --ledger /path/to/registru.csv --offset 0 --count 1 --archive $D/early.jsonl.gz > /tmp/ks-early-check.json
    python3 $D/reuse.py --ledger /path/to/registru.csv --offset 0 --count 1 --archive $D/terminal.jsonl.gz --gmp-extra $D/terminal-gmp.jsonl.gz > /tmp/ks-terminal-check.json
    python3 $D/case_receipt.py --ledger /path/to/registru.csv --early-check /tmp/ks-early-check.json --terminal-check /tmp/ks-terminal-check.json --early-proof $D/early.jsonl.gz --terminal-proof $D/terminal.jsonl.gz --terminal-gmp-proof $D/terminal-gmp.jsonl.gz > /tmp/ks-sorted-case.json
    cmp /tmp/ks-sorted-case.json $D/receipt.json

The replay needs Python only. To build the optional producer:

    g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o /tmp/xilon-sorted-head

This checkpoint is scoped to the exact registered class above
and makes no claim of worldwide priority or comparison of
originality with an external proof.
