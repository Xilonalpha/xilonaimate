"""Find complete shorter-head covers without retaining large decoded trees."""
import argparse,io,itertools,json,lzma,re,zlib
from collections import Counter
from pathlib import Path
from scope16 import inputs,ROOT,WORK,key
from suffix_cover import options,independently
from lightweight import checked
from crossing_scan import previous,HEAD
from scope15 import sha

def strategies(g,j):
    n=len(g)
    for a in range(n-1):
        for b in range(a+1,n):
            if min(q for _,q in g[a:b])<a:break
            W=options(g,j,a,b)
            if W:yield [a,b],W
def structural(k):
    g,j=k;x=checked(g,j)
    if x is not None:
        return dict(head=g,first=j,status='closed',profile='structural-head',nodes=1,structural=x)

def add(F,key,q):
    if key in F and F[key][0]<=q['nodes']:return
    F[key]=(q['nodes'],zlib.compress(json.dumps(q,separators=(',',':')).encode(),1))

def get(F,k):return json.loads(zlib.decompress(F[k][1]))

def read(F,needed,P):
    # Iterate through archives one at a time; don't realize the list of blobs.
    for a in itertools.chain((P.read_bytes(),),previous()):
        for l in lzma.LZMAFile(io.BytesIO(a)):
            t=HEAD.search(l)
            if not t:continue
            k=tuple(map(tuple,json.loads(t[1]))),int(t[2])
            if k not in needed:continue
            q=json.loads(l)
            m=q.get('status')
            if m in ('binomial','mixed_quotient','mantissa_quotient'):
                q.update(status='closed',profile='cross-quotient',source_head=q['head'],exchange=[],source_profile=m,source_cap=q['cap'],proof=[[],'quotient'],nodes=1)
            elif m!='closed':continue
            q.setdefault('profile','relaxed')
            if key(q)!=k:raise ValueError('branch key disagrees')
            add(F,k,q)

def solve(max_branches,inputs_cert):
    I,*_=inputs()
    N=set();F={};targets=set()
    def valid(k):
        g,j=k
        return [(w,Q) for w,Q in strategies(g,j) if len(Q)<=max_branches and k not in Q]
    for k,m in I.items():
        L=valid(k)
        if L:
            targets.add(k)
            N.update(k0 for _,Q in L for k0 in Q)
    for k in N:
        q=structural(k)
        if q:add(F,k,q)
    print(dict(targets=len(targets),physical=sum(I[k] for k in targets),branches=len(N),fast=len(F)),flush=True)
    P=ROOT/'xilon_omitted_round15/work/final.xz'
    read(F,N-F.keys(),P)
    for p in inputs_cert:
        with lzma.open(p,'rt') as f:
            for l in f:
                q=json.loads(l)
                if q.get('status')=='closed' and q.get('profile')!='suffix-cover':
                    k=key(q);add(F,k,q)
    print(dict(branches_available=len(F)),flush=True)
    R=Counter();H=Counter();M=Counter()
    with lzma.open(WORK/'portfolio.xz','wt',preset=3) as f:
        for k,m in sorted(I.items()):
            g,j=k
            if k in F:
                q=get(F,k);q['multiplicity']=m;H[0]+=m
            else:
                L=valid(k)
                if not L:continue
                W=[(sum(F[z][0] for z in Q),w,Q) for w,Q in L if all(z in F for z in Q)]
                u=min(sum(z not in F for z in Q) for _,Q in L)
                H[u]+=m
                if W:
                    n,w,Q=min(W)
                    if independently(g,j,w)!=Q:raise ValueError('producer cover disagreement')
                    q=dict(head=g,first=j,multiplicity=m,status='candidate',profile='suffix-cover',witness=w,children=[get(F,z) for z in Q],nodes=n)
                else:
                    if u==1:
                        for k1 in {k1 for _,Q in L if sum(q not in F for q in Q)==1 for k1 in Q if k1 not in F}:R[k1]+=m
                    continue
            M[q['profile']]+=m
            f.write(json.dumps(q,separators=(',',':'))+'\n')
    (WORK/'priority-one-missing.json').write_text(json.dumps([[list(key),m] for key,m in R.most_common()],separators=(',',':'))+'\n')
    print(dict(configs=sum(M.values()),profiles=dict(M),min_missing=dict(H)),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--max-branches',type=int,default=10);a.add_argument('--additional',type=Path,nargs='*',default=[]);o=a.parse_args();solve(o.max_branches,o.additional)
