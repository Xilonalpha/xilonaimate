# XILONAI priority audit: operand phases, gap, and the 7/8 construction

Audit date: 2026-12-10. This note distinguishes a prior endpoint,
a prior labelled construction, a derivable consequence, and
an exact labelled classification. It does not claim priority.

## Findings by claim

| Claim | Assessment |
| --- | --- |
| The numerical seed 575 and numerical family `575 Q_t` | Prior/derivable. Flammenkamp's 1991 class 135 includes 575. The classical product-chain construction immediately gives the disjoint-copy numerical family from that seed. |
| Obtaining (7/8) in the specific first-rise class `(t,t-2)` | The XILON labelled seed makes this a valid consequence of the classical product construction. The old representative of 575 does not realize the necessary tags. Do not market the lifted family as a new mathematical method or as a uniform upper bound. |
| Coarse deficit-one gap bound | Already follows by combining Thurber's carry identity with the compulsory leading carry path. |
| Sharp gap spectrum at the first non-immediate-doubling rise, with actual operands from the same or consecutive phases | No equivalent theorem identified in the primary sources reviewed. Source catalogues cannot give it by endpoint matching alone. Full labelled expansion with the first-rise and phase predicates is the outstanding priority check, not settled novelty. |
| Exact maxima 7,14,28 in phases `(t,t-2)` for `t=3,4,5` | Endpoint witnesses overlap prior catalogues. The exact maxima are for a restricted labelled class, not maxima over the endpoint catalogues. The computational proof and comparison do not establish priority. |
| Affine exponents, binary carries and finite cases | Established tools. The portable box bound and the specific predicates in the XILON proof are distinguishable from the sources examined; do not claim the general idea of exact affine carry cells or compressed doubling schedules as new. |

## Direct crosswalk

