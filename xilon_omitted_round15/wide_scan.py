"""Find new geometries in the same class as a previously solved scalar shape."""
import argparse,json,lzma
from collections import defaultdict,deque
from pathlib import Path
from scope15 import WORK,inputs,key
from cross_scan import CANDIDATES,source
from cross_scalar import neighbors,check_path
from cross_modules import check_path as check_bintri
from scope15 import ROOT,sha

def all_paths(g,j,limit=512):
    Q=deque([(g,())]);seen={g}
    while Q:
        t,p=Q.popleft()
        if p:yield t,p
        for v,i in neighbors(t,j,max_len=11):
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
    for k in (o.witness or [*CANDIDATES,13]):
        n=0
        if k==13:
            R=ROOT/'xilon_omitted_round13'
            receipt=json.loads((R/'receipt.json').read_bytes())
            p=R/'work/final.xz'
            data=p.read_bytes() if p.exists() else b''.join(x.read_bytes() for x in sorted((R/'certificates').glob('verified-families.xz.part-*')))
            if sha(data)!=receipt['archive_sha256']:raise ValueError('round 13 archive hash mismatch')
        else:data=k.read_bytes() if isinstance(k,Path) else source(k)
        for line in lzma.LZMAFile(__import__('io').BytesIO(data)):
            q=json.loads(line);h,j=key(q)
            if (h,j) not in W or 'proof' not in q:continue
            base=h;mode=q['profile'];tail=[]
            if mode in ('cross-scalar','cross-quotient'):
                tail=q['exchange'];base=check_path(h,j,tail)
                mode=q['source_profile']
            elif mode=='cross-module':
                for i in q['exchange']:
                    a=i+1 if base[i+1]==(i+1,i+1) else i+2
                    tail.append([i,a,i+3])
                    base=check_bintri(base,j,[i])
                if check_path(h,j,tail)!=base:raise ValueError('translation of old path failed')
                mode=q['source_profile']
            if tail and base!=tuple(map(tuple,q['source_head'])):raise ValueError('old source head differs')
            for g,p in W[h,j]:
                old=A.get((g,j))
                if old and old['nodes']<=q['nodes']:continue
                label='cross-quotient' if q['profile']=='cross-quotient' else 'cross-scalar'
                r=dict(head=g,first=j,multiplicity=I[g,j],status='closed',profile=label,
                       exchange=[*p,*tail],source_head=base,source_profile=mode,proof=q['proof'],nodes=q['nodes'])
                if label=='cross-quotient':r['source_cap']=q['source_cap']
                if q.get('linear') is True:r['linear']=True
                A[g,j]=r
                n+=1
        print(k,n,len(A),flush=True)
    B=[(0,[],i) for i in range(8)]
    for q in sorted(A.values(),key=lambda z:-z['nodes']):
        w,l,i=min(B,key=lambda s:s[0]);l.append(q);B[i]=w+q['nodes'],l,i
    for _,l,i in B:
        with lzma.open(WORK/f'{o.prefix}-{i:02}.xz','wt',preset=3) as f:
            for q in l:f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(A),configurations=sum(I[k] for k in A)),flush=True)
