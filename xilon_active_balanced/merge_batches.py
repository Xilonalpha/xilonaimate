"""Combine the disjoint, independently replayed complete batches."""
import argparse,json
from pathlib import Path
from round20 import scope,PREVIOUS
import combine_receipts as tools

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('batches',type=Path,nargs='+')
    p=a.parse_args()
    tools.scope=scope;tools.PREVIOUS=PREVIOUS
    q=tools.combine(p.batches,p.out)
    q['dyadic_barrier_leaves']=sum(json.loads(f.with_suffix('.receipt').read_bytes())['dyadic_barrier_leaves'] for f in p.batches)
    print(json.dumps(q,indent=2,sort_keys=True))
