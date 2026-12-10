"""Re-use materialized subproofs plus newly solved one-missing cells."""
import argparse,json,lzma
from collections import Counter
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from compose17 import options,available_spec,snapshots
from search16 import add,get,structural

def feed(F,V,q):
    if q.get('status')!='closed':return
    k=key(q)
    if q['profile']=='sorted-cell':add(V,(k,tuple(q['sort'])),q)
    else:add(F,k,q)
    for c in q.get('children',[]):feed(F,V,c)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('paths',nargs='+',type=Path);a.add_argument('--exclude',type=Path,nargs='*',default=[]);o=a.parse_args()
    I,*_=inputs();F={};V={};E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for p in o.paths:
        with lzma.open(p,'rt') as f:
            for l in f:feed(F,V,json.loads(l))
    R=ROOT/'xilon_omitted_round17/work'
    for q in snapshots(sorted(R.glob('sorted-*.jsonl'))+sorted(R.glob('aux17-*.jsonl'))):feed(F,V,q)
    W=set(I)-E;Z={};S=set();C=Counter()
    for turn in range(3):
        new={}
        for g,j in sorted(W-Z.keys()):
            k=g,j;m=I[k]
            if k in F:
                q=get(F,k);q['multiplicity']=m;new[k]=q
                continue
            A=[]
            for profile,name,w,B in options(g,j,10):
                G=[]
                for b in B:
                    t,_=b
                    if t not in F and t not in S:
                        S.add(t);q=structural(t)
                        if q:add(F,t,q)
                    option=available_spec(F,V,b)
                    if option is None:break
                    G.append(option)
                else:
                    n=sum(v[0] for v in G)
                    if n<=200000:A.append((n,profile,name,w,G))
            if A:
                n,p,name,w,B=min(A,key=lambda q:q[:4])
                q=dict(head=g,first=j,multiplicity=m,status='closed',profile=p,nodes=n,children=[
                    json.loads(__import__('zlib').decompress(v[1])) for v in B])
                q[name]=w;new[k]=q
        for k,q in new.items():add(F,k,q);add(Z,k,q);C[q['profile']]+=I[k]
        print(dict(turn=turn+1,heads=len(new),configurations=sum(I[k] for k in new)),flush=True)
        if not new:break
    with lzma.open(WORK/'recombined.xz','wt',preset=3) as f:
        for k in sorted(Z):f.write(json.dumps(get(Z,k),separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configurations=sum(C.values()),profiles=dict(C)),flush=True)
