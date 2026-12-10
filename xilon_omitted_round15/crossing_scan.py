"""Join exchange classes to independently replayable rise-cover branches."""
import json,re,lzma,io,argparse
from collections import defaultdict
from pathlib import Path
from scope15 import ROOT,WORK,sha,inputs,key
from crossing import candidates,cover
from cross_scan import CANDIDATES,source
from legacy_scan import archives
HEAD=re.compile(rb'"head":\s*(\[\s*\[\d+\s*,\s*\d+\s*\](?:\s*,\s*\[\d+\s*,\s*\d+\s*\])*\s*\]).{0,30}?"first":\s*(\d+)')
def previous():
    for k in CANDIDATES:yield source(k)
    for k in (13,14):
        R=ROOT/f'xilon_omitted_round{k}'
        P=R/'work/final.xz'
        a=P.read_bytes() if P.exists() else b''.join(p.read_bytes() for p in sorted((R/'certificates').glob('verified-families.xz.part-*')))
        if sha(a)!=json.loads((R/'receipt.json').read_bytes())['archive_sha256']:raise ValueError('bad prior archive')
        yield a
    for p,a in archives():yield a

def read(witnesses,need):
    F={}
    for a in [*(p.read_bytes() for p in witnesses),*previous()]:
        for l in lzma.LZMAFile(io.BytesIO(a)):
            t=HEAD.search(l)
            if not t:continue
            k=tuple(map(tuple,json.loads(t[1]))),int(t[2])
            if k not in need:continue
            q=json.loads(l)
            m=q.get('status')
            if m in ('binomial','mixed_quotient','mantissa_quotient'):
                q.update(status='closed',profile='cross-quotient',source_head=q['head'],exchange=[],source_profile=m,source_cap=q['cap'],proof=[[],'quotient'],nodes=1)
            elif m!='closed':continue
            q.setdefault('profile','relaxed')
            if key(q)!=k:raise ValueError('branch key disagrees')
            if k not in F or q['nodes']<F[k]['nodes']:F[k]=q
    return F

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--witness',type=Path,nargs='*',default=[]);o=a.parse_args()
    I,*_=inputs();E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W={};K=set()
    for (g,j),m in I.items():
        if (g,j) in E:continue
        L=list(candidates(g,j))
        if not L:continue
        W[g,j]=L
        K.update((t,k) for t,J,_ in L for k in J)
    print(dict(target_configurations=sum(I[k] for k in W),targets=len(W),source_branches=len(K)),flush=True)
    F=read(o.witness,K)
    print(dict(available=len(F)),flush=True)
    N=0;C=0
    with lzma.open(WORK/'crossing.xz','wt',preset=3) as f:
        for (g,j),L in W.items():
            ready=[(sum(F[t,k]['nodes'] for k in J),w,t,J) for t,J,w in L if all((t,k) in F for k in J)]
            if not ready:continue
            n,w,t,J=min(ready)
            if cover(g,j,w,True)!=(t,J):raise ValueError('inconsistent rise cover')
            # Full child records are independently replayed on the swapped shapes.
            r=dict(head=g,first=j,multiplicity=I[g,j],status='closed',profile='rise-cover',witness=w,children=[F[t,k] for k in J],proof=[[],'rise-cover'],nodes=n)
            f.write(json.dumps(r,separators=(',',':'))+'\n')
            N+=1;C+=I[g,j]
    print(dict(heads=N,configurations=C),flush=True)
