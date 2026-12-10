# Round fourteen: chained transfers and priority-frontier replay

The proof scope is the **18,330** configurations not yet certified in
[round thirteen](../xilon_omitted_round13/receipt.json).
[The exact receipt](receipt.json) counts only complete proofs under
the original continuation multiplicities. No external solution
is a premise.

We continue to prioritize shared prefixes. The archive combines:
complete proofs from previously unfinished fronts; reverse canonical
binomial/trinomial orders; and exact certificate transfers through
isolated module exchanges. The reverse order is another canonical
representative of the same original physical chain; it does not
restrict the allowed exponent values.

When a source certificate was itself transferred, we concatenate
the two checked exchange paths and replay the mathematical proof
on their common final representative. We also search the earlier
hash-pinned ledger. A transported quotient proof must reproduce
its binary-weight cap independently before being counted.

The experimental linear checker turns bounds on normalized values
into rational linear inequalities, including
$2^{-H_i}U_q\le U_v-U_p\le 2^{-L_i}U_q$. Large shifts are rounded
outward. The untrusted floating-point optimizer only proposes a
support. A recorded contradiction must combine those rows with
positive integer coefficients to give an exact impossible inequality
$0\le b$ with $b<0$. Partial improvements are not exclusions.

## Replay

From the repository root:

```sh
R=xilon_omitted_round14
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round14-families.xz
python3 "$R"/receipt14.py /tmp/round14-families.xz
python3 "$R"/remaining14.py /tmp/round14-families.xz > /tmp/remaining14.jsonl
python3 "$R"/test_reverse.py
python3 "$R"/test_linear_box.py
```
