# The ten-operation class is closed independently

**Theorem.** Every increasing addition chain with exactly nine
small steps and at most ten operations other than consecutive
doublings has terminal binary weight at most 512. The bound is
sharp even with exactly ten such operations. This is a restricted
class, not a proof of the unrestricted nine-small-step assertion.
The 11-operation XILONAI register is unchanged.

This is an XILONAI proof by checked finite certificates with
unbounded exponent tails. The underlying [inventory audit](../xilon_inventory_audit/)
gives two enumeration algorithms. Terminology and context:
[Thurber (1973)](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf)
and [Clift (2011)](https://doi.org/10.1007/s00607-010-0118-8).
No theorem of either author about the binary-weight bound is used;
comparison does not imply a priority claim.

## Reduction to the checked cases

A step is small exactly when the leading binary level does not
increase. Every consecutive doubling (twice the preceding value)
raises that level, so deleting those operations into shift runs
leaves nine small steps. With nine retained operations, expanding
each addition gives at most 2^9 powers of two. With ten retained
operations, any reduced graph with an unused reduced node also has
at most 2^9 terms in its live expansion. At an operation that skips
the immediately preceding reduced node entirely, both parents
have formal weight at most 2^(i-2) at one-based operation i.
The formal-weight peak is therefore at most 2^(i-1) there, and
cannot end above 2^9. Thus only live latest-parent skeletons
above the formal threshold need consideration. Both inventory
enumerators find the same 110 compatible chronological
parent-pair skeletons. The first retained operation adds distinct
powers of two and does not rise; exactly one retained rise is at
one of positions 2 through 10, giving 990 coloured cases.

Use the [normalization and prefix bound](../xilon_one_rise/README.md):
U_0=1 and U_(i+1)=U_i+2^(-g_i)U_(p_i), with the chronology
constraints on the integer gaps g_i. After contracting all
consecutive doublings, the first retained rise occurs at the
least j for which U_j>=2. If its weight is at most 2^(j-1), every
previous vertex has formal weight at most 2^(j-1), and the rest
of the chain yields endpoint weight at most 512 by subadditivity
under addition and invariance under shifts.

## Family transfer and factor guards

Take a source prefix whose terminal case and all its possible
earlier first-rise prefixes are already certified. For any gap
assignment satisfying its full chronology constraints and U_j>=2,
the terminal weight cap holds: either the first rise is terminal,
or the earlier certificate and formal bounds propagate to j.
The source is thus reusable even when the location of earlier
rises is not invariant under a variable relabelling.

A transfer provides a bijection from source gaps to target gaps.
The checker rebuilds both terminal polynomials term by term and
requires exact equality after relabelling. It also checks that the
target lower bounds and Diophantine mixed-gap sums imply the full
source bounds, even if a particular source certificate used a
weaker relaxation. It then applies the source bound to the target.
This uses no conjectural rearrangement of a physical chain.

For the remaining representative trees, factor guards avoid whole
equality branches. If the checker detects a true factor 1+x+y,
setting one gap to zero or equating both gaps gives a factor of
weight at most 2. If it detects a true factor (1+x)(1+y), equating
the gaps gives at most 3 units of weight, because the two middle
terms carry together. The checker multiplies these bounds by
the formal weight of the independently reconstructed cofactor.
Only when this proves the required cap may a zero gap be removed
or a verified non-strict order be made strict. It checks every
remaining branch by the previous exact gap-box rules.

## Reproduce

    xz -dc xilon_gap_domains/base.jsonl.xz > /tmp/ks-base.jsonl
    xz -dc xilon_gap_domains/boxed.jsonl.xz > /tmp/ks-boxes.jsonl
    xz -dc xilon_factor_packets/delta.jsonl.xz > /tmp/ks-packets.jsonl
    xz -dc xilon_family_transfer/stages.jsonl.xz > /tmp/ks-stages.jsonl
    python3 xilon_family_transfer/check.py --base /tmp/ks-base.jsonl --boxed /tmp/ks-boxes.jsonl --boxed /tmp/ks-packets.jsonl --stages --pending /tmp/ks-pending.json /tmp/ks-stages.jsonl
    python3 xilon_family_transfer/sharp.py

Expected: 378 first-rise prefixes covering all 990 coloured
cases, with zero pending, using 12 directly checked additional
representatives and 126 transfers beyond the 842 checkpoint.
The sharpness control is a 1,032-step increasing chain of
binary level 1,023 and weight 512, with ten retained operations.
