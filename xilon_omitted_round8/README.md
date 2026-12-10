# Round eight: exact replay of first-rise-seven candidates

This continuation starts with the 22,254 open configurations from
[round seven](../xilon_omitted_round7/receipt.json). The new
[receipt](receipt.json) counts only independently verified certificates,
using exact continuation multiplicities and excluding all already-closed
heads. This is XILONAI's separate proof track; no external solution of
Knuth–Stolarsky is a premise.

The first rise of the search batch occurs at the seventh retained
addition. Each full proof covers all permitted exponents for its
head, including unbounded gaps, and caps the binary population at
the second rise. This transfers to the 512 bound for the corresponding
eleven-operation configurations. Chains outside that inventory
remain a separate coverage obligation.

From the repository root:

```sh
R=xilon_omitted_round8
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round8-families.xz
python3 "$R"/receipt8.py /tmp/round8-families.xz
python3 "$R"/remaining8.py /tmp/round8-families.xz > /tmp/remaining8.jsonl
```
