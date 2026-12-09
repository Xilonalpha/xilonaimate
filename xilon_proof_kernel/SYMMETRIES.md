# Exact symmetries and proof reuse for the reduced inventory

## Scope and literature

This note concerns the XILONAI model obtained by deleting **consecutive peak doublings** from a formal addition chain and recording the operands of the other additions as copies of earlier reduced nodes. It is not a census of all operation classes for nine small steps. It claims **no new graph exclusions**. Group sizes below measure opportunities for shared reasoning, not how many graphs have been ruled out.

Clift's [*Calculating optimal addition chains*, §§3–6 (2011)](https://doi.org/10.1007/s00607-010-0118-8) gives reduced-graph constructions and justified chain rearrangements; see also the [author's paper, §6, Theorem C and Figure 5](https://wwwhomes.uni-bielefeld.de/achim/Calculating%20optimal%20addition%20chains.pdf#page=8) for moving an initial doubling to the end. [Thurber and Clift, *Addition chains, vector chains, and efficient computation* (2021)](https://doi.org/10.1016/j.disc.2020.112200) develop suffix bounds using vector addition chains. Clift's [*The Crouton Algorithm for Optimal Addition Chains*, “Broadening the Search Tree”](https://www.additionchains.com/crouton.pdf#page=3) makes the dependence of a suffix on a small set of earlier values explicit. These are precedents for exact transformations and prefix/suffix reasoning; their reduced-graph definitions and optimality hypotheses must not be silently substituted for this project's ledger model.

## Notation

Write $A_0=1,A_1,\ldots,A_m$ for the reduced node values. There are $D_j$ consecutive doublings immediately after $A_j$, before the next reduced addition. A copy of node $j$ in a later operation has value $2^s A_j$ for an integer $0\leq s\leq D_j$. Write $r_i\in\{0,1\}$ for the increase in leading-bit level in reduced operation $i$, measured from the preceding full-chain peak. Unspecified trailing doublings do not change binary weight.

## 1. Batching by parent skeleton is not proof transfer

The verified [2,450-open checkpoint](https://github.com/Xilonalpha/xilonaimate/tree/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10) contains **1,271 chronological parent skeletons** after erasing the first-rise label and sorting the two operands at each node. Of these skeletons, 676 support more than one open first-rise label; the largest class has nine labels. This is not an unlabeled-graph isomorphism test. The chronological order and repeated operands are retained.

A single affine model can cover a skeleton by adding binary rise selectors, constraining the final reduced step to rise, and using a disjunction over exactly the open first-rise labels. The 1,179 fewer skeletons are **not 1,179 exclusions**. Only a certificate covering the complete disjunction, or the branch of a particular label, can close those colored graphs.

A narrower, exact cross-skeleton reuse rule is available. If an affine-region certificate proves a bad normalization or chronological sign at step $j$, and every expression and condition of that certificate is expressed in prefix-local variables, it transfers to graphs with the same parent prefix and rise bits through $j$. Copy choices or ordering constraints on a later suffix are not part of this transfer; any extra condition used by the original certificate must be checked explicitly. Matching a prefix does **not** make a terminal-weight blocker reusable. In the 2,450-open checkpoint, the largest shared colored prefix at depths 5, 6, 7 and 8 has 900, 577, 322 and 138 members, respectively. These counts do not imply that any complete prefix region or graph is excluded.

## 2. Initial root-copy gauge

**Lemma.** For a nonempty reduced graph, in a search invariant under scaling the target by a power of two, it suffices to consider realizations in which the minimum selected copy shift on edges from node 0 is zero. It does **not** suffice to impose $D_0=0$.

**Proof.** Let $t$ be the minimum shift of any selected copy of $A_0$. There is at least one such edge, and every such shift is bounded by $D_0$. Replace $D_0$ by $D_0-t$ and subtract $t$ from every selected root-copy shift; leave all later doubling-run lengths and copy shifts unchanged. The new root copies are available and have the old values divided by $2^t$. Induction on the reduced additions gives the same scaling for every nonroot reduced value, copy and preceding peak. Strict order, leading-level differences, reduced rise bits and the terminal Hamming weight are preserved. No new consecutive doubling can appear among the reduced operations, since equality of either operand to the immediately preceding peak is preserved. The inverse adds $t$ to $D_0$ and all selected root-copy shifts. If the original target rather than its Hamming weight must be preserved, append $t$ trailing doublings; the full length and its small-step count then agree with the original. This is the copy-variable form of the initial-doubling rearrangement discussed by Clift.

In the integer solver, impose one disjunction asserting $s_e=0$ for at least one root edge $e$.

## 3. Guarded sorting of pure runs

Call two consecutive reduced operations $i-1,i$ **pure** here when they use, respectively, two copies of $A_{i-2}$ and two copies of $A_{i-1}$. Assume $r_{i-1}=r_i=0$. A pure operation with run length $D$ and two copies at gap $g$ multiplies the source by
$$
  2^D(1+2^{-g}),\qquad 1\leq g\leq D.
$$
Indeed, its larger copy must be the full-chain peak: if both were below it, each would be at most half the peak. The smaller copy then has shift $D-g$.

Suppose the intermediate source $A_{i-1}$ is not used after step $i$. Let $C_i$ be the selected shifts of all copies of the start source $A_{i-2}$ used after step $i$; $C_i$ may be empty. Swap the pairs
$$
 (D_{i-2},g_{i-1})\quad\text{and}\quad(D_{i-1},g_i)
$$
whenever all $s\in C_i$ are at most the old $D_{i-1}$, which becomes the new run length on the unchanged start source. This guard ensures that all requested later copies of $A_{i-2}$ still exist. Nothing later reads the changed intermediate source. The product and the number of doublings in the two-step block are unchanged. More explicitly, after removing each pair's doubling contribution, each normalized multiplier exceeds one; the unchanged endpoint is below the next power of two, so the new intermediate point stays below that level and both reduced operations remain small. The endpoint and all downstream values remain unchanged.

Consequently, a lexicographically minimal gap vector among realizations of the same colored graph with the same terminal weight satisfies the following clause at every eligible position:
$$
  g_{i-1}\leq g_i
  \quad\lor\quad
  \bigvee_{s\in C_i} s>D_{i-1}.
$$
For $C_i=\varnothing$ this is the usual exact sorting rule. In a geometry-plus-exponent solver one may use the full guarded linear disjunction. An incomplete guard is not a license to sort: in particular, ignoring a later reference could remove a valid realization. The root-copy gauge and this condition can be imposed together: take a minimal gap vector first and apply the gauge, which leaves that vector unchanged.

At the 2,450-open checkpoint there are **7,323** adjacent pairs satisfying the empty-guard condition, in 2,429 graphs. There are **945** additional candidate pairs with later uses of the start source, one in each of 945 graphs; three of those graphs have no empty-guard pair. Counts are of syntactically eligible pairs. They do not establish that the guard holds in every realization or that the new constraint yields exclusions.

### Rise relocation is only a restricted transfer

In a contiguous isolated pure run with exactly one reduced rise, and with no later uses of any source before the endpoint other than its respective immediate operation, the pairs can be reordered without changing their product or downstream values. A descending order of normalized multipliers maximizes the partial product at every position and moves the unique crossing no later; an ascending order moves it no earlier. The total log increment of the normalized factors is unchanged. This relates original graphs to particular **sorted representatives**, possibly with changed rise labels. It does not show two different labels have the same valid realizations, nor imply that a rise must leave its original position. To avoid moving the final rise itself outside this inventory's convention, only runs before the final reduced step are counted here: **153** colored open cases have their first rise in such a run of length at least two.

## Reproduce the counts

Rebuild the registry at the linked checkpoint according to its [reproduction guide](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/REPRODUCE.md), then run from the repository root:

```sh
python3 - xilon_fraction_state/registru.csv <<'PY'
import collections, csv, json, sys

skeletons = collections.Counter()
prefixes = {j: collections.Counter() for j in (5, 6, 7, 8)}
count = collections.Counter()
with open(sys.argv[1], newline="") as src:
    for row in csv.DictReader(src):
        if row["statut"] == "EXCLUS":
            continue
        raw, color = row["id"].rsplit(":", 1)
        E = tuple(tuple(sorted(pair)) for pair in json.loads(raw))
        b, m = int(color) + 1, len(E)
        skeletons[E] += 1
        for j, hist in prefixes.items():
            hist[E[:j], b if b <= j else 0] += 1
        last = {a: i for i, pair in enumerate(E, 1) for a in pair}
        isolated = [
            i for i in range(1, m)
            if E[i-1] == (i-1, i-1) and last[i-1] == i
        ]
        count["rise in isolated run"] += (
            b in isolated and (b-1 in isolated or b+1 in isolated)
        )
        strict = guarded = 0
        for i in range(2, m + 1):
            if {i-1, i} & {b, m}:
                continue
            if E[i-2] != (i-2, i-2) or E[i-1] != (i-1, i-1):
                continue
            if last[i-1] != i:
                continue
            if last[i-2] == i-1:
                strict += 1
            else:
                guarded += 1
        count["empty-guard pairs"] += strict
        count["empty-guard graphs"] += strict > 0
        count["nonempty-guard pairs"] += guarded
        count["nonempty-guard graphs"] += guarded > 0
        count["nonempty-guard graphs without empty-guard pair"] += bool(
            guarded and not strict
        )
print("open", sum(skeletons.values()), "skeletons", len(skeletons),
      "multiple colors", sum(v > 1 for v in skeletons.values()))
for j, hist in prefixes.items():
    print(j, "prefixes", len(hist), "largest cohort", max(hist.values()))
print(dict(count))
PY
```
