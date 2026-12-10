# Independent reconciliation of previously omitted configurations

This checkpoint starts from the immutable 50,772-case remainder in
`xilon_archive_reaudit_methods/mantissa-receipt.json`. It does not change
the historical removals or the [closed ten-graph active roster](../xilon_active_ten/).
It is not a proof of the general nine-small-step case.

**Verified now:** 9,743 new omitted configurations across 5,400 distinct colored heads. **Remaining:** 41,029.

## Exact scope

The canonical v2 omitted manifest is reproduced by the earlier audit
with two independent topology generators and the checked mandatory
gap rules. Its SHA-256 is
`9abb69f7469e95b8af6363f90acb8421a8de45cf8027c462b78fbe4f941c5931`.
The supplied manifest contains the original 135,359 open omitted
configurations before earlier verified increments. The scope reconcilier
reconstructs those earlier archives by their recorded digests, verifies
their family-key union and exact multiplicities, and subtracts it before
counting any new exclusion. No archived claim without a certificate is
credited. The original source database was opened read-only.

The unit of proof is the colored prefix ending at the second normalized
binary-level rise. A prefix of length (h) certified at weight
(2^{h-2}) covers every corresponding eleven-operation continuation at
weight at most (2^{11-2}=512) by subadditivity at each additional
operation. Different portfolios that certify the same head are credited
once, with its exact continuation multiplicity from the manifest.

## Structural proof rules

* Within a closed pure block, factors (1+2^{-g}) commute. Terminal
  factors are placed in decreasing exponent order so the largest
  multiplier preserves the final rise; permitted earlier permutations
  retain the required binade and boundary values. The proof checker
  regenerates the canonical domain from the topology and phase.
* For older operation (t) and newer operation (i), if
  (p_tge p_i), strict normalized chronology implies
  (2^{g_i-g_t}<U_{q_i}/U_{q_t}). The original phases give an open
  dyadic upper endpoint; a pure bridge can improve it by an exact
  product of binomials. More generally, if (q_t) dominates (q_i),
  stop the dependency expansion at (q_t), normalize that node to
  one, and evaluate the positive quotient at certified lower gaps.
  The checker independently reconstructs these rows by integer
  products or monomial expansion, not by accepting producer rows.
* The existing exact checker replays every closing branch with the
  canonical domain and prefix threshold. Finite work budgets leave
  open branches uncredited and impose no absolute exponent cutoff.

The separately checked [retained-run restrictions](RETAINED-RUNS.md)
apply to arbitrary physical runs. Their profile counts are **not**
counts of omitted DAG IDs and must not be added to this ledger.
No result of Clift is a proof premise.

## Replay

From the repository root, with the earlier checked archive parts present:

```sh
R=xilon_omitted_reconcile
mkdir -p "$R/work"
cat "$R"/certificates/canonical-manifest.xz.part-* | xz -dc > "$R/work/omitted.jsonl"
python3 "$R/scope.py"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/omitted-family-proofs.xz
python3 "$R/family_screen.py" verify /tmp/omitted-family-replay.xz /tmp/omitted-family-proofs.xz
```

Compare the exact scope, head counts, exclusion counts, and remainder
with [the cumulative receipt](receipt.json). The selected archive
provides every credited proof, and its SHA-256 is recorded there.
