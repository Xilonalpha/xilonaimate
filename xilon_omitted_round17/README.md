# Round seventeen: composable branch covers

The input scope is the **13,771** remaining configurations in the
digest-pinned [round sixteen ledger](../xilon_omitted_round16/receipt.json).
The [receipt](receipt.json) counts only its original inventory keys.
Neither the proof of Neill Clift nor any other external result is used
as a premise. For background only, see [Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200).

## Compose certificates rather than re-solving leaves

A certificate obtained by one isolated module exchange is itself usable
as a premise for another checked exchange. This works with a fixed
binade, with the finite cover of new positions of the first rise,
and with the shorter-prefix cover when the second rise moves. All
intermediate target keys are bound to their actual relabelled parents
and phase labels. The producer starts from direct arithmetic and
structural proofs, and adds a new shape only when every required
branch is already present. The replayer checks the finite derivation
tree and its exact leaves, not the producer's search log; no circular
assumption or unfinished child is accepted.

## Canonicalize a pure window across the first rise

Within an isolated pure run, carry the physical doubling/copy choices
along with each factor (1+2^{-g}). Their product is unchanged, and no
later operand reads a changed earlier copy. Sorting these factors
in ascending order minimizes every within-window partial product,
so a first rise at (j) can only move to a later index in the window
or stay at (j). Sorting in descending order maximizes those products
and allows only earlier positions or (j).

If the window ends before the second rise, the second is unchanged:
the unchanged end of the window remains below its threshold.
For a window ending at the second rise we use only ascending factors.
Its endpoint is unchanged and no preceding partial product increases,
so the second rise remains terminal. A certificate in the narrowed
gap domain is only accepted inside the applicable canonical cover, and
every possible relocated first rise must have its own proof.

## Replay

The proof bundle interns repeated objects by the SHA-256 of their full
serialized contents. Expansion checks every reference and reconstructs
the ordinary archive byte for byte. It does not replace the exact
mathematical replayer.

```sh
R=xilon_omitted_round17
mkdir -p "$R/work"
cat "$R"/certificates/verified-proof-pool.xz.part-* > /tmp/round17-pool.xz
python3 "$R"/proof_pool17.py expand /tmp/round17-pool.xz /tmp/round17-families.xz
python3 "$R"/replay17.py /tmp/replay17.xz /tmp/round17-families.xz
cmp /tmp/replay17.xz /tmp/round17-families.xz
python3 "$R"/remaining17.py /tmp/round17-families.xz
python3 "$R"/test_windows17.py
```

The registry still only concerns the eleven-operation inventory.
