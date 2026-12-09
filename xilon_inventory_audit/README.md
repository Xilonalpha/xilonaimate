# Independent audit of the reduced-topology generator

Two algorithms enumerate **all chronological live parent-pair DAGs above
formal weight 512** for a specified number of reduced operations. This is
a necessary-condition superset, not a census of realizable chains and not
a claim that missing candidates escaped all old filters.

Forward: record unused vertices and each formal weight. With R steps left,
there are only 2R parent slots for the unused vertices and R-1 newly created
nonfinal vertices. The largest weight can at most double each step. Prune
only when one of these necessary bounds fails. Reverse: expand a needed
vertex into its two parents, retaining multiplicities. At level i the
exact final weight is the remaining weighted sum of the formal weights of
vertices 0 through i, each bounded by 2^j at vertex j. A zero multiplicity
at an expanded vertex would make it dead. At the root the bound equals
the exact final weight. The implementations compare entire annotated sets
through 11 steps (and counts at 12 steps with the optional flag).

| Reduced steps | Live topologies with formal weight above 512 |
|--:|--:|
| 9 | 0 |
| 10 | 110 |
| 11 | 16,055 |
| 12 | 1,904,504 |

The zero count at nine operations also follows directly from the bound
2^9 = 512. At ten reduced operations any topology that could exceed
512 must use the latest reduced vertex in every addition: omitting it at
operation i gives a formal weight of at most 2^(i-1), and the previous peak
is already bounded by 2^(i-1). The remaining operations can at most double
the bound each time, yielding at most 512. In a realization of a topology
that does use the latest reduced vertex, the latest operand copy must be
the current peak: if not, both operands are at most half the peak when
a doubling ran, and in the absence of a doubling there is only one copy
of that latest vertex. This proves a structural restriction for the
ten-operation class, not the desired binary-weight bound for it.

The imported database has 12,194 of the 16,055 eleven-step topologies and
39,198 of the 144,495 raw topology/colour pairs with the second rise fixed
at the last step. The subtraction is **105,297**, not a count of realizable
missing cases. The database starts the candidate first rise at operation 2:
the first reduced operation simply sums two distinct powers of two.
Without a proof that the second rise can be fixed at the last operation,
there are 45 raw colour assignments at size 11 rather than nine.

The replay also constructs one concrete strictly increasing chain with
nine small steps, eleven reduced operations, two rises at 7 and 11,
formal weight 576 and actual weight 16. Its topology is absent from the
raw SQLite database. This shows that formal weight and live chronology
alone do not explain all omissions; the witness is **not** a counterexample
and does not prove that the absent topology cannot be safely pruned. A second,
odd witness has endpoint 276,987,681, actual weight 12, and formal weight 528;
its also-absent topology has rises at 6 and 11. Neither witness asserts that
the exhibited chain is shortest.

Every shortest chain uses each nonfinal vertex; an unused nonfinal vertex
can be removed to obtain a shorter chain for the same value. Arbitrary
chains with exactly nine small steps need not have this irredundancy so
removing dead vertices cannot silently preserve their small-step count.

Input: `XILONAI/xilon411/checkpoint410.sqlite` within the
[original reproduction archive](https://github.com/Xilonalpha/xilonaimate/blob/817f9bdcee03c2fbf1f0aa29661d30f1ad21aa10/artifacts/XILONAI_intrari_reproducere.zip),
opened read-only. The SQLite SHA-256 is
`fab3569d91067f4bceaf6b08d5b6e31e7996bbd89c7e0a5cfbed350784acd6ba`.

```sh
python3 xilon_inventory_audit/verify.py /path/to/checkpoint410.sqlite --long
```

Literature consulted for context: [Thurber, *Efficient Generation of
Minimal Length Addition Chains*](https://doi.org/10.1137/S0097539795295663)
and [McKay, *Isomorph-Free Exhaustive Generation*](https://users.cecs.anu.edu.au/~bdm/papers/orderly.pdf).
No theorem from either is used in the above pruning rules.
