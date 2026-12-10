"""Combine independently replayed and disjoint ten-case proof batches."""
import argparse,json
from collections import Counter
from pathlib import Path
import replay_ten
import combine_receipts

def combine(batches,out):
    combine_receipts.scope=replay_ten.scope
    combine_receipts.PREVIOUS=replay_ten.PREVIOUS
    q=combine_receipts.combine(batches,out)
    A=[json.loads(p.with_suffix('.receipt').read_bytes()) for p in batches]
    N=Counter()
    for a in A:N.update(a['new_rules'])
    for k in ('dyadic_barrier_leaves','relative_covers','relative_inner_nodes',
              'relative_phase_pair_leaves','relative_dyadic_barrier_leaves',
              'relative_partial_cells','relative_certified_arms'):
        q[k]=sum(a[k] for a in A)
    q['new_rules']=dict(N)
    q['batches']=[dict(sha256=a['delta_archive'],new_ids_sha256=a['new_ids_sha256'],
                       graphs=a['certified']) for a in A]
    return q
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('batches',type=Path,nargs='+')
    p=a.parse_args();print(json.dumps(combine(p.batches,p.out),indent=2,sort_keys=True))
