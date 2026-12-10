# Round nineteen: preserving borrowed copies under factor order

Input scope: **9,868** configurations from the independent
[round eighteen ledger](../xilon_omitted_round18/receipt.json).
The [receipt](receipt.json) counts only distinct configurations with
complete independently replayed certificates. It is not a new claim
of the Knuth–Stolarsky inequality, nor a proof about all retained
operation counts.

## Order a window without losing borrowed copies

Suppose a consecutive window of pure operations uses only its current
entry at each addition. Later operations may read the original entry
block as a **minor**, but they cannot read a changed inside vertex or
use the entry as a major. Let (D) be the total number of literal
doublings in the window, and (g_i) the gap of each pure factor. These
satisfy (d_ige g_i) in the physical copy history. Sort the normalized
factors in ascending order, equivalently sort the gaps in descending
order. Use exactly (d'_i=g'_i) after the first slot and allocate the
rest to that first slot. Its budget cannot decrease:
[
 d'_a=D-sum_{i>a}g'_i ge D-sum_{i>a}g_i ge d_a.
]
It is also at least (g'_a). Hence every old entry copy remains
available. No later use of that entry is forced to read its new peak.
The window's product and total literal shifts are unchanged. The
first rise can only move later if it lies in the window; all allowed
phase labels are covered. The second rise is beyond the window.

## Project exact physical copy windows

For minor block (q) and operation (i), let (d_k) be the number of
literal doublings in block (k). Then
[
 sum_{k=q+1}^i d_kle g_ile sum_{k=q}^i d_k.
]
In each chosen canonical realization, substitute the established
equalities (d_i=g_i) and any established zero blocks. On other pure
blocks use the stronger lower bound (d_ige g_i), not merely (d_ige1).
Subtract an upper-window sum from a containing lower-window sum
only when the unknown blocks of the former are a subset of those
of the latter. The remaining pure-block contributions give affine
inequalities in the gaps. The replayer reconstructs the inequalities
with an independent set-based implementation.

The optional cycle experiment derives more such inequalities by
summing potential differences around symbolic cycles. Its numeric
search does not count until exact replay. For background on the
difference-constraint framework, see
[Dechter, Meiri and Pearl (1991)](https://www.sciencedirect.com/science/article/pii/0004370291900066).
For the addition-chain background, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).
No external theorem on the Knuth–Stolarsky inequality is a premise.

## Replay

```sh
R=xilon_omitted_round19
mkdir -p "$R/work"
cat "$R"/certificates/verified-proof-pool.xz.part-* > /tmp/round19-pool.xz
python3 "$R"/proof_pool19.py expand /tmp/round19-pool.xz /tmp/round19-families.xz
python3 "$R"/replay19.py /tmp/replay19.xz /tmp/round19-families.xz
cmp /tmp/replay19.xz /tmp/round19-families.xz
python3 "$R"/remaining19.py /tmp/round19-families.xz
python3 "$R"/test_copy19.py
python3 "$R"/test_models19.py
```
