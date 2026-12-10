# Round twelve: canonical physical trinomials

The input scope is the **20,399** still-open configurations from
[round eleven](../xilon_omitted_round11/receipt.json).
[The receipt](receipt.json) credits only complete, separately verified
proofs; profile counts never enter the omitted register. No external
solution of Knuth–Stolarsky is a premise.

## Two lower monomials can be interchanged

Use zero-based indices for retained operations. Consider a block
whose two successive parent pairs are $(i,i)$ and $(i+1,i)$.
Assume neither operation is a rise and no later operation reads
the intermediate source $i+1$. The normalized endpoint is
$U_i(1+2^{-x}+2^{-y})$, where $x=g_i$ and $y=g_{i+1}$.
Both gaps are positive: the first operation uses a nontrivial
copy of its own source, and zero in the second would force a
rise within this binade.

Let $D=d_i+d_{i+1}$. Both $x,y$ are at most $D$. Move all $D$
doublings to the start of the block. The two retained steps are:
add the copy $2^{D-\min(x,y)}A_i$ to $2^D A_i$, then add the
copy $2^{D-\max(x,y)}A_i$ to that sum. Both copies are available
in the now longer source block. The total endpoint, literal
doubling count, and normalized binade at the boundaries are
unchanged. Monotonicity then keeps the interior in the same binade.

A later minor read of the starting source retains its old copy:
the source block only grew. A later major read of this source is
possible only if there was no intervening doubling after its block,
so in that case none were moved from the second operation. Reads
of other sources are unchanged. Eligible blocks cannot overlap.
The verifier scans eligibility independently. In the stronger
variant it also projects the ordinary copy constraints with
$d_{i+1}=0$ as established by this transformation.

## Replay

From the repository root:

```sh
R=xilon_omitted_round12
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round12-families.xz
python3 "$R"/receipt12.py /tmp/round12-families.xz
python3 "$R"/remaining12.py /tmp/round12-families.xz > /tmp/remaining12.jsonl
python3 "$R"/test_tri_order.py
```

## Separate run-profile improvement

The repeated exact calculation through local depth 19 certifies the
same profiles as depth 18. It improves the reported Hamming upper
bound for the run-length profile $(1,7,19)$ from 490 to 432. The
two alternative implementations agree on [the profile receipt](coupled-bits-receipt.json).
This does not change the omitted register.

```sh
python3 xilon_omitted_round10/coupled_bits_fast.py --depth 19 \
  --check xilon_omitted_round12/coupled-bits-receipt.json |
  cmp - xilon_omitted_round12/coupled-bits-receipt.json
```
