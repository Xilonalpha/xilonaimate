# Reproduction guide

## 1. Verify the main theorem

Use Python 3.10+ without optimization flags:

```sh
cd proof
python3 verify_binomial.py
```

This checks all certificate branches for effective small-step counts 0–9.
To regenerate the data, run `python3 binomial.py` first. The proof and both
implementations are in `proof/`. They use the standard library only.

## 2. Verify the latest graph checkpoint (commuting pure small steps)

Rebuild the preceding xilon_fraction_state registry below. Then from the
repository root:

    for b in commute recommute; do
      c++ -O3 -std=c++17 "xilon_commute/$b.cpp" -o "xilon_commute/$b"
    done
    python3 xilon_commute/replay_ledger.py xilon_fraction_state
    (cd xilon_commute && python3 -m unittest -v test_arrangement)

Expected: 2 further unconditional exclusions, 2,448 remaining.
The separate affine-cell pilot does not contribute to the graph tally.

### Previous joint prefix fractions checkpoint

Rebuild the preceding xilon_joint_prefix registry below. Then from the
repository root:

    for b in fraction refraction wide_prefix rewide_prefix; do
      c++ -O3 -std=c++17 "xilon_fraction_state/$b.cpp" -o "xilon_fraction_state/$b"
    done
    python3 xilon_fraction_state/replay_ledger.py xilon_joint_prefix
    (cd xilon_fraction_state && python3 -m unittest -v test_separation)

Expected: 8 further unconditional exclusions, 2,450 remaining.
The unit tests for the separate exponent-block primitive are not part of
these exclusions. See xilon_fraction_state/README.md.

### Previous joint leading-prefix checkpoint

Rebuild the preceding xilon_contract registry below. Then from the
repository root:

    for b in joint weighted_joint rejoint; do
      c++ -O3 -std=c++17 "xilon_joint_prefix/$b.cpp" -o "xilon_joint_prefix/$b"
    done
    python3 xilon_joint_prefix/replay_ledger.py xilon_contract

Expected: 120 further unconditional exclusions, 2,458 remaining.
See xilon_joint_prefix/README.md for the common prefix state, carry
and weight constraints.

### Previous bidirectional interval contraction checkpoint

Rebuild the preceding xilon_endgame registry and retain the compiled
adaptive checkers. From the repository root:

    for b in contract gap_contract recontract; do
      c++ -O3 -std=c++17 "xilon_contract/$b.cpp" -o "xilon_contract/$b"
    done
    python3 xilon_contract/replay_ledger.py xilon_endgame

Expected: 17 further unconditional exclusions, 2,578 remaining.
See xilon_contract/README.md for the contractor and infinite tails.

### Previous continued windows and adaptive tails checkpoint

Rebuild the preceding xilon_range_refined registry below. Then build the
four new checkers as in xilon_endgame/README.md (GMP required for the
adaptive pair) and run from the repository root:

    python3 xilon_endgame/replay_ledger.py xilon_range_refined

Expected: 332 further unconditional exclusions, 2,595 remaining.
Each listed graph is checked by two implementations; unresolved
reservations in an infinite gap tail are never excluded.

### Previous geometric levels and leading windows checkpoint

Rebuild the preceding xilon_range_completion registry below and keep
the compiled xilon_chronological checkers. From the repository root:

    cd xilon_range_refined
    for name in geometry tail_geometry wide_geometry regeometry wide_regeometry window_geometry window_regeometry; do
      c++ -O3 -std=c++17 "$name.cpp" -o "$name"
    done
    cd ..
    python3 xilon_range_refined/replay_ledger.py xilon_range_completion

Expected: 2,043 further unconditional exclusions, 2,927 remaining.
Each graph in the manifest is replayed with two distinct implementations.
See xilon_range_refined/README.md for the difference constraints and the
window carry bound.

### Previous completion of the larger-range replay

Rebuild the preceding xilon_range registry below; leave its C++17
checkers compiled in xilon_chronological. From the repository root:

    python3 xilon_range_completion/ledger.py xilon_range

Expected: 6,074 further unconditional exclusions, 4,970 remaining.
This is the completion of the same two-checker run, with no overlap
between the published manifests. See xilon_range_completion/README.md.

### Previous larger-range chronological checkpoint

