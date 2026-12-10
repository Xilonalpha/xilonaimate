# Finishing the omitted seven-operation head layer

The compressed proof records are independent additions to the previous
two-rise inventory checkpoint, not a reduction of the historical
74-case register. The verifier checks the SHA-256 and exact membership
of the older archives against the previous replay receipt, then replays
the new branches itself and rejects duplicates. To replay prior
arithmetic too, run the [previous audit](../next-wave/README.md) first.

## Strengthened ordered geometry

Let B_i be all consecutive doublings before retained base A_i,
and U_i=A_i/2^B_i. Every attained sequence has U_(i+1)>U_i:
the new base is strictly larger than the preceding block peak,
and dividing these two integers by the same power of two gives
exactly U_(i+1) and U_i. This normalization works with nonlatest
major sources for the reason proved in the [family theorem](../../xilon_sorted_rises/FAMILY-HEADS.md).

At row i the retained recurrence is U_(i+1)=U_p+2^(-g_i)U_q.
If an earlier row h has both source indices at least as large as
the corresponding indices of row i, then g_i<g_h. Otherwise each
summand of the earlier normalized output is at least as large as
the corresponding later summand, contradicting strict chronology.
The checker reconstructs g_i-g_h<=-1 as an exact integer row.

Also, the smallest possible gap at row i is bounded below by
the number of compulsory doubling blocks after its minor source q
and through block i. This follows by writing the gap as
B_(i+1)-(B_q+u) and bounding u by the number of copies in block q.
Every block used for both operands by its immediate retained successor
must contain at least one doubling. This yields exact lower-bound
rows; it assumes no upper bound on the gaps.

The independent checker reconstructs these inequalities whenever
a record requests the ordered profile. Old relaxed certificates
do not assume them. The 900 deterministic realizable-chain simulations
validate row construction but are not used in the arithmetic proof.
The background comparison is [Thurber and Clift (2021)](https://doi.org/10.1016/j.disc.2020.112200);
no external result on Knuth–Stolarsky is a premise.

## Reproduce

Regenerate the v2 omitted manifest by the parent audit; the commands here
assume /tmp/ks-omitted.jsonl. From the repository root:

    E=xilon_exhaustivity_live
    D=xilon_sorted_rises/mass_data/continued
    V="$E/third-wave"
    cat "$D"/family-heads.xz.part-* > /tmp/ks-old-weak.xz
    cat "$E"/next-wave/heads.xz.part-* > /tmp/ks-old-next.xz
    cat "$E"/next-wave/len7.xz.part-* > /tmp/ks-old-seven.xz
    for A in len7_retries len8 ordered; do
      cat "$V"/"$A".xz.part-* > "/tmp/ks-$A.xz"
    done
    python3 "$E"/third_wave.py /tmp/ks-omitted.jsonl "$E"/next-wave/receipt.json \
      --old "$E"/strict-heads.xz /tmp/ks-old-weak.xz /tmp/ks-old-next.xz /tmp/ks-old-seven.xz \
      --new /tmp/ks-len7_retries.xz /tmp/ks-len8.xz /tmp/ks-ordered.xz |
      cmp - "$V"/receipt.json
    (cd xilon_sorted_rises && python3 -m unittest -q test_family_profiles)

Only the separate eleven-retained-operation omitted inventory has
changed; finishing an early head layer is not a proof of the full
nine-small-step case.
