"""Combine exact prefix cells of an isolated common-minor run."""
import argparse,json,lzma
from collections import defaultdict,Counter
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from search16 import add,get,read,structural
from shared_copy18 import options,targets
from compose17 import snapshots
from local_compose18 import feed
def seed(F,C,q):
    p=q.get('profile')
    if p=='shared-copy-cell':
        k=key(q);z=tuple(q['window'])
        add(C,(k,z),q)
    elif p not in ('sorted-cell','descending-cell'):add(F,key(q),q)
    for x in q.get('children',[]):seed(F,C,x)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='+',required=True);a.add_argument('--history',action='store_true');o=a.parse_args()
    I,*_=inputs();F={};C={};E=set();S={};N=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for g,j in sorted(set(I)-E):
        L=[(w,targets(g,j,w)) for w in options(g)]
        if L:
            S[g,j]=L;N.update(k for _,Q in L for k in Q)
    for k in N:
        q=structural(k)
        if q:add(F,k,q)
    if o.history:read(F,N-F.keys(),ROOT/'xilon_omitted_round15/work/final.xz')
    for p in [ROOT/'xilon_omitted_round16/work/final.xz',ROOT/'xilon_omitted_round17/work/final.xz',*o.exclude]:
        with lzma.open(p,'rt') as f:
            for l in f:seed(F,C,json.loads(l))
    for p in sorted(WORK.glob('common-copy-*.jsonl')):
        for q in snapshots([p]):
            # 3000 started before the two independent window domains were separated.
            if q['mixed'] and '-3000-' in p.name:continue
            seed(F,C,q)
    Z={};M=Counter()
    for (g,j),L in S.items():
        P=[]
        for w,Q in L:
            a,c=w;B=[]
            for k in Q:
                t,r=k;u=(k,(a,min(c,len(t))))
                x,y=F.get(k),C.get(u)
                if x is None and y is None:break
                B.append((F,k) if y is None or x is not None and x[0]<=y[0] else (C,u))
            else:
                N0=sum(B0[s][0] for B0,s in B)
                P.append((N0,w,B))
        if not P:continue
        n,w,B=min(P,key=lambda x:x[:2])
        m=I[g,j];Z[g,j]=dict(head=g,first=j,multiplicity=m,status='closed',profile='shared-copy-cover',window=w,children=[get(B0,s) for B0,s in B],nodes=n)
        M[len(B)]+=m
    with lzma.open(WORK/'common-copy-closed.xz','wt',preset=3) as f:
        for k,r in sorted(Z.items()):f.write(json.dumps(r,separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(M.values()),branch_lengths=dict(M)),flush=True)
