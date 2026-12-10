# Round sixteen: second-rise relocation and terminal factor order

Input: **15,343** configurations still open in the independently verified
[round fifteen ledger](../xilon_omitted_round15/receipt.json). The exact
[receipt](receipt.json) counts only original inventory keys with complete
certificates. No external solution is assumed.

## A terminal exchange may move the second rise

The two adjacent terminal modules read only their own entry and their
internal vertices. For fixed physical copy and literal-doubling choices,
a module multiplies its entry by a positive dyadic factor times a
power of two. Exchange the modules and their copy/doubling choices.
This preserves chronological validity inside each module by positive
scaling, preserves the total number of literal doublings, and leaves
the endpoint unchanged.

The transformed prefix through the start of the exchange is unchanged,
and the terminal normalized level is unchanged. Every pair of rise
positions consistent with that fixed initial segment is checked. If
the second rise now occurs at operation (r), use the exact certificate
of the transformed prefix of length (r), with weight bound (2^{r-2}).
Before (r) every earlier weight has that same bound, by the already
established first-rise result and the formal weights before that rise.
See the independent [first-rise catalogue argument](../xilon_exhaustivity_live/README.md#three-independently-checked-pruning-rules).
Each remaining retained addition can at most double the common bound;
literal doublings preserve weight. Thus at length (n) the bound is
(2^{n-r}2^{r-2}=2^{n-2}), for the same endpoint as the original head.
There is no need to change outside operations in the original chain.

The generator enumerates the possible shorter proofs. The replayer
independently relabels the swapped parent indices and recomputes
the Cartesian coverage condition. Missing, mismatched and partial
branches are not accepted. Identical proof records are replayed once
by byte equality, but coverage is checked for each original family.

## Sort the normalized multipliers at the end

If the first rise has already happened and the remaining terminal run
consists only of pure additions, sort its positive factors
(1+2^{-g}) in ascending order, moving each factor's physical doubling
choices along with it. The product at the end does not change. At each
intermediate index the sorted product of its first factors is minimal
among all subsets of that size, so it is no larger than the original
partial product. The second rise therefore still occurs at the last
operation, and the first rise is unchanged. The exact verifier adds
(g_{i+1}leq g_i) only in this terminal run. The new inequalities
describe a representative of every original realization, not a
restriction on the input domain.

The terminal order can be combined with interior binomial/trinomial
canonicalization only when the changed operations are disjoint.

Auxiliary leaves can also be certified by the already proved structural
order, phase, and mandatory-carry bounds. Producer timeouts are not used
as mathematical evidence. For background only, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift's enumeration notes](https://additionchains.com/SmallStepEnumeration.html).

## Replay

From the repository root:

```sh
R=xilon_omitted_round16
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round16-families.xz
python3 "$R"/replay16.py /tmp/replay16.xz /tmp/round16-families.xz
cmp /tmp/replay16.xz /tmp/round16-families.xz
python3 "$R"/remaining16.py /tmp/round16-families.xz
python3 "$R"/test_terminal.py
```

This closes no claim about coverage beyond eleven retained operations.
