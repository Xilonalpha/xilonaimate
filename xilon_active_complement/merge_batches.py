"""Combine complete, disjoint batches after independent replay."""
import argparse,json
from pathlib import Path
from round14 import scope,PREVIOUS
import combine_receipts as tools

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('batches',type=Path,nargs='+')
    p=a.parse_args()
    tools.scope=scope;tools.PREVIOUS=PREVIOUS
    q=tools.combine(p.batches,p.out)
    objects=[json.loads(f.with_suffix('.receipt').read_bytes()) for f in p.batches]
    for k in ('dyadic_barrier_leaves','relative_covers','relative_inner_nodes',
              'relative_phase_pair_leaves','relative_dyadic_barrier_leaves',
              'relative_partial_cells','relative_certified_arms'):
        q[k]=sum(a[k] for a in objects)
    print(json.dumps(q,indent=2,sort_keys=True))
