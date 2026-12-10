# Joint limits for the physical retained runs

This extends the [prior exact run sieve](../xilon_omitted_reconcile/RETAINED-RUNS.md).
It does not use Clift's result, or count these profiles as omitted DAG
configurations. For literature context, see [Thurber's addition-chain
paper](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf).

## Joint growth and coefficient mass

Start a run at peak (P), write its values in units (P/2), and
represent subsequent values as positive integer linear combinations
of (P) and a separate basis symbol for each occurrence that reads
below (P). Giving different symbols to repeated reads is harmless:
they may represent equal values. Each root has coefficient mass one
and Hamming weight no greater than the maximum already bounded before
the run. An injection reads at most one below-peak operand because
two operands from below (P) are at most (P/2) and cannot exceed
the current peak when added.

The first retained operation necessarily injects a below-peak operand.
The two starting height bounds are ((2,3)), and the corresponding
coefficient-mass bounds are ((1,2)). At an ordinary step the latest
element cannot be used twice: it would be a literal doubling. The
chronological upper bounds therefore give ((a,b)\mapsto(b,a+b))
on each pair, including coefficient mass. Earlier operands can be
used twice, which is covered because (2a\le a+b). At an injection,
height and coefficient mass both follow ((a,b)\mapsto(b,b+1)).
These are joint bounds for each sequence of occurrence types.
Dominated states with the same run length and injection count may
be deleted. Neither the old independent (2^k) mass maximum nor an
incompatible growth maximum is needed.

## Birth times and the first run

For lengths through 19, enumerate the local injection positions only.
Carry individual coefficient caps; at a new injection introduce one
root whose previous coefficient is zero and current coefficient is
one. Independently compute the same caps by back-propagating the two
multipliers in the recurrence. If a root's coefficient upper bound
is (u), it cannot have more than (lfloor\log_2(u+1)\rfloor) bits.
The required mass for increasing its coefficient weight from (j)
to (j+1) is at least (2^j). Greedy assignment of the least-cost
available increments yields an upper weight using both the total
mass and the individual caps. The independent computation collects
and sorts these costs explicitly.

The physical first run has only powers of two before it. It is
therefore possible to distinguish a read of (P/2), assigned to the
same symbolic root as (P=2(P/2)), from a read of any older value,
whose height is at most (P/4). Using integer units (P/4), the
latter adds at most one to the peak, while the former adds exactly
two and introduces no new root. For first-run lengths through 11,
enumerate ordinary, same-root, and older-root occurrence types;
otherwise fall back to the general budget. Since the partitions
are unordered, try every distinct part as the first run. This gives
a second safe upper bound on the same profile. Intersect the two
bounds pointwise, without adding overlapping exclusions.

## Result and replay

Of the exact 22,830 unordered profiles for lengths 12–29, 9,960
remain proved impossible, **546** have weight at most 512, and
12,324 remain open under this sieve. The previous sieve certified
63 weight-bounded profiles. The general upper bound for a shortest
chain with nine small steps remains **28**, not 11. No graph registry
count is adjusted using these profile counts.

```sh
cd xilon_omitted_round2
python3 joint_runs.py --check run-receipt.json | cmp - run-receipt.json
python3 shape_runs.py --depth 19 --check shape-receipt.json | cmp - shape-receipt.json
python3 first_run.py --check first-receipt.json | cmp - first-receipt.json
python3 coupled_profiles.py --check coupled-receipt.json | cmp - coupled-receipt.json
```
