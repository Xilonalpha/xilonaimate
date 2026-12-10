# Round fifteen: whole exchange classes and exact resumed proofs

Scope: **17,361** configurations from the digest-pinned
[round fourteen remainder](../xilon_omitted_round14/receipt.json).
The [receipt](receipt.json) counts only distinct, completely replayed
configurations. Archive membership, the continuation multiplicities and
the complement are checked separately from the mathematical proof. No
external conjecture or proof is a premise.

* Replay fully closed records from unfinished rounds. A partial checkpoint
  does not count.
* Compose legal single-input module exchanges to transfer a complete proof
  to every eligible target shape. The search ranks exchange classes by
  their total physical multiplicity, not by the number of graph heads.
* Within independent blocks, the two types of factor can use different
  canonical directions. Permuting binomial factors does not change the
  trinomial block, and permuting the two lower monomials of a trinomial
  does not change the binomial block. Both preserve the physical endpoint.

## Cover when the first retained rise moves

For an isolated module exchange covering retained operations
(a+1,ldots,c), with (c) strictly before the second retained rise,
the original first rise at (j) can move. Exchange the complete internal
doubling- and copy-gap choices along with the modules. Each module scales
its positive entry by the same factor as before; the endpoint product,
total literal doublings, and all later operands remain unchanged.
Strict chronological order is preserved internally by positive scaling.
Removing the contribution of literal doublings from the endpoint levels,
the exchanged interval still has exactly one retained rise. Its new
position must be in ([a+1,c]). Position 1 is impossible: the first retained
addition combines distinct powers of two, which cannot raise their maximum
binary level. No particular relocated rise is presumed attainable.

An exact certificate supplies and verifies a complete proof for **every**
position in this finite cover, including any impossible positions. Each
child is bound to the swapped geometry and its prescribed rise, and must
prove the original weight cap. Merely finding one compatible branch is
not sufficient. The experimental search may consider more shapes than
appear in the original inventory; only original keys can be credited.

## Replay

From the repository root:

```sh
R=xilon_omitted_round15
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round15-families.xz
python3 "$R"/receipt15.py /tmp/round15-families.xz
python3 "$R"/remaining15.py /tmp/round15-families.xz > /tmp/remaining15.jsonl
python3 "$R"/test_rewrites.py
```

This register concerns the eleven-operation inventory. A proof covering
all longer shortest chains, or a reduction to eleven, remains separate.