Rebuild the preceding xilon_chronological registry below; leave its
compiled C++17 checkers in that directory. From the repository root:

    python3 xilon_range/ledger.py xilon_chronological

Expected: 5,178 new unconditional exclusions, 11,044 remaining. Both
checkers must accept the 512-ones control at the relaxed threshold and
independently exclude every manifest entry at 513. See xilon_range/README.md.

### Previous chronological symbolic-gap checkpoint

Rebuild the preceding xilon_distinct ledger below and then run:

    cd xilon_chronological
    c++ -O3 -std=c++17 verify.cpp -o verify
    c++ -O3 -std=c++17 recheck.cpp -o recheck
    python3 ledger.py ../xilon_distinct

Expected: 2,829 new unconditional exclusions, 16,222 remaining. The two
checkers replay the same manifest by different implementations; no cutoff
removes the infinite gap tail. See xilon_chronological/README.md.

### Previous binary-factor collision checkpoint

Rebuild the dyadic baseline in the next section, then run in xilon_distinct:

    c++ -O3 -std=c++17 replay.cpp -o replay
    c++ -O3 -std=c++17 replay_extra.cpp -lgmpxx -lgmp -o replay_extra
    python3 ledger.py ../xilon_dyadic

Expected: 1,218 new unconditional exclusions, 19,051 remaining. The
manifest specifies the verification mode and cutoff for each graph;
each cutoff has an explicit, unbounded tail. The full replay
regenerates exact rational prefix bounds before using the independent
branch checker. See xilon_distinct/README.md.

### Previous dyadic window checkpoint

From the repository root, with Python 3.10+ and C++17:

```sh
cd xilon_dyadic
c++ -O3 -std=c++17 scan.cpp -o scan
c++ -O3 -std=c++17 verify.cpp -o verify
python3 ledger.py ../artifacts/XILONAI_37_excluderi_bloc_pur_lung.zip
```

Expected: 16 new unconditional exclusions, 20,269 remaining. This rebuilds
the full ledger from the pinned baseline archive and checks the published
IDs in both implementations. The verifier regenerates the pre-window
weight caps with exact rational arithmetic.

### Previous extended carry checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_37_excluderi_bloc_pur_lung.zip
A=artifacts/XILONAI_clasificare_doua_adunari_mixte.zip
B=artifacts/XILONAI_134_excluderi_transport_si_normalizare.zip
C=artifacts/XILONAI_153_excluderi_lot_trinom_inchis.zip
python3 xilon_extendcarry/scan.py "$A" "$B" "$C" /tmp/xilon-extended-results.json
python3 xilon_extendcarry/verify.py "$A" "$B" "$C" /tmp/xilon-extended-results.json /tmp/xilon-extended-verification.json
```

Expected: 37 new exclusions from 40 candidates in the return-to-root
topology; 20,285 open overall. The separate verifier uses exact rational
arithmetic and a separate enumeration of the longer factor block.

### Previous exact carry checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_153_excluderi_lot_trinom_inchis.zip
A=artifacts/XILONAI_clasificare_doua_adunari_mixte.zip
B=artifacts/XILONAI_134_excluderi_transport_si_normalizare.zip
python3 xilon_exactcarry/scan.py "$A" "$B" /tmp/xilon-exact-results.json
python3 xilon_exactcarry/verify.py "$A" "$B" /tmp/xilon-exact-results.json /tmp/xilon-exact-verification.json
python3 xilon_exactcarry/regression.py /tmp/xilon-exact-regression.json
```

Expected: 153 new exclusions, zero left in the 393-graph target class,
20,322 open overall. The separate verifier uses exact rational arithmetic
and reconstructs the local trinomial independently. The regression checks
2,057 exact binary rollovers and includes shifts beyond 100.

