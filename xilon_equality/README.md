# XILONAI: equality and stability in Knuth–Stolarsky

**Research pivot, 10 December 2026.** The previous numerical goal of
bringing the omitted register to zero is suspended. The last public
checkpoint, [round 19 at commit 4bea869](https://github.com/Xilonalpha/xilonaimate/tree/4bea869c94c6ddbf65f97669c7204b9379fc7e30/xilon_omitted_round19),
retains **9,486** open configurations. Its algorithms, counts,
certificates, and archives are unchanged. This directory is a separate
research track, not an update to that register.

The goal is an all-(s) structural theorem for equality and small
deficit, including unrestricted chains. The first notes prove a
restricted classification and isolate the precise obstruction to
extending it. They do **not** claim a complete classification or
priority.

- [Literature and novelty audit](LITERATURE.md)
- [Exact structural lemmas and proofs](PROOFS.md)
- [Portable exact regression receipt](regression.json)

The program reuses the XILON PROOF ENGINE's block scorer in
`xilon_proof_kernel/check.py` and independently normalizes sparse carry
columns. The cut ledger requires only exact integers and specified
addition-chain predecessors. It can verify individual witnesses without
trusting a candidate generator or invoking the general inequality.

From the repository root:

```sh
python3 xilon_equality/test_replay.py | cmp - xilon_equality/regression.json
python3 xilon_equality/replay.py /path/to/chain.json
python3 xilon_equality/family.py 100
```

A chain file contains `values` and `parents` (0-based pairs, one per
addition after the initial 1). The test ranges are only regressions; the
mathematical statements in the note have their own hypotheses.

The parametric descriptor verifies the anchored-grid construction
without materializing its exponentially large endpoint or bit support.

## Tail after the last nonliteral rise

[SUFFIX.md](SUFFIX.md) proves a reduction for arbitrary small-step count
and arbitrary nonnegative deficit, given the nonnegative-prefix bound.
At deficit zero or one the last nonliteral rise cannot be bypassed.
After the first subsequent small step the remainder consists of forced
binomial lifts, with an exact relation criterion for a single carry.
The classification of the cut's possible inputs is still open here.

```sh
python3 xilon_equality/suffix.py /path/to/chain.json
python3 xilon_equality/test_suffix.py | cmp - xilon_equality/suffix_regression.json
```

[The cut-input age bound](CUT_INPUTS.md) restricts how many phases
a parent can predate the first nonliteral rise. It uses no global
population-bound theorem. Run its independent arithmetic checks with
`python3 xilon_equality/cut_inputs.py --test | cmp - xilon_equality/cut_input_regression.json`.

[Same-phase operands](SAME_PHASE.md) classifies the largest shift
separations at the first nonliteral rise near equality, using
reflection of the raw binary columns and an exact carry budget.
Run `python3 xilon_equality/same_phase.py --test | cmp - xilon_equality/same_phase_regression.json`.

[Half-shift rigidity](HALF_SHIFT.md) replaces the finite top band
by all separations above half the weight bound, and gives the exact
equality family at the boundary. Run
`python3 xilon_equality/half_shift.py --test | cmp - xilon_equality/half_shift_regression.json`.

[Half-shift boundary](HALF_BOUNDARY.md) excludes deficit one exactly
at the boundary by classifying the exact three-quarter prefix into
distinct binomial factors or a carry-free trinomial expansion.
Run `python3 xilon_equality/half_boundary.py --test | cmp - xilon_equality/half_boundary_regression.json`.

[Consecutive-phase operands](MIXED_PHASE.md) classifies large
leading gaps for a mixed-phase first rise and gives exact witnesses.
Run `python3 xilon_equality/mixed_phase.py --test | cmp - xilon_equality/mixed_phase_regression.json`.

[First separation below half](BELOW_HALF.md) classifies both exact
equality and deficit one, including an explicit equality family
whose prefix starts at just three quarters of its possible weight.
Run `python3 xilon_equality/below_half.py --test | cmp - xilon_equality/below_half_regression.json`.

[Exact block laws](BLOCK_LAWS.md) compute the full deficit for two
specified families of same-phase rises, for every separation below half.
Run `python3 xilon_equality/block_laws.py --test | cmp - xilon_equality/block_law_regression.json`.

[Block interaction](BLOCK_INTERACTION.md) removes the separation
hypothesis on the periodic and full products, deriving the exact
extra deficit from the trailing zeros of the overlap.
Run `python3 xilon_equality/block_interaction.py --test | cmp - xilon_equality/block_interaction_regression.json`.

[Consecutive-phase quarter boundary](MIXED_QUARTER.md) extends
the large-gap classification and identifies a second equality
family with four blocks. Run
`python3 xilon_equality/mixed_quarter.py --test | cmp - xilon_equality/mixed_quarter_regression.json`.

[Mixed quarter deficit-one exclusion](MIXED_QUARTER_EDGE.md)
completes the quarter-boundary classification for both deficits
zero and one, for t>=4.
Run `python3 xilon_equality/mixed_quarter_edge.py --test | cmp - xilon_equality/mixed_quarter_edge_regression.json`.

[Exact attainable gap range](MIXED_GAP_RANGE.md) matches the
consecutive-phase structural deficit-one bound with witnesses
for every gap from zero through one below the quarter.
Run `python3 xilon_equality/mixed_gap_range.py --test | cmp - xilon_equality/mixed_gap_range_regression.json`.

[Sharp-quarter research note](QUARTER_NOTE.md) collects the
assumptions, the complete argument, constructions, and scope into one
draft. [Reproduction and literature audit](QUARTER_NOTE_AUDIT.md).

[Gap spectrum](GAP_SPECTRUM.md) gives a single table for same-
and consecutive-phase deficit-one rises, including both low-phase
exceptions and two differently labelled chains for the endpoint 35.