The released [three-step](https://additionchains.com/3.txt),
[four-step](https://additionchains.com/4_r.txt), and
[five-step, 28 ones](https://additionchains.com/5r_b28.txt.gz)
files contain the following endpoints already:

| Endpoint | Clift file | Row |
| --- | --- | --- |
| 575 | 3.txt | 117 |
| 2619 | 3.txt | 105 |
| 589375, also `575(1+2^10)` | 4_r.txt | 35679 |
| 618005069375, the next separated lift | 5r_b28.txt.gz | 2691 |
| 39093748429775, the separate phase-five maximizer | 5r_b28.txt.gz | 21060 |

The original [Flammenkamp DVI](https://wwwhomes.uni-bielefeld.de/achim/adds.dvi)
and [author's labelled table](https://wwwhomes.uni-bielefeld.de/achim/minimal_3_step_chains.txt)
give **more** than endpoint membership:

* Class 135 at `p=9,q=3` gives 575. The representative
  reaches 82 by `49+33`, its first nonliteral rise; the
  operand phases there are 2 and 1 and the gap is 0.
  This is prior evidence for that low-phase case. At 575 its
  operands are `460+115`, both phase 3, and it is not the
  first rise of this type. XILON's `495+80` is a first rise
  with phases 3 and 1.
* Class 141 at `p=9,q=5,r=3` (printed appendix p. 104)
  gives 637. Its first nonliteral rise is `429+208` with
  seven ones, phases (3,2) and gap 1: a **prior labelled
  witness** for the consecutive-phase case, not just
  an endpoint match.
* Class 143 at `p=11,q=4` gives 2619. Its representative
  ends with `1746+873`, a first nonliteral rise with
  both operands phase 3, gap 1. XILON's `1755+864`
  has consecutive phases. These distinctions already
  occur among shortest chains: seven ones need at least
  three small steps by the classical low-phase bounds.

The all-phase numerical family `575 Q_t` follows using
the already known endpoint and the [product construction
in Brauer (1939), pp. 735–737](https://wwwhomes.uni-bielefeld.de/achim/Brauer_on_addition_chains_1939.pdf).
This does not transfer the *specified operand history*
of the XILON witness to the historical representative.

## Why reduced endpoints and even a reduced graph are insufficient

The two chains below both have endpoint 35, three ones, length
seven, and two small steps. Each last step is its first
nonliteral rise, and both actual operand phases are (2,1):

    1,2,4,5,10,20,25,35      25=20+5,  35=25+10, gap 1
    1,2,4,5,10,20,30,35      30=20+10, 35=30+5,  gap 2

Under Clift's §4 deletion of single-use vertices, each has the
same reduced dependency multigraph, written with multiplicities:

    2  <- 1,1
    5  <- 1,2,2
    10 <- 5,5
    35 <- 5,10,10,10

Thus the reduced graph may *support* computing the possible
gaps through all permitted expansions; it cannot prescribe which
gap is present. Retain the selected parents, legal chronological
order, and the distinction between an immediate double, a small
step and a nonliteral rise. Checking shortestness alone does
not fix this: both chains are shortest.

## Original works and logical dependencies

1. [Thurber (1973), *The Scholz–Brauer problem on addition
   chains*](https://msp.org/pjm/1973/49-1/pjm-v49-n1-p25-p.pdf):
   Lemma 1 is the exact weight/carry identity. Lemmas 3–4
   already relate leading levels and step counts. Theorem 1
   excludes nine ones at three small steps, and the associated
   classifications concern endpoint shapes. Theorem 2 is a
   different seven-bit family for doubling stability. Combining
   Lemma 1 and an obligatory leading carry path gives only
   `g+1 <= 2^j+1-e_A-e_R` at deficit one and phases `(t,j)`
   under the prefix budgets, not the sharp XILON same-phase
   and consecutive-phase spectra.
2. [Flammenkamp (1991), *Drei Beiträge zur diskreten
   Mathematik*](https://wwwhomes.uni-bielefeld.de/achim/adds.dvi):
   pp. 12–19 already encode affine bit positions, matched
   exponents, carries, integer feasibility, and endpoint
   simplification; pp. 21–22 explicitly explain the distinction
   between endpoint forms and shortest labelled representatives.
   The appendix and author's table provide the crosswalk above.
3. [Clift (2011), *Calculating optimal addition
   chains*](https://link.springer.com/article/10.1007/s00607-010-0118-8):
   §2 defines the chain phase and differences, big/small
   steps and actual parent maps. §§3–4 give DAG path counts,
   reduction and expansion. §§5–10 exploit optimal-chain
   representatives and search rules. Endpoint-preservation is
   not preservation of the first-rise labels (example above).
4. [Thurber–Clift (2021), *Addition chains, vector chains,
   and efficient computation*](https://doi.org/10.1016/j.disc.2020.112200):
   §3 unwinds the chosen sums into vectors. §5.2/Table 2
   classifies coefficient vectors at a low small-step budget;
   §§4,6,7 give pruning bounds for efficient minimal-chain
   search. These are related encodings and bounds, not a
   first-rise Hamming classification.
5. [Clift's global Lean proof guide](https://github.com/NeillClift/knuth-stolarsky/blob/main/PROOF-GUIDE.md)
   addresses the overall Hamming inequality, not the labelled
   gap spectrum: it allows the weights below saturation which
   this audit studies. [Masierak (2026), §5 and supplements
   S1, S5–S7](https://arxiv.org/abs/2611.37265) is related
   prior work on compressed doubling runs, sparse carry
   arithmetic and symbolic reuse of these catalogues.
   Its target is shortest-chain stabilization under repeated
   doubling, not the first rise with designated parents.

## What was and was not exhaustively audited

Clift's [index](https://additionchains.com/SmallStepEnumeration.html),
[four-step methodology](https://additionchains.com/FourSmallStep.html)
and [five-step methodology](https://additionchains.com/FiveSmallStep.html)
publish normalized endpoint supports and constraints after
removing overlaps. The intermediate derivative objects used
in generating the catalogues can retain parent labels.
All 27 public gzip files were read through the end of their gzip
streams and checked at the record level. The total is 51,249,608
endpoint records, matching the author's count. The 3-step and 4-step
files were also read in full (150 and 40,206 records, respectively).
The manifest records the SHA256 of each uncompressed file.
All 784,262 rows in the 28-bit five-step bin were additionally
evaluated for the two listed witness memberships. Each matches
exactly one published cell. All 2,415 fourteen-bit four-step
cells were evaluated for 589375 and give exactly one match.
For the other cells the audit checks the format and count, not
every parameter's integer solutions or labelled expansions.

The public index does not release the unreduced 147 GB generation
log or a tagged crosswalk to the endpoint cells. No endpoint scan
can be counted as replay of the original labelled generator or
as closure of bibliographic priority.

    python3 xilon_equality/priority_catalog_scan.py 3.txt 4_r.txt 5r_b*.txt.gz

For the exact phase-four/five target weights, shortestness is
not the main obstacle: a candidate above 8/16 ones would
already need at least 4/5 small steps, using the older
weight caps. The obstacle is retaining *all relevant
labelled realizations* instead of one endpoint cover.
For arbitrary lower weights, shortest-chain scope is a
further restriction. Mathematically the relevant next
audit is to use or reconstruct an exhaustive labelled
generator, prove that all pruning preserves the queried
predicates, and compare exact feasible `(t,j,g,d)` classes.
Absence of a published equivalent in these checked
sources is not evidence that no equivalent exists.

Independent bounded replay (not a proof of priority):
at `B<=2500` the labelled audit for up to three
small phases counted 159,238 admissible prefixes.
For phase 3 and output weight 7 it found same-phase
gaps 1,2; consecutive-phase gaps 0,1; and only gap 2
for phases (3,1). This agrees with the XILON scopes
without substituting a search bound for a proof.

Reproduce the two reduced-graph expansions and the historical labels:

    python3 xilon_equality/priority_witness_audit.py
