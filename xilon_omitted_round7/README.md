# Round seven: late rises and resumed motif frontiers

The exact input consists of the 22,572 configurations still open in
[round six](../xilon_omitted_round6/receipt.json).
This batch independently checked 318 additional configurations across
48 distinct heads. The scope pins the predecessor receipt byte for
byte. [The new receipt](receipt.json) gives the counts and digests.
A partially explored subtree does not count as a certificate.

The producer reprioritized late first rises and resumed previously
checked split frontiers on the two-arm motif. The independent kernel
checks every bound, binary transport, and branch; it also checks the
ratio bounds from round six. A proof binds the Hamming weight at the
second rise and propagates to 512 for the corresponding eleven-operation
configurations. These certificates do not eliminate chains with
twelve to twenty-eight retained operations.

Replay from the repository root:

```sh
R=xilon_omitted_round7
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round7-families.xz
python3 "$R"/receipt7.py /tmp/round7-families.xz
python3 "$R"/remaining7.py /tmp/round7-families.xz > /tmp/remaining7.jsonl
```
