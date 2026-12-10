"""Reproduce the deeper trials on six near-complete case trees."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from resume import ROOT,unpack,records,pending,symmetry,augmenter
from engine import replay,solve


def open_count(p):
    stack=[p]; n=0
    while stack:
        z=stack.pop()
        if z[0]=='pending':n+=1
        elif z[0]=='split':stack.extend(z[-2:])
    return n


def main(a):
    rows,old,seeds=records(a)
    current={(x['id'],x['path']):x['proof'] for x in unpack(a.delta)}
    by=defaultdict(list)
    for (i,path),p in current.items():
        n=open_count(p)
        if n:by[i].append((n,path))
    selection=sorted((len(L),sum(n for n,p in L),i) for i,L in by.items())[:6]
    for k,(_,_,i) in enumerate(selection):
        if not a.offset<=k<a.offset+a.count:continue
        g,j=rows[i];_,sym=symmetry(g,j);aug=augmenter(g,j,a.threshold)
        for path,raw in pending(g,j,old[i]):
            if not open_count(current[i,path]):continue
            t,n=solve(g,j,a.threshold,seeds[i],a.nodes,root=raw+sym,augment=aug,guidance=True)
            result=replay(g,j,a.threshold,t,root=raw+sym,augment=aug)
            print(json.dumps(dict(id=i,path=path,proof=t,nodes=n,stats=result),separators=(',',':')),flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,default=ROOT/'xilon_one_skip'/'root-receipt.json')
    a.add_argument('--base',type=Path,default=ROOT/'xilon_proof_engine'/'frontier-512.jsonl.gz')
    a.add_argument('--witnesses',type=Path,default=ROOT/'xilon_proof_engine'/'incumbents.jsonl.gz')
    a.add_argument('--delta',type=Path,default=ROOT/'xilon_proof_resume'/'delta.jsonl.gz')
    a.add_argument('--threshold',type=int,default=512)
    a.add_argument('--nodes',type=int,default=500)
    a.add_argument('--offset',type=int,default=0)
    a.add_argument('--count',type=int,default=6)
    main(a.parse_args())
