# External Lean proof replay and a star-chain bridge

External source: [Neill Clift's pinned Lean development](https://github.com/NeillClift/open-math-agents/tree/554e0aca60b41334032a737a14f9c8daa82a2a4f/research/knuth-stolarsky/lean)
and the [public unrestricted proof submission](https://github.com/lefttosolve2/open-math-agents/pull/240045).
The pinned version is Lean 4.33.1 with Mathlib
`0df444a360eaa60ab8c11dca51a86af692955474`. This is external
mathematical work; XILONAI does not claim authorship or priority.

## Conditional scope in the current inventory

For a latest-operand reduced graph, every retained addition has
the previous reduced node among its parents. If there are intervening
doublings, any copy of that latest node other than the peak is at
most half of the full peak. Any available older node is strictly
smaller than the undoubled latest node, hence also below half the
peak. Two such summands cannot strictly exceed the peak. With no
intervening doubling, the only copy of the latest reduced value
is itself the peak. Consecutive doublings are already star steps.
It follows that **every realization of a latest-operand reduced
graph is a star chain**.

The 11 retained operations with two rises give exactly nine small
steps; adding the omitted consecutive doublings increases both
length and log level by the same amount. The external
`KS.StarInterval.star_population` theorem therefore yields weight
at most 512 for this class, conditional on validating the external
formal artifact. The unrestricted theorem would give the same
bound for all realizations, without the latest-operand condition.

From the 2,448 open configurations in the pinned
[`4d7626c` ledger](https://github.com/Xilonalpha/xilonaimate/tree/4d7626c13075e8e0f145969efffb9cbcee685c04),
two independent classifiers agree on **2,290** in this star class
and **158** outside it:

```sh
python3 xilon_external_replay/classify.py xilon_commute/registru.csv --ids
node xilon_external_replay/check_scope.mjs xilon_commute/registru.csv xilon_external_replay/star-scope.json
```

This classification does **not** make new ledger exclusions on its own.

## Replay harness

Use the original, pinned project and its exact locked dependency
revision. The files `XilonStarBridge.lean` and `XilonNineBridge.lean`
are small specializations of the external theorems to nine small
steps. First build the original project, then check both bridges
with its `lake env lean`. The external project supports
`lake env leanchecker --fresh StarInterval` and
`lake env leanchecker --fresh KnuthStolarsky` for fresh kernel replay.

The proof authors reported local Lean verification; the linked
pull request's first public check was skipped. Class membership
and theorem replay are separate obligations. Do not mark the
candidate IDs as graph-by-graph XILONAI certificates based on the
submission or this classification alone.
