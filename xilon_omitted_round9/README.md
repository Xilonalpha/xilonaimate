# Round nine: first-rise-five and first-rise-six certificates and retained-run profiles

The independent checker accepted 586 additional configurations from the
21,918 open in [round eight](../xilon_omitted_round8/receipt.json).
They are counted by exact continuation multiplicity and based on
479 distinct heads. The [receipt](receipt.json) gives the full
scope and archive digests. No external solution of Knuth–Stolarsky
is a premise.

## Replay the configuration certificates

From the repository root:

```sh
R=xilon_omitted_round9
mkdir -p "$R/work"
cat "$R"/certificates/verified-families.xz.part-* > /tmp/round9-families.xz
python3 "$R"/receipt9.py /tmp/round9-families.xz
python3 "$R"/remaining9.py /tmp/round9-families.xz > /tmp/remaining9.jsonl
```

## Separate improvement beyond eleven retained additions

In a run, fix the positions of all additions that read a value below
the incoming peak. At every prefix, the existing recurrence
[from round two](../xilon_omitted_round2/RETAINED-RUNS.md) gives
componentwise coefficient bounds $B_i$ relative to old roots.
An ordinary addition uses two earlier values, at least one of which
is not the immediate predecessor, because immediate doublings have
already been removed. The prefix bounds are nondecreasing. An
injection adds one old root to an earlier run value. Using a fresh
formal slot for every injection remains a valid representation even
when several slots represent the same number.

With the previous half-peak as unit, the first root is at 2; every
other root is at most 1. If a prefix has coefficient population at
least $t$, maximize the numerical bound subject to $c_i\le B_i$
and $\sum_i\nu(c_i)\ge t$. A coefficient bound is solved either by
listing the first lower binary digit or by recursive binary descent,
and then the small coefficient frontiers are convolved exactly.

The Hamming maximum may occur at an earlier node, not at the run
endpoint. We therefore condition separately at **every prefix**.
The resulting bound on the prefix value also bounds its predecessor
by chronology. The suffix recurrence propagates the two bounds to
the endpoint. The original maximum before the run is separately
covered by the state with weight multiplier one. This produces a
valid joint upper envelope on run growth and the maximum Hamming
weight seen along the run.

Across the profile inventory, combine these states with the existing
growth threshold and intersect with the older independent envelopes.
The profile receipt is separate from the 586 configuration certificates.
The new envelope certifies 25 additional run-length profiles, with
21 through 28 retained additions. These are families of lengths, not
configuration IDs, and are not added to the omitted register.
For historical notation and bounds, see
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).

```sh
python3 "$R"/test_coupled_bits.py
python3 "$R"/coupled_bits.py --depth 16 --check "$R"/coupled-bits-receipt.json |
  cmp - "$R"/coupled-bits-receipt.json
```
