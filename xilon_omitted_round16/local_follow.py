"""Recombine already materialized child proofs with new exact candidates."""
import argparse,json,lzma
from pathlib import Path
from scope16 import inputs,key
from search16 import add,get,structural,strategies
from suffix_cover import independently

def feed(F,q):
    if q.get('profile')=='suffix-cover':
        for c in q['children']:feed(F,c)
    elif q.get('status')=='closed':add(F,key(q),q)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('paths',type=Path,nargs='+');a.add_argument('--exclude',type=Path,nargs='*',default=[]);o=a.parse_args()
    I,*_=inputs();F={};E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for p in o.paths:
        with lzma.open(p,'rt') as f:
            for l in f:feed(F,json.loads(l))
    Z={};C={}
    for k in sorted(I.keys()-E):
        g,j=k;m=I[k]
        if k in F:
            q=get(F,k);q['multiplicity']=m;Z[k]=q;continue
        L=[]
        for w,Q in strategies(g,j):
            if k in Q or len(Q)>10:continue
            for b in Q:
                if b not in F and b not in C:C[b]=structural(b)
                if b not in F and C[b]:add(F,b,C[b])
                if b not in F:break
            else:L.append((sum(F[b][0] for b in Q),w,Q))
        if not L:continue
        n,w,Q=min(L)
        if independently(g,j,w)!=Q:raise ValueError('bad candidate geometry')
        Z[k]=dict(head=g,first=j,multiplicity=m,status='candidate',profile='suffix-cover',witness=w,children=[get(F,b) for b in Q],nodes=n)
    with lzma.open(o.out,'wt',preset=3) as f:
        for q in Z.values():f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(I[k] for k in Z)))
