# Round eleven: canonical ordering of isolated factors

The input scope is the **21,063** unresolved configurations from
[round ten](../xilon_omitted_round10/receipt.json). The new
[receipt](receipt.json) credits only complete branch proofs with
original continuation multiplicities. The proof is independent of
Clift's solution.

## Canonical binomial order

Use zero-based operation indices. If successive operations $i$ and
$i+1$ both use the same normalized source for both operands and each
source is the immediately preceding value, they multiply by
$(1+2^{-g_i})(1+2^{-g_{i+1}})$. If no other operation reads the
middle value, interchanging the two gaps preserves the block endpoint
and all outside normalized values. We permit this interchange only
when neither operation is a rise. Both positive factors exceed one
and the intermediate normalized value therefore stays strictly
between the (unchanged) endpoints of the same binade.

Admissible adjacent swaps generate a sorted representative on each
connected segment. In the normalized relaxation we discard previously
derived domain rows that mention moved axes, restore their invariant
minimum gap one and add the canonical inequalities. The verifier
redetects the eligible edges using a separate scan and derives the
rows from the authenticated graph. All original cases map to this
relaxation; it is not assumed that their sorted representatives are
physical.

For the stronger physical variant, the first source must also have
no other reader. Move each literal doubling count $d_i$ together
with its gap $g_i$ in the swap. Each complete step then multiplies
by $2^{d_i}+2^{d_i-g_i}$, with $1\le g_i\le d_i$. The two
factors commute. No other step reads the changed source copies, and
the boundary endpoint and total number of doublings are unchanged.
Consequently the canonical representative is physical and the old
copy-window checks remain valid.

The structural profile analysis for more than eleven retained
operations is separate. Neither an unclosed branch nor a structural
profile is counted as a configuration here.

## Replay

From the repository root:

```sh
R=xilon_omitted_round11
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round11-families.xz
python3 "$R"/receipt11.py /tmp/round11-families.xz
python3 "$R"/remaining11.py /tmp/round11-families.xz > /tmp/remaining11.jsonl
python3 "$R"/test_pure_order.py
```