### Previous joint carry/normalization checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_134_excluderi_transport_si_normalizare.zip
A=artifacts/XILONAI_clasificare_doua_adunari_mixte.zip
B=artifacts/XILONAI_328_excluderi_revenire_la_radacina.zip
python3 xilon_outer/scan.py "$A" "$B" /tmp/xilon-outer-results.json
python3 xilon_outer/verify.py "$A" "$B" /tmp/xilon-outer-results.json /tmp/xilon-outer-verification.json
python3 xilon_outer/regression.py /tmp/xilon-outer-regression.json
```

Expected: 134 newly verified exclusions, including 88 in the target class;
153 in that class and 20,475 in the overall inventory remain. The exact
fraction verifier does not import the integer scanner.

### Previous return-to-root checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_328_excluderi_revenire_la_radacina.zip
python3 xilon_bypass/verify.py artifacts/XILONAI_clasificare_doua_adunari_mixte.zip \
  xilon_bypass/results.json /tmp/xilon-bypass-verification.json
python3 xilon_bypass/regression.py /tmp/xilon-bypass-regression.json
```

Expected: 328 newly verified exclusions, 152 from the 393-graph target
class. The overall inventory now has 20,609 open graphs, 1,637 with two
mixed additions. For the ablation run, call the scanner with
`--no-short-gap` to reproduce the 173 baseline exclusions.

### Previous normalized-value and shape checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_clasificare_doua_adunari_mixte.zip
python3 xilon_norm/verify.py artifacts/XILONAI_34_excluderi_transport_local.zip \
  xilon_norm/sparse.json /tmp/xilon-norm-verification.json
python3 xilon_norm/check_shape.py artifacts/XILONAI_34_excluderi_transport_local.zip \
  xilon_norm/shape_final.json /tmp/xilon-shape-verification.json xilon_norm/sparse.json
```

Expected: 152 new exclusions; 20,937 remain. The two-mixed
subfamily has 1,965 open graphs across 150 factor signatures.
The scanner rounds normalized value bounds upward; the independent
verifier checks exclusions with exact fractions. The shape audit
also compares 15,720 exact numerical evaluations.

### Previous local-carry checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_34_excluderi_transport_local.zip
python3 xilon_trim_local/verify.py \
  artifacts/XILONAI_90_excluderi_ramura_locala.zip \
  xilon_trim_local/extended.json /tmp/xilon-local-carry-verification.json
```

Expected: 34 new exclusions, all with three mixed additions, and 21,089
remaining. The independent checker repeats the upper-bound deductions.
The test without the extra operand-level carry rule finds 32. Both
results and the canonical ledger are included in this archive.

### Previous local-arm checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_90_excluderi_ramura_locala.zip
python3 xilon_armcut/verify.py \
  artifacts/XILONAI_183_excluderi_stramos_comun.zip \
  xilon_armcut/new.json /tmp/xilon-local-arm-verification.json
python3 xilon_armcut/regression.py \
  xilon_armcut/serial_control.json /tmp/xilon-local-arm-regression.json
```

Expected: 90 new exclusions (10 with two mixed nodes, 71 with three,
and 9 with four); 21,123 remained at that earlier checkpoint.
The verifier checks this increment against the previous snapshot, not
every historical exclusion from scratch.

### Previous shared-ancestor checkpoint

From the repository root:

```sh
(cd artifacts && sha256sum -c SHA256SUMS)
unzip -o artifacts/XILONAI_183_excluderi_stramos_comun.zip
python3 xilon_dominator/verify.py \
  artifacts/XILONAI_serie_3_4_noduri_mixte.zip \
  xilon_dominator/results.json /tmp/xilon-dominator-verification.json
python3 xilon_dominator/regression.py \
  xilon_dominator/serial_control.json /tmp/xilon-dominator-regression.json
