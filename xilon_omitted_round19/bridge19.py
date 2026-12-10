"""Transfer closed round-sixteen witnesses across exact scalar swaps."""
import argparse,json,lzma
from collections import defaultdict,deque,Counter
from pathlib import Path
from scope19 import inputs,key,ROOT,WORK,sha
from cross_scalar import neighbors,check_path

def paths(g,j,limit=384):
    Q=deque([(g,())]);seen={g}
    while Q:
        t,p=Q.popleft()
        if p:yield t,p
        for u,w in neighbors(t,j,max_len=11):
            if u not in seen and len(seen)<limit:
                seen.add(u);Q.append((u,p+(w,)))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--witness',type=Path,nargs='*',default=[]);a.add_argument('--output',type=Path,default=WORK/'bridge.xz');o=a.parse_args()
    I,*_=inputs();E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=defaultdict(list)
    for g,j in sorted(set(I)-E):
        for t,p in paths(g,j):W[t,j].append((g,p))
    print(dict(indexed=len(W)),flush=True)
    F={};R=ROOT/'xilon_omitted_round18'
    P=R/'work/final.xz'
    if sha(P.read_bytes())!=json.loads((R/'receipt.json').read_bytes())['archive_sha256']:raise ValueError('bad predecessor bundle')
    for p in [P,*o.witness]:
        with lzma.open(p,'rt') as f:
            for l in f:
                q=json.loads(l);k=key(q)
                if k not in W or q['status']!='closed':continue
                if k not in F or q['nodes']<F[k]['nodes']:F[k]=q
    A={}
    for (t,j),q in F.items():
        for g,p in W[t,j]:
            k=(g,j)
            if k in A and A[k]['nodes']<=q['nodes']:continue
            pp=[list(w) for w in p]
            if check_path(g,j,pp)!=t:raise ValueError('invalid proposed exchange')
            A[k]=dict(head=g,first=j,multiplicity=I[k],status='closed',profile='scalar-chain',exchange=pp,children=[q],nodes=q['nodes'])
    with lzma.open(o.output,'wt',preset=3) as f:
        for k,r in sorted(A.items()):f.write(json.dumps(r,separators=(',',':'))+'\n')
    print(dict(heads=len(A),configurations=sum(I[k] for k in A)),flush=True)
