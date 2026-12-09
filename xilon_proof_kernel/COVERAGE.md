# Coverage audit: XILONAI's reduced-graph inventory

**Snapshot audited:** Xilonalpha/xilonaimate, [`817f9bd`](https://github.com/Xilonalpha/xilonaimate/tree/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10). This note audits the scope and provenance of the computation. It is not a certificate for any new exclusion.

## Definitions and the gap in coverage

For an increasing addition chain $A=(1=a_0<\cdots<a_r=n)$, let $\lambda(x)=\lfloor\log_2 x\rfloor$, let $s_A=r-\lambda(n)$ count small steps, and let $f_A$ count operations other than $a_i=2a_{i-1}$. The number invariant in the Knuth–Stolarsky statement is $s(n)=\ell(n)-\lambda(n)$, where $\ell(n)$ is the _minimum_ length. A chain witnessing $s_A=9$ need not be shortest.

Contracting a consecutive doubling run to shift labels does not remove any small step. The standard fixed-small-step bound, as presented by [Neill Clift, **Small Step Enumeration**](https://additionchains.com/SmallStepEnumeration.html) and attributed there and in [**Four Small Step Enumeration**](https://additionchains.com/FourSmallStep.html) to the corollary to Knuth's Theorem A (§4.6.3), is $s_A\le f_A\le 3.271 s_A$. Thus the a priori integer range at nine small steps is $9\le f_A\le29$. The number 29 is a **bound on the number of non-doubling operations**, not a number of search iterations or a claim that those classes were enumerated. The audited database concerns $f_A=11$, with two reduced rises, the second prescribed at the last reduced operation. Coverage of any special handling of a final reduced small step must be justified separately by an explicit reduction or generation rule; it does not follow from the database count.

A concrete control outside the scanned size class is the Fibonacci chain starting at $(1,2)$ and repeatedly adding the previous two values. Stop after 30 operations. Its terminal value is 2,178,309, its leading level is 21, and its only consecutive doubling is $1\to2$. Hence $s_A=9$ and $f_A=29$. Its binary weight is 9; it is neither a counterexample nor a statement about shortestness. It does show that a nine-small-step chain need not have eleven reduced operations.

```python
A = [1, 2]
while len(A) < 31:
    A.append(A[-1] + A[-2])
n = A[-1]
r = len(A) - 1
s = r - (n.bit_length() - 1)
f = sum(y != 2*x for x, y in zip(A, A[1:]))
assert (n, r, s, f, n.bit_count()) == (2178309, 30, 9, 29, 9)
```

Even a fully certified exclusion of every entry in the published ledger would not on its own establish the unrestricted nine-small-step assertion.

## What was independently checked

The [reproduction guide](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/REPRODUCE.md) identifies [`artifacts/XILONAI_intrari_reproducere.zip`](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/artifacts/XILONAI_intrari_reproducere.zip) as the seed. It contains `checkpoint410.sqlite` and 24 historical reports, not a generator for the SQLite table. I read the database without writes and independently compared the ID set with the reconstructed public ledger.

| Object | Count | Interpretation |
|---|---:|---|
| SQLite `graphs` rows | 12,194 | Parent-pair topologies in the imported database. |
| SQLite `configs` rows | 39,198 | Distinct topology/rise-label IDs; each has exactly eleven parent pairs. |
| Union of IDs removed by the 24 historical reports | 8,559 | All are in the SQLite table. Membership in these reports is not independent proof of their exclusions. |
| Remaining seed IDs | 30,639 | Exactly the ID set in the reconstructed public ledger, including entries later excluded. |
| Open in the pinned public ledger | 2,450 | The conditional-only count of eight refers only to the 30,639-entry ledger. |

The seed IDs have the form `<compact JSON parent pairs>:b`, with the first reduced rise at one-based step `b+1` and the other at step 11. Recorded values of `b` run from 1 to 9. All seed topologies use every earlier reduced vertex as a parent at least once; each stored formal weight equals the path-expansion count obtained by adding the two parent weights, starting from weight one at the root. This is a useful necessary upper bound on binary weight and is not an exact realized binary weight. These consistency checks do not prove this imported seed contains every relevant `(topology,b)`.

### Reproduce the membership check

From the repository root, extract the input archive into a temporary directory, reconstruct `xilon_fraction_state/registru.csv` using the pinned [reproduction guide](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/REPRODUCE.md), and run the following with the extracted `xilon411` directory and the CSV as its two arguments:

```python
import csv, json, sqlite3, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
with sqlite3.connect(f"{(root/'checkpoint410.sqlite').as_uri()}?mode=ro", uri=True) as db:
    raw = dict(db.execute("SELECT id, weight FROM configs"))
    topology_count = db.execute("SELECT count(*) FROM graphs").fetchone()[0]

def key(x):
    if isinstance(x, str):
        return x
    return x.get("id") or json.dumps(x["edges"], separators=(",", ":")) + ":" + str(x["b"])

reports = (344,386,388,433,434,435,436,437,438,439,440,441,443,446,447,448,
           470,471,474,476,479,490,502,503)
def rejected(f):
    r = json.loads((root / f"results{f}.json").read_text())
    return [r] if f == 490 else r["rejected"]

historical = {key(x) for f in reports for x in rejected(f)}
assert historical <= raw.keys()
with open(sys.argv[2], newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
current = {row["id"] for row in rows}
assert current == raw.keys() - historical
assert (topology_count, len(raw), len(historical), len(current), len(rows)) == (
    12194, 39198, 8559, 30639, 30639
)
for ident, expected in raw.items():
    pairs, b = ident.rsplit(":", 1)
    pairs = json.loads(pairs)
    assert len(pairs) == 11 and 1 <= int(b) <= 9
    assert {v for pair in pairs for v in pair} == set(range(11))
    w = [1]
    for i, (p, q) in enumerate(pairs, 1):
        assert 0 <= q <= p < i
        w.append(w[p] + w[q])
    assert w[-1] == expected
```

## Historical filters: a separate proof obligation

Recovery reports are not all unconditional certificates. In the recovered experimental source accompanying the original XILONAI records, experiments 437–439 explicitly permit the six-small-step prefix bound; experiments 440, 441, 443, 470, 471, 474, 476 and 479 permit the eight-small-step prefix bound. The matching reports are bundled in the public input ZIP above.

- Their **report-level union** has 1,679 distinct removed IDs: 500 in the three six-step reports and 1,179 in the eight-step reports listed above. Classifying a report as allowing a prefix premise does **not** make every rejection in it dependent on that premise.
- At least **583 distinct removed IDs** have an explicit positive `prefix6` or `prefix8` reason counter in those reports (276 and 307, respectively). This is a lower bound on IDs whose recorded trace invoked one of these checks, not a number proven to lack a separate proof. Some checks use prefix bounds under other reason names, so missing this reason is not evidence of independence.
- The raw seed producer is not bundled. The recovered `experiment318.py` references missing `experiment252` (generation) and `experiment290` (reference filter). Consequently this audit does not assert generation completeness or reconstruct the justification for all 8,559 excluded historical IDs.

To reproduce the two trace counts from the public reports, using the helpers above:

```python
groups = ((437,438,439), (440,441,443,470,471,474,476,479))
expected = ((500,276), (1179,307))
for files, (report_count, trace_count) in zip(groups, expected):
    records = [x for f in files for x in rejected(f)]
    methods = {key(x) for x in records}
    traces = {
        key(x) for x in records if isinstance(x, dict)
        and any(k.startswith("prefix") and n > 0
                for k, n in x.get("reasons", {}).items())
    }
    assert (len(methods), len(traces)) == (report_count, trace_count)
```

For an unconditional XILONAI result, preserve the 8,559 historical IDs as **pending provenance review** unless they receive independently replayable proofs or their premises are themselves established. Keep their accounting separate from the conditional-only count in the 30,639-entry ledger.

## Candidate reduction and coverage roadmap

1. **Certify the generator before the search.** State a target-preserving normalization spelling out the removal of consecutive doublings, the assignment of both parent slots and shift runs, and the handling of trailing reduced small steps. Enumerate ordered live parent-pair DAGs by reduced operation count and ordered rise positions; keep a row or a certificate for each omitted class. Do not equate terminal bit bounds with completeness of the seed.
2. **Independently enumerate, then compare sets.** For $f=11$, begin with an audit generator independent of the historical seed and check sets, not just totals. Prune a topology only when its path weight is at most 512, or with another separately-checked necessary condition. Treat a missing candidate as unproved until its pruning certificate is replayed. Record raw topology IDs, rise patterns, exclusions, assumptions, and controls for each class. Run the above $f=29$ control and an existing $f=11$, $v=512$ control; neither may vanish during conversion to the abstract graph representation.
3. **Prove equivalences with explicit lift maps.** For each family rewrite, provide a map from realizations to representative realizations that preserves the target (or a proved sufficient bit-weight condition), chronology, and the number of small steps. Canonicalizing operand swaps is immediate; identifying commutative factors or unordered DAGs is not automatically a valid chronology rewrite. Clift's [**Calculating optimal addition chains**](https://doi.org/10.1007/s00607-010-0118-8), [Theorem H and §§9–10](https://wwwhomes.uni-bielefeld.de/achim/Calculating%20optimal%20addition%20chains.pdf#page=12), gives an example of a length-preserving graph rearrangement under specific hypotheses, in a different reduced-graph representation. It does not imply a reduction to XILONAI's eleven operations.
4. **Account for $f=9,10$ and $f=12,\ldots,29$.** Each class needs its own coverage certificate or an explicit transfer theorem. Proving a statement about all chains or all shortest chains can require different representation arguments. For minimal-counterexample or shortened-chain arguments, track whether the small-step count remains exactly nine or only at most nine; in the latter case the lower small-step cases must be certified or the reliance on them clearly stated.

## External literature and current status

The lower-bound problem originates with [Kenneth B. Stolarsky (1969)](https://doi.org/10.4153/CJM-1969-077-X). See [Edward G. Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf) for classical restricted arguments and [Neill Clift, **The Crouton Algorithm**](https://additionchains.com/crouton.pdf) for reduced fixed-small-step searches and the reported six-small-step computation.

On 9 December 2026, [Neill Clift's project page](https://additionchains.com/) **reported a full proof and a Lean formalization**, distinguishing it from the initial star-chain case and from earlier bounded computations. The [Left to Solve problem page](https://lefttosolve.com/p/oeis-a003313) displayed the earlier R1 work and linked a Lean *statement* submission ([PR #2260](https://github.com/lefttosolve2/open-math-agents/pull/2260)); neither is the full proof artifact.

The separate [R2 proof submission, PR #240045](https://github.com/lefttosolve2/open-math-agents/pull/240045), contains the reduction and both formal proof steps for the exact unrestricted statement ([source diff](https://github.com/lefttosolve2/open-math-agents/pull/240045/files)). The submitter reports that Lean 4.33.1 checked the steps and their composition, that the kernel replay passed, and that only the standard axioms `propext`, `Classical.choice`, and `Quot.sound` occur. At the time of this audit the submission was open and unmerged, and the [public check on the submitted revision](https://github.com/lefttosolve2/open-math-agents/commit/172a945215bc09294957e9fc18ccccdbd9633458/checks) was skipped. This audit located the source but did not independently replay it. Thus this is a public full-scope proof submission with reported local Lean verification, not just a conjecture formalization, and it should not be described as either an independently replayed result of this audit or an unqualified open conjecture. The independent XILONAI coverage findings above remain valid regardless of the eventual external verification.
