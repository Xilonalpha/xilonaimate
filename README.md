# XILONAI: A partial result at nine small steps

**Research snapshot · 9 December 2026 · Xilonalpha**

XILONAI studies the Knuth–Stolarsky conjecture for addition chains. We prove a sharp 512-bit bound at nine effective small steps for a family of products of binary binomials. We also maintain a reproducible ledger for a separate, restricted search over reduced graphs. **The unrestricted nine-small-step case is not settled by this project.**

## The theorem
For positive integers $r_1,\ldots,r_m$, let $P=\prod_i(1+2^{r_i})$ and $R=\sum_i r_i$. Define $s^*=m+R-\lfloor\log_2 P\rfloor$ and let $v(P)$ count binary 1s. If $0\le s^*\le9$, then $v(P)\le2^{s^*}$.
The certificate accounts for arbitrarily large exponents: a monotone upper bound on the normalized product rules out an entire infinite tail at each branch. The verifier uses exact rational arithmetic and does not import the generator or invoke an SMT solver. The case $s^*=9$ has 1,272 certificate nodes. Equality is attained by $P=2^{512}-1=\prod_{j=0}^{8}(1+2^{2^j})$.

## Reproduce the theorem

```sh
cd proof
python3 verify_binomial.py
```

Expected: `total_nodes = 1272`, `m11_nodes = 79`, and a positive control with 524 additions, nine small steps, and 512 binary 1s. Use Python 3.10+ without `-O` (the checks use assertions). See the [technical note](proof/NOTE.md) for the argument and [reproduction guide](REPRODUCE.md) for graph results and archived runs.

## Graph search: a separate result

Within an inventory of 30,639 reduced configurations with **11 operations after deleting consecutive doublings**, the checkpoint records **28,191 exclusions without assuming Clift's reported check through eight**, leaving **2,448**. Under that separate premise, another 8 are excluded, leaving 2,440. The input inventory comes from a historical filter pipeline; the tally is not a census of all nine-small-step chains. A feasible relaxed instance is not a counterexample; a timed-out run is not an exclusion.

The tracked class with a three-power factor and a return to the root is closed (**393/393**). The latest checkpoint verifies **2** more configurations by commuting pure small steps. The 2,448 survivors comprise 2,290 latest-operand and 158 other graphs, including 309 with exactly two mixed additions. See [the certificate manifest and affine-cell pilot](xilon_commute/README.md).

## Scope audit and external proof status

The 30,639 IDs are the remainder of an imported 39,198-row seed after
8,559 historical removals. The latest audit reconciles those ID sets,
but does not certify the seed generator or all historical removals.
The conditional-only count above refers exclusively to the working
30,639-entry ledger. It does not account for dependencies in the
historical filtering. An explicit nine-small-step control with 29
reduced operations is outside the 11-operation seed. See the [coverage
audit](xilon_proof_kernel/COVERAGE.md).

The new [relative-exponent proof kernel](xilon_proof_kernel/README.md)
checks integer branch coverage and exact binary block arithmetic, with
a fully checked small pilot; it adds no exclusions to the current
ledger. [Structural symmetries](xilon_proof_kernel/SYMMETRIES.md) documents
1,271 chronological parent skeletons, a root-copy symmetry, guarded
commutation, and the precise conditions for sharing prefix proofs.

In a separate development on 9 December 2026, [Neill Clift announced
a proof of the general conjecture](https://additionchains.com/#knuth-stolarsky-conjecture).
There is a [public Lean submission](https://github.com/lefttosolve2/open-math-agents/pull/240045)
and a [pinned theorem source](https://github.com/NeillClift/open-math-agents/blob/554e0aca60b41334032a737a14f9c8daa82a2a4f/research/knuth-stolarsky/lean/KnuthStolarsky.lean).
The authors report toolchain and kernel checks; XILONAI has not
independently replayed the general proof. The announcement and proof
are not attributed to XILONAI.

The [external replay workspace](xilon_external_replay/README.md)
contains the formal specializations and two independent classifiers:
2,290 of the 2,448 open configurations are covered by the star-chain
transfer argument, **conditional on replay of the external theorem**.
See [replay status](xilon_external_replay/STATUS.md) for what has actually
been checked. The [shared pure prefix profile pilot](xilon_prefix_profiles/README.md)
adds rigorous reusable constraints, but does not add exclusions.

## Prior work and attribution

* Neill Clift, [Addition Chains](https://additionchains.com/): background and reported computational check through eight small steps.
* Neill Clift, [2023 formulation of the binary-product subproblem](https://mathoverflow.net/questions/456657/can-the-ideas-of-convex-optimization-be-used-to-prove-a-bound).
* Edward G. Thurber, [The Scholz–Brauer problem on addition chains](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf), Pacific J. Math. 49 (1973): 229–242.

This is a research note with computational certificates, not a peer-reviewed publication or a confirmed priority claim.

## Independent checkpoint: separate historical audit

The [independent register](xilon_independent/README.md) remains at **2,448**.
The [historical provenance replay](xilon_history_audit/README.md) independently
recertifies 2,249 of 8,559 earlier removals without prefix assumptions. The
[independent topology audit](xilon_inventory_audit/README.md) supplies a
reproducible superseding census for its stated abstract model and concrete
witnesses absent from the raw seed. The [certificate generator pilot](xilon_certify_cells/README.md)
produces exactly checked control trees, not new live-register exclusions.
Clift's results remain separate and are not premises of this project.

## Certified ten-operation class

The [family-transfer proof](xilon_family_transfer/README.md) independently
establishes the sharp bound of **512 binary ones** for increasing chains
with nine small steps and at most ten nonconsecutive-doubling operations.
All 990 required coloured cases replay. This does not settle the unrestricted
nine-small-step case and does not change the separate eleven-operation ledger.

## First eleven-operation transfer from the ten-operation theorem

[18 independently verified exclusions](xilon_two_rise/README.md) reduce the
filtered eleven-operation register from 2,448 to **2,430**. The first rise is
bounded by XILONAI's ten-operation result; the second is checked with exact
binary carries. The unrestricted nine-small-step assertion remains open
within this project.

## Larger independent register sweep

The [latest replay](xilon_mass_sweep/README.md) verifies **23 further
exclusions**, reducing the filtered eleven-operation register from 2,430 to
**2,407**. The separate algebraic audit identifies 108 terminal polynomial
families but does not close them by grouping alone. The sharp ten-operation
theorem and the scope of the general assertion are unchanged.

## Universal two-rise family proof

[Eight terminal families are now independently certified](xilon_universal_families/README.md),
including the largest family of 364 IDs. The new proofs exclude **1,049**
previously open configurations and leave **1,358** in the filtered
eleven-operation register. This does not certify inventory exhaustivity
or prove the unrestricted nine-small-step assertion.

## All registered latest-parent cases closed

The [second universal-family replay](xilon_universal_families/continuation/README.md)
certifies **1,200** further configurations in 100 terminal families.
The filtered eleven-operation register now contains **158** unresolved IDs;
each has exactly one retained addition that does not read the latest
reduced vertex. This does not close the whole eleven-operation class or
the unrestricted nine-small-step assertion.

## First non-latest family exclusions

A [local ordering lemma](xilon_one_skip/README.md) rules out **71**
previously open one-omission IDs independently, leaving **87** in the
filtered eleven-operation register. This does not close the unrestricted
class or the general conjecture.
