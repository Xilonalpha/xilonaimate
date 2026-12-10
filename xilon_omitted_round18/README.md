# Round eighteen: wider covers and terminal prefix experiments

The input scope is the **11,278** open configurations in the pinned
[round seventeen receipt](../xilon_omitted_round17/receipt.json).
This batch includes the wider finite cover search (up to ten branches at
each application). Every accepted result has a complete independent
exact replay and is counted once. None relies on an external solution
to Knuth–Stolarsky.

## Sort a terminal run to move the second rise earlier

Sort the isolated terminal pure factors (1+2^{-g}) in descending
order and move the physical doubling/copy choices with them. The
endpoint is unchanged and every intermediate partial product is
maximized among subsets of its size. Each crossing in the terminal run
can therefore move earlier or stay at its original index. A first rise
at or before the start is unchanged. The verifier checks all pairs of
positions allowed by these conditions, even when they are not attainable.

For a new second rise at position (r), certify the prefix stopping at
(r). The sorted part of that prefix inherits (g_ileq g_{i+1}) and
its optional narrowed proof is accepted only in the matching context.
As in [round sixteen](../xilon_omitted_round16/README.md), the first-rise
bound covers all previously available operands. Each remaining addition
can at most double the common bound (2^{r-2}), yielding (2^{n-2})
at the unchanged endpoint.

## Common-minor translations

Let an isolated run of latest-major additions repeatedly use the same
older minor block (q). In normalized coordinates each step adds
(2^{-g_i}U_q). The physical copy windows for its gaps are integer
intervals of equal width, with nondecreasing left and right endpoints:
each intervening literal doubling shifts both limits by the same
amount. If two adjacent gaps are inverted, exchanging them still
leaves each gap in its copy window. The literal-doubling history is
unchanged. Thus the gaps can be sorted in ascending order, maximizing
the normalized partial sums and leaving the run endpoint unchanged.
Later operations must not read changed inside vertices. Shortened
prefixes are checked if the second rise moved. An independent pure
terminal order can be combined only on disjoint operations.

## Separated factor insertion (experimental search)

At an isolated cut, insert a retained addition multiplying its entry by
(1+2^K); all later operations read only the entry or its descendants,
so the entire suffix scales by the same factor. Choose (K) larger
than the binary length of the original endpoint. Each scaled value is
then two disjoint copies; its leading level increases by exactly (K).
The insertion itself is one small step, all existing rise positions
are unchanged apart from indexing, and the endpoint binary weight is
exactly doubled. A certificate for the larger embedded head would
therefore imply the shorter bound. The search is experimental: lack of
a source certificate is not an exclusion. For comparison with the
classical product method see [Brauer (1939)](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf).

## Resume exact unfinished branches

For the inherited split trees, recover each unfinished exponent box by
replaying the complete existing tree. Run the producer only on those
boxes. The new leaves are grafted under their original certified split
paths. Replaying the whole result from the root must close every box;
a smaller number of pending boxes alone is not counted.

## Replay

```sh
R=xilon_omitted_round18
mkdir -p "$R/work"
cat "$R"/certificates/verified-proof-pool.xz.part-* > /tmp/round18-pool.xz
python3 "$R"/proof_pool18.py expand /tmp/round18-pool.xz /tmp/round18-families.xz
python3 "$R"/replay18.py /tmp/replay18.xz /tmp/round18-families.xz
cmp /tmp/replay18.xz /tmp/round18-families.xz
python3 "$R"/remaining18.py /tmp/round18-families.xz
python3 "$R"/test_early18.py
python3 "$R"/test_new18.py
```

The eleven-operation inventory is not the independent proof for all
shortest chains with nine small steps. Coverage beyond eleven remains open.
