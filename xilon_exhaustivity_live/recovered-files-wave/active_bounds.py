"""Recompute quotient-induced improvements in the separately active register."""
from collections import Counter
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'xilon_sorted_rises'))
from binomial_quotient import checked_cap,fast_cap


def recompute():
    D=ROOT/'xilon_sorted_rises'
    A=json.loads((ROOT/'xilon_proof_engine'/'cumulative'/'receipt.json').read_text())['upper_by_id']
    for f in ('receipt.json','batch-receipt.json','mass-receipt-2.json'):
        for i in json.loads((D/f).read_text())['newly_proved_ids']:A.pop(i,None)
    if len(A)!=74:raise ValueError('unexpected active source registry')
    changes={}
    for i,w in A.items():
        key,c=i.rsplit(':',1)
        g=tuple(map(tuple,json.loads(key))); j=int(c)+1
        q=checked_cap(g,j)
        if q!=fast_cap(g,j):raise ValueError('quotient checks disagree')
        if q<w:changes[i]=dict(previous=w,upper=q)
    effective={i:min(A[i],changes.get(i,{}).get('upper',A[i])) for i in A}
    return dict(schema='xilon.quotient.active.v1',active_source=len(A),
                improved=len(changes),new_full_closures=sum(w<=512 for w in effective.values()),
                previous_best=min(A.values()),best_upper=min(effective.values()),improved_bounds=changes)


if __name__=='__main__':print(json.dumps(recompute(),indent=2,sort_keys=True))
