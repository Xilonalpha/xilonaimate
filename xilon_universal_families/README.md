# Universal two-rise bounds by pure-tail induction

This is an independent XILONAI proof extension for terminal algebraic
families of latest-parent graphs at eleven reduced operations.
See [the normalized recurrence and digit-count context](../xilon_two_rise/)
and [Clift's Crouton paper](https://www.additionchains.com/crouton.pdf)
for literature comparison. No external proof of Knuth–Stolarsky
is a premise of this work.

## A phase-free induction

Write the terminal normalized value as a positive square-free
polynomial in the dyadic multipliers x_i=2^(-g_i). For each source
polynomial with n variables, the certificate proves:

    U_n >= 4  implies  binary weight(U_n) <= 2^(n-2).

It does not specify the positions of either rise. A pure latest-parent
operation factors the polynomial: U_n=U_(n-1)(1+x_(n-1)).
If the threshold 4 was already reached by U_(n-1), its checked
predecessor proof and digit-weight submultiplicativity give the bound,
because the new binomial has weight at most two. The remaining
certificate checks U_(n-1)<4<=U_n. The separation has no bound on
integer gap sizes; a predecessor certificate is mandatory before
using this rule. This is different from assuming that an arbitrarily
chosen second rise must be the last operation.

The checker verifies every internal split, dyadic endpoint cut,
terminal-polynomial symmetry, and all mixed-gap constraints.
Multiplicative component leaves reconstruct the factor supports
and check their exact Cartesian product. They bound the terminal
weight by multiplying exact component caps. Any binomial-component
bound is checked against the project's own previously reproduced
binomial certificate. The search side can use reverse differentiation
to find all affine gap sensitivities at once; the proof checker
instead evaluates each proposed endpoint directly.

Once a source is certified, the audit reads every eligible ledger
ID and verifies that the bijection preserves the terminal polynomial
exactly, as well as coordinate minima and all mixed-gap constraints.
Preserving intermediate phase polynomials is unnecessary here:
this theorem depends only on the terminal threshold. In particular,
grouping alone never suffices; each credited group needs a completed
terminal source proof.

## Reproduce

Use the preserved 2,448-open CSV from [the reproduction guide](../REPRODUCE.md)
and the [immediately preceding 2,407-open receipt](../xilon_mass_sweep/receipt.json).

    cat xilon_universal_families/certificates-*.xz.part | xz -dc > /tmp/ks-tail-proof.jsonl
    python3 xilon_universal_families/replay_tail.py --ledger /path/to/registru.csv --prior xilon_mass_sweep/receipt.json --out-ledger /tmp/ks-new-ledger.csv --transfers /tmp/ks-tail-map.json /tmp/ks-tail-proof.jsonl
    (cd xilon_universal_families && python3 -m unittest -v test_tail)

The replay excludes only IDs in its receipt and always writes to a
new CSV. The original ledger, source certificates and external
records stay intact. The proof does not settle the non-latest-parent
graphs, unregistered topologies, or the unrestricted nine-small-step
assertion.

## Verified register update

The archive has 47 source proofs in eight terminal families. The
family of 364 IDs is fully covered. Altogether this checkpoint
excludes **1,049 newly verified IDs**, leaving **1,358** from the
preceding 2,407-open register. These are additions to the independent
proof ledger, not the result of relabelling an external theorem.
The source CSV and past checkpoints are unchanged.
