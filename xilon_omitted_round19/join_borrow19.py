"""Close complete phase-label covers for copy-preserving pure runs."""
import argparse,json,lzma
from collections import Counter
from pathlib import Path
from scope19 import ROOT,WORK,inputs,key
from compose17 import snapshots
from borrow_window19 import plans,placements
from local_compose18 import feed
from search16 import add,get,read

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--tag',default='');a.add_argument('--history',action='store_true');a.add_argument('--local-only',action='store_true');o=a.parse_args()
    I,*_=inputs();F={};V={};S={};E=set();D=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for p in ([] if o.local_only else [ROOT/'xilon_omitted_round17/work/final.xz',ROOT/'xilon_omitted_round18/work/final.xz'])+o.exclude:
        with lzma.open(p,'rt') as f:
            for l in f:feed(F,V,json.loads(l))
    for q in snapshots(sorted(WORK.glob('borrow-cell-*.jsonl'))):add(S,(key(q),tuple(q['window'])),q)
    for q in snapshots(sorted(WORK.glob('sum-copy-*.jsonl'))+sorted(WORK.glob('sum-hybrid-*.jsonl'))+sorted(WORK.glob('cycle-copy-*.jsonl'))+sorted(WORK.glob('resumed-*.jsonl'))):
        k=key(q)
        if k not in I or q['multiplicity']!=I[k]:raise ValueError('bad direct scope')
        add(F,k,q);D.add(k)
    W=set(I)-E
    if o.history:
        N={(g,k) for g,j in W for w in plans(g,j) for k in placements(g,j,w)}
        read(F,N-F.keys(),ROOT/'xilon_omitted_round15/work/final.xz')
        D.update(F.keys()&W)
    X={};C=Counter()
    for g,j in sorted(W):
        k=g,j;m=I[k]
        if k in D:
            q=get(F,k);q['multiplicity']=m
        else:
            B=[]
            for w in plans(g,j):
                K=[(g,r) for r in placements(g,j,w)]
                L=[]
                for v in K:
                    t=(v,tuple(w));a,b=F.get(v),S.get(t)
                    if a is None and b is None:break
                    L.append((a[0],F,v) if b is None or a is not None and a[0]<=b[0] else (b[0],S,t))
                else:B.append((sum(x[0] for x in L),w,L))
            if not B:continue
            u,w,L=min(B,key=lambda q:q[:2])
            q=dict(head=g,first=j,multiplicity=m,status='closed',profile='borrow-cover',window=w,nodes=u,children=[get(R,t) for _,R,t in L])
        X[k]=q;C[q['profile']]+=m
    with lzma.open(WORK/f'{o.tag}combined.xz','wt',preset=3) as f:
        for k,r in sorted(X.items()):f.write(json.dumps(r,separators=(',',':'))+'\n')
    print(dict(heads=len(X),configurations=sum(C.values()),profiles=dict(C),conditional_sources=len(S)),flush=True)
