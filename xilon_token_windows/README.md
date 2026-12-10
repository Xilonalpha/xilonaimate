# Transport ancestry and binary-window capacity

This checkpoint refines the frozen 1,067-cell frontier of the
[affine packet proof](../xilon_affine_packets/). It keeps the original
source archives intact. The denominator counts the same ancestor
cells as the previous receipt, not the number of smaller leaves
after partition refinement. The conclusions remain restricted to
the 87 registered cases, not the unrestricted nine-small-step problem.

## Joint ancestry and capacity

After the existing exact affine packet reduction, the positive
polynomial is represented by N binary tokens. Every token has an
upper exponent and, when available, a lower exponent. Canonical
carrying partitions the tokens among the final nonzero bits; a
token cannot end up at a lower exponent.

For any cut at binary exponent h, each token with a certified lower
exponent at least h must contribute to a bit in the upper window.
If the endpoint's leading exponent is at most c, that window has
at most c-h+1 positions. Other tokens can also be forced into the
upper window: let M be a lower bound for the mass the upper window
must contain. Give the forced tokens all of their upper-endpoint
mass, and take as many of the remaining largest upper tokens as
needed to make up the deficit. If this requires at least L tokens
in total, the binary weight is bounded by N-L plus the number of
positions in the upper window. Only upper bounds are used in
the mass test, so no independence assumption on the actual shifts
is required.

The required mass is at least the leading-bit threshold when that
bit lies in the window. It is also strictly greater than a proven
lower bound on the whole number minus 2^h, since the total of all
positions below h is strictly less than 2^h. When the arithmetic
uses a fixed common scale, the upper window has integral mass in
that scale; the strict inequality can therefore be rounded up.

## Product margins and exact capacity

The pure suffix is a product of dyadic factors 1+2^(-g_i), so
for the weight argument these factors may be processed in any
order. This is an algebraic identity, not a claim that the
permuted operations preserve the chain chronology. If a partial
product Q omits a suffix product T and the whole product is at
least 4, every upper bound Tmax for T yields Q >= 4/Tmax.
The code derives that lower bound from exact coordinate minima and
rounds it down to a dyadic value. Remaining factors multiply the
computed weight bound by at most two each.

Finally the integer prefix above a cut lies in a certified
interval [A,B]. Its maximum possible popcount is computed exactly.
For a value below B, its first differing bit must replace a 1
of B with 0. Fill all remaining lower positions with ones to
give the highest value with that prefix; it attains the largest
popcount in that prefix class. Check it against A. This gives
the maximum without enumerating the integers of the interval.

No result of Clift is used. See [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
or [Schönhage (1975)](https://doi.org/10.1016/0304-3975(75)90008-0)
for context on small steps and binary weight.

## Replay

First reproduce the previous affine-packet receipt, which
certifies the closed complement of this frontier. The new
verifier checks the exact input archive hashes, reconstructs
each reopened branch from its split path, and replays its
stronger bounds without changing the source ledger.

    python3 xilon_token_windows/layer.py --ledger /path/to/registru.csv --archive xilon_token_windows/search.jsonl.gz > /tmp/ks-token-windows.json
    cmp /tmp/ks-token-windows.json xilon_token_windows/receipt.json
    (cd xilon_token_windows && python3 -m unittest -v)

The sample checks include direct integer sums, exact popcount
maxima on small intervals, and continuation bounds above known
physically realized weights on all 87 cases.

For parallel replay, run the same command with `--fragment --offset`
and `--count` for disjoint consecutive slices of the 87 IDs, then
pass all fragment receipts to `merge.py`. The merger requires
complete coverage and identical archive digests. The optional
`--window-only` switch omits the product-margin inference for
a weaker exploratory replay; it is not the frozen receipt.

The frozen run closes 10 of the 1,067 ancestor cells and leaves
1,057 of that same partition open. There are also individual
checked sub-branches inside ancestors which are still open.
Three registered cases have tighter upper bounds; the smallest
certified upper bound remains 574. No entire registered case
has yet been proved at 512 by this checkpoint.
