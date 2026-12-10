# Round thirteen: transferring certificates between equivalent graphs

The input scope is the **19,875** still-open configurations from
[round twelve](../xilon_omitted_round12/receipt.json).
[The new receipt](receipt.json) counts only complete, separately
replayed certificates and the exact physical continuation
multiplicities. No external solution is a premise.

## Exchange single-input modules

Take adjacent modules occupying retained indices $[a,b)$ and
$[b,c)$. All parents in the first module are at least $a$ and all
parents in the second are at least $b$. Each module therefore starts
from a single integer and, for fixed legal doubling and copy choices,
multiplies that integer by an integer factor. Exchanging the modules
also exchanges their doubling and copy-gap vectors and relabels the
internal parent indices. The two factors commute. Each internal
chronological inequality remains true after scaling by the new
positive input.

Require that the whole segment lies inside one normalized binade
and no later operation reads any source from $a$ through $c-1$.
The unchanged normalized endpoints and strict increase keep all
internal phases unchanged. The literal doubling count and value
at endpoint $c$ are unchanged, and no outside operand uses a
modified copy. Thus the original chain and transformed chain have
the same physical outcome, relevant rise positions, and number
of retained operations. We use both an explicitly recognized
binomial/trinomial pair and a broader short-module transform.

Each transfer record contains the original target head, a finite
list of legal exchanges, and a complete proof for the resulting
head. The new verifier validates the exchange path, then replays
the source proof on the transformed graph. A source proof can
close multiple distinct heads, but each target is counted once.
A failed or unfinished search is never a certificate.

## Priority queue

The queue ranks open prefixes by the number of original configurations
they govern. For each prefix it persists the exact split tree
and reuses already checked subtrees on later passes. It independently
recovers each pending box. Only complete records enter the final
proof package.

## Replay

From the repository root:

```sh
R=xilon_omitted_round13
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round13-families.xz
python3 "$R"/receipt13.py /tmp/round13-families.xz
python3 "$R"/remaining13.py /tmp/round13-families.xz > /tmp/remaining13.jsonl
python3 "$R"/test_cross_modules.py
```
