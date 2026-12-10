"""Find already certified lifted heads, with optional history search."""
import argparse,json,lzma
from collections import defaultdict,deque,Counter
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from lift18 import expand,independent
from local_compose18 import feed
from search16 import add,get,read

def lifts(g,j,limit=75):
    Q=deque([(g,j,())]);seen={(g,j)}
    while Q:
        t,k,cut=Q.popleft()
        if cut:yield (t,k),cut
        if len(t)>=11:continue
        for a in range(len(t)):
            U=expand(t,k,a)
            if U is None or U in seen or len(seen)>=limit:continue
            seen.add(U);Q.append((*U,cut+(a,)))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',required=True);a.add_argument('--history',action='store_true');a.add_argument('--tag',default='');o=a.parse_args()
    I,*_=inputs();E=set();F={};V={};W=defaultdict(list)
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    for g,j in sorted(set(I)-E):
        for k,w in lifts(g,j):W[k].append(((g,j),list(w)))
    print(dict(possible_sources=len(W),targets=len(set(I)-E)),flush=True)
    for p in [ROOT/'xilon_omitted_round16/work/final.xz',ROOT/'xilon_omitted_round17/work/final.xz',*o.exclude]:
        with lzma.open(p,'rt') as f:
            for l in f:feed(F,V,json.loads(l))
    pre=len(F.keys()&W.keys())
    if o.history:read(F,W.keys()-F.keys(),ROOT/'xilon_omitted_round15/work/final.xz')
    print(dict(source_matches=len(F.keys()&W.keys()),recent=pre),flush=True)
    Z={};plans=Counter()
    for k,W0 in W.items():
        if k not in F:continue
        for (g,j),w in W0:
            s=g,j
            if s not in Z or (F[k][0],len(w),w)<(Z[s][0],len(Z[s][1]),Z[s][1]):Z[s]=(F[k][0],w,k)
    with lzma.open(WORK/f'{o.tag}lifted.xz','wt',preset=3) as f:
        for (g,j),(n,w,k) in sorted(Z.items()):
            if independent(g,j,w)!=k:raise ValueError('lift geometry mismatch')
            m=I[g,j];plans[len(w)]+=m
            q=dict(head=g,first=j,multiplicity=m,status='closed',profile='separated-lift',cuts=w,children=[get(F,k)],nodes=n)
            f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(plans.values()),lift_steps=dict(plans)),flush=True)
