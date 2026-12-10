"""Close non-inventory auxiliary branch geometries before resolving parents."""
import argparse,json,lzma
from collections import Counter
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from compose17 import options,available_spec,snapshots
from bridge import paths
from local_compose18 import feed
from search16 import add,get,structural

def build(k,F,V,I=None,maxc=10):
    g,j=k;R=[]
    if k in F:return get(F,k)
    for p,field,w,B in options(g,j,maxc):
        D=[available_spec(F,V,t) for t in B]
        if all(x is not None for x in D):
            n=sum(x[0] for x in D)
            if n<=200000:R.append((n,p,field,w,D))
    if not R:return None
    n,p,field,w,D=min(R,key=lambda q:q[:4])
    r=dict(head=g,first=j,status='closed',profile=p,nodes=n,children=[
        json.loads(__import__('zlib').decompress(v[1])) for v in D])
    if I is not None:r['multiplicity']=I[k]
    r[field]=w
    return r

def aux(k,F,V):
    g,j=k
    if k in F:return None
    S=structural(k)
    if S:return S
    A=[]
    for h,p in paths(g,j,120):
        if (h,j) in F:A.append((F[h,j][0],h,p))
    if A:
        n,h,p=min(A)
        return dict(head=g,first=j,status='closed',profile='scalar-chain',exchange=[list(x) for x in p],children=[get(F,(h,j))],nodes=n)
    return build(k,F,V,maxc=6)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='+',required=True);a.add_argument('--max-aux',type=int,default=3000);o=a.parse_args()
    I,*_=inputs();F={};V={};E=set();R=ROOT/'xilon_omitted_round17/work'
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for p in [ROOT/'xilon_omitted_round16/work/final.xz',R/'final.xz',*o.exclude]:
        with lzma.open(p,'rt') as f:
            for l in f:feed(F,V,json.loads(l))
    for q in snapshots(sorted(R.glob('sorted-*.jsonl'))+sorted(R.glob('aux17-*.jsonl'))):feed(F,V,q)
    W=set(I)-E;Z={}
    for step in range(3):
        M=Counter()
        for g,j in W-Z.keys():
            k=g,j
            for _,_,_,B in options(g,j,10):
                H=[spec for spec in B if available_spec(F,V,spec) is None]
                if len(H)<=2:
                    for t,_ in H:M[t]+=I[k]
        seeds={}
        for k,m in M.most_common(o.max_aux):
            q=aux(k,F,V)
            if q:seeds[k]=q
        for k,q in seeds.items():add(F,k,q)
        A={}
        for k in sorted(W-Z.keys()):
            q=build(k,F,V,I)
            if q:q['multiplicity']=I[k];A[k]=q
        for k,q in A.items():add(F,k,q);Z[k]=q
        print(dict(step=step+1,missing=len(M),auxiliary=len(seeds),heads=len(A),configurations=sum(I[k] for k in A)),flush=True)
        if not A and not seeds:break
    with lzma.open(WORK/'assisted.xz','wt',preset=3) as f:
        for k,q in sorted(Z.items()):f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(I[k] for k in Z)),flush=True)