```

Expected: 183 newly checked exclusions, 130 with three mixed nodes and
53 with four, leaving 21,213 in the main ledger. The verifier checks the new
exclusions against the previous snapshot, not every historical exclusion
from scratch. To run the scanner on all 21,396 previous survivors, use
`xilon_dominator/scan.py` with the previous archive and an output path.

## 3. Follow the evidence back to the inputs

The current ledger and CSV are in the longer pure block archive. For the
preceding rounds, start with the following snapshots, each with its own
instructions and certificates when applicable:

| Archive | Contents |
| --- | --- |
| `XILONAI_intrari_reproducere.zip` | Read-only SQLite seed with 39,198 configurations, plus the 24 historical reports used to recover the ordered 30,639-candidate inventory. |
| `XILONAI_inventar_30639.zip` | Inventory-wide pass and its archived SMT and structural results. |
| `XILONAI_dovada_binomiala.zip` | Binary-binomial theorem certificate and applications to graphs. |
| `XILONAI_un_nod_mixt.zip`, `XILONAI_530_un_nod_mixt_inchise.zip` | Single sparse-factor certificates and closure of the one-mixed-node subfamily. |
| `XILONAI_5430_excluderi_noi.zip` | Two-mixed serial analysis and common-divisor cuts for other graphs. |
| `XILONAI_serie_3_4_noduri_mixte.zip` | Serial subfamilies with three or four mixed nodes. |
| `XILONAI_183_excluderi_stramos_comun.zip` | Previous verified cut based on a shared ancestor. |
| `XILONAI_90_excluderi_ramura_locala.zip` | Previous local-arm cut with scanner and independent verifier. |
| `XILONAI_34_excluderi_transport_local.zip` | Previous checkpoint: trimmed ancestors and mandatory local carries. |
| `XILONAI_clasificare_doua_adunari_mixte.zip` | Previous normalized-value cuts and factor signatures of then-surviving two-mixed graphs. |
| `XILONAI_328_excluderi_revenire_la_radacina.zip` | Previous ledger and the bound linking a short carry to binomial exponents. |
| `XILONAI_134_excluderi_transport_si_normalizare.zip` | Previous ledger and the cut testing weight and scale against one carry gap. |
| `XILONAI_153_excluderi_lot_trinom_inchis.zip` | Previous ledger, exact carry support, and closure of the 393-graph target class. |
| `XILONAI_37_excluderi_bloc_pur_lung.zip` | Current ledger and exact carry extension to longer pure blocks. |
| Other ZIPs | Earlier checkpoint runs, filters, and an independent arithmetic control. |

Older instructions may refer to a broad recovered archive. For the
inventory and certificate stages that take an `xilon411` directory, use
the one extracted from `XILONAI_intrari_reproducere.zip`; the public
input bundle contains the database and reports needed by those stages.
SMT replay requires Z3; different tactics in Z3 are not independent solvers.

## Independent proof-kernel and coverage checks

    python3 xilon_proof_kernel/check.py xilon_proof_kernel/pilot_certificate.json
    (cd xilon_proof_kernel && python3 -m unittest -v test_kernel)

This is the small exact pilot, not a certificate for the inventory.
See xilon_proof_kernel/COVERAGE.md for the historical seed audit and
xilon_proof_kernel/SYMMETRIES.md for proven transformations and safe
sharing of prefix proofs.

## Interpretation

The initial 39,198 configurations and the 30,639 used in the published
ledger are different denominators. An exclusion is counted once by its
canonical ID. The 463 exclusions that still depend on Clift's reported
check through eight small steps are tracked separately. The inventory
covers only the considered 11-operation reduced representation, not
every chain with nine small steps.

## Latest two-rise ledger delta

The [two-rise certificates](xilon_two_rise/README.md) independently close
18 IDs from the 2,448-open checkpoint, leaving 2,430 in the filtered ledger.
Replay the compressed proofs and generate a new CSV; the input and historical
artifacts remain intact.

## Larger current two-rise delta

The [larger sweep](xilon_mass_sweep/README.md) contains the cumulative exact proof
archive for 41 new exclusions from the 2,448-open checkpoint: 18 previously
reported and 23 new, leaving **2,407**. Follow its single replay on the preserved
input CSV, not by resumming overlapping batches.

## Universal pure-tail proof: current register delta

The [universal pure-tail replay](xilon_universal_families/README.md)
proves 1,049 new registered configurations relative to the 2,407-open
checkpoint, leaving 1,358. Preserve the original CSV and pass the published
prior receipt plus the concatenated proof archive. All eight families are
proved by the independent XILONAI checker, not by an external theorem.

## Latest-parent register closure

The [new continuation archive](xilon_universal_families/continuation/README.md)
proves 1,200 new IDs relative to the 1,358-open checkpoint, leaving 158.
Use the frozen initial CSV, the preceding tail receipt, and the numbered
archive parts. Its scope audit also credits 15 terminal topologies outside
the raw SQLite seed, without adding them to the register count.

## First non-latest ordering proof

[The one-omission proof](xilon_one_skip/README.md) independently excludes
71 of the 158 remaining IDs by a two-sum order contradiction. The short
replay needs no other proof archive: only the frozen CSV and prior receipt.
