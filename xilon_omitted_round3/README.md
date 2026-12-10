# Auditing the physical doubling-copy windows

This is an append-only continuation from precisely **38,567** omitted
configurations. It authenticates the canonical manifest and the complete
preceding archive-key union before checking new proofs. The already
closed active register is untouched. No result of Clift is a premise.

**Verified now:** 3,536 newly certified configurations across 2,947 heads. **Remaining:** 35,031.

## Geometry

Index each retained operation by (i) (initial block zero), let its
parents be (p_i\ge q_i), and let (d_i) be the number of literal
doublings in block (i) just before this operation. Put
(D_i=\sum_{k\le i}d_k), with (D_{-1}=0). A source block consists
of the base followed by its available doubled copies. The major
operand must be that block's peak: otherwise both operands would
be at most half that peak, so their sum could not exceed the current
peak. If (p_i<i), no doubling can occur after its block and up to
(i), since even two copies of that earlier peak would not exceed
the current peak. Consequently (d_k=0) for (p_i<k\le i).
If (p_i=q_i=i), the non-doubling sum needs a nonpeak minor copy,
and therefore (d_i\ge1).

The minor exponent is exactly of the form
(g_i=D_i-D_{q_i-1}-u_i), where (0\le u_i\le d_{q_i}).
It follows that
\[
 D_i-D_{q_i}\le g_i\le D_i-D_{q_i-1}.
\]
Subtract the upper window of another variable from this lower
window whenever its support, after deleting the forced-zero blocks,
is a subset of the lower support. Mandatory doublings in their
difference supply an integer toll. An empty upper window forces the
corresponding gap to be zero. These new constraints refer to the
original, **unpermuted** block geometry; unlike the earlier quotient
symmetry profiles, they are not imposed on reassigned exponents.

Equivalently each window is a directed difference-constraint arc on
the (D_i). A closed walk through at most three window arcs, joined
by monotonicity and mandatory-doubling paths, gives an exact
inequality on the gap variables. The verifier regenerates these
cycles with an independent indexing of the constant paths.

A separate phase cut uses (U_p\le H_p<2^h\le U_i).
If (U_q<2^{E_q+1}) and
(L=\lfloor\log_2(2^h-H_p)\rfloor), the addition implies
(g_i\le E_q-L). The upper (H_p) is obtained from exact normalized
addition, known phase levels, and conservative prefix Hamming
bounds; a (w)-one dyadic in level (E_p) is bounded by
(2^{E_p+1}(1-2^{-w})). Mandatory transports are charged only when
both operands lie below the output level. The independent
checker reconstructs these cuts before replaying a proof.

The fixed-point variant performs three rounds of necessary interval
propagation. It derives gap bounds from integer rows, bounds
normalized operands forward in both directions, and then feeds the
resulting mantissas back into the next round. For output (v), major
(p), minor (q), and valid bounds (L_x\le U_x\le H_x), if
(L_v>H_p) then (2^{g}\le H_q/(L_v-H_p)); also
(2^g\ge L_q/(H_v-L_p)) when the denominator is positive.
All rounding is exact in powers of two. This is a conservative
relaxation; no auxiliary doubling count is enumerated. The sampled
test checks both formulations on 12,000 actual generated chains,
including 417 two-rise heads.

The dynamic variant repeats physical projection inside a proof node.
The current upper gap endpoint weights the upper-window arc and the
current lower endpoint weights the negated lower-window arc. These
are conservative weights for all actual gaps in the box. A negative
cycle rules out the entire box. Otherwise, a path from
(D_{q_i-1}) to (D_i) bounds (g_i) above; a path from (D_i)
to (D_{q_i}) bounds (g_i) below by its negated length. The GMP
producer finds bounds with Floyd–Warshall and logs individual cuts.
The replay uses Bellman–Ford on its own physical edge construction,
recomputing each cutoff from the exact box visible at that point.
It is never activated on an exponent-permutation profile.

## Counting and reproducibility

Recovered complete proof records from the earlier isolated-trinomial
scan are checked again against the new scope. Publication counts only
verified complete proofs whose IDs were not already credited. A
second-rise prefix of length (h) is bound at (2^{h-2}), which
gives 512 after any admissible continuation to eleven retained
operations. The exact continuation multiplicity is read from the
original canonical manifest. There is no global exponent cutoff;
finite work budgets leave incomplete branches uncredited.

Use the earlier immutable archives and canonical manifest described
[in the first omitted reconciliation](../xilon_omitted_reconcile/README.md).
The [second omitted receipt](../xilon_omitted_round2/receipt.json) is
also bound. From the repository root:

```sh
R=xilon_omitted_round3
mkdir -p "$R/work" xilon_omitted_reconcile/work
cat xilon_omitted_reconcile/certificates/canonical-manifest.xz.part-* |
 xz -dc > xilon_omitted_reconcile/work/omitted.jsonl
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round3-families.xz
python3 "$R/screen3.py" verify /tmp/round3-family-replay.xz /tmp/round3-families.xz
python3 "$R/test_copy.py"
python3 "$R/test_live.py"
```

Compare the exact counts against [the cumulative receipt](receipt.json).
For background on structural pruning, see
[Thurber (1999)](https://wwwhomes.uni-bielefeld.de/achim/siam_thurber.pdf).
