"""Find new geometries in the same class as a previously solved scalar shape."""
import argparse,json,lzma
from collections import defaultdict,deque
from pathlib import Path
from scope13 import WORK,inputs,key
from cross_scan import CANDIDATES,source
from cross_scalar import neighbors

def all_paths(g,j,limit=96):
    Q=deque([(g,())]);seen={g}
    while Q:
        t,p=Q.popleft()
        if p:yield t,p
        for v,i in neighbors(t,j):
            if v not in seen and len(seen)<limit:seen.add(v);Q.append((v,p+(i,)))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--witness',type=Path,nargs='*',default=[]);a.add_argument('--prefix',default='scalar');o=a.parse_args()
    I,_,_,_=inputs()
    E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=defaultdict(list)
    for g,j in I:
        if (g,j) in E:continue
        for h,p in all_paths(g,j):W[h,j].append((g,p))
    print(dict(indexed=len(W),targets=sum(I[g,j] for g,j in I if (g,j) not in E)),flush=True)
    A={}
    for k in (o.witness or CANDIDATES):
        n=0
        data=k.read_bytes() if isinstance(k,Path) else source(k)
        for line in lzma.LZMAFile(__import__('io').BytesIO(data)):
            q=json.loads(line);h,j=key(q)
            if (h,j) not in W or 'proof' not in q or q['profile'] in ('cross-module','cross-scalar'):continue
            for g,p in W[h,j]:
                old=A.get((g,j))
                if old and old['nodes']<=q['nodes']:continue
                A[g,j]=dict(head=g,first=j,multiplicity=I[g,j],status='closed',profile='cross-scalar',
                            exchange=p,source_head=h,source_profile=q['profile'],proof=q['proof'],nodes=q['nodes'])
                n+=1
        print(k,n,len(A),flush=True)
    B=[(0,[],i) for i in range(8)]
    for q in sorted(A.values(),key=lambda z:-z['nodes']):
        w,l,i=min(B,key=lambda s:s[0]);l.append(q);B[i]=w+q['nodes'],l,i
    for _,l,i in B:
        with lzma.open(WORK/f'{o.prefix}-{i:02}.xz','wt',preset=3) as f:
            for q in l:f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(A),configurations=sum(I[k] for k in A)),flush=True)
