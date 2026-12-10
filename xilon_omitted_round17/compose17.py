"""Close complete graph-cover branches, with bounded finite proof composition."""
import argparse,json,lzma
from collections import Counter
from pathlib import Path
from scope17 import ROOT,WORK,inputs,key,sha
from search16 import add,get,read,structural,strategies
from crossing import candidates as first_options
from ordered_window17 import plans,placements
from cross_scalar import neighbors

def options(g,j,maxc):
    n=len(g);k=g,j;S=[];kinds=set()
    for w,Q in strategies(g,j):
        if len(Q)<=maxc and k not in Q:S.append(('suffix-cover','witness',w,[(t,None) for t in Q]))
    for t,J,w in first_options(g,j):
        if len(J)<=maxc:S.append(('first-relocation','witness',list(w),[((t,r),None) for r in J]))
    for t,w in neighbors(g,j,max_len=11):
        S.append(('scalar-chain','exchange',[list(w)],[((t,j),None)]))
    for w in plans(g,j):
        J=placements(g,j,w)
        if len(J)<=maxc:S.append(('sorted-cover','sort',w,[((g,r),tuple(w)) for r in J]))
    return S

def available_spec(F,V,s):
    t,k=s
    a=F.get(t);b=V.get((t,k)) if k is not None else None
    if a is None:return b
    if b is None or a[0]<=b[0]:return a
    return b

def snapshots(paths):
    for p in paths:
        raw=p.read_bytes()
        for l in raw[:raw.rfind(b'\n')+1].splitlines():
            q=json.loads(l)
            if q.get('status')=='closed':yield q

def solve(maxc,exclude,historical,passes,tag):
    I,*_=inputs()
    R=ROOT/'xilon_omitted_round16';P=R/'work/final.xz'
    if sha(P.read_bytes())!=json.loads((R/'receipt.json').read_bytes())['archive_sha256']:raise ValueError('bad predecessor bundle')
    E=set()
    for p in exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=set(I)-E;F={};V={};N=set()
    for g,j in W:
        for _,_,_,B in options(g,j,maxc):N.update(t for t,_ in B)
    print(dict(targets=len(W),physical=sum(I[k] for k in W),possible_sources=len(N)),flush=True)
    for k in N:
        q=structural(k)
        if q:add(F,k,q)
    print(dict(structural=len(F)),flush=True)
    if historical:read(F,N-F.keys(),ROOT/'xilon_omitted_round15/work/final.xz')
    for p in [P,*exclude]:
        with lzma.open(p,'rt') as f:
            for l in f:
                q=json.loads(l)
                if q.get('status')=='closed':add(F,key(q),q)
    for q in snapshots(sorted(R.glob('work/aux-*.jsonl'))+sorted(WORK.glob('aux17-*.jsonl'))):
        k=key(q)
        if k in N or k in W:add(F,k,q)
    for q in snapshots(sorted(WORK.glob('sorted-*.jsonl'))):
        if q['profile']!='sorted-cell':raise ValueError('wrong sorted producer')
        add(V,(key(q),tuple(q['sort'])),q)
    print(dict(broad_sources=len(F),cell_sources=len(V)),flush=True)
    Z={};M=Counter()
    for step in range(passes):
        A={}
        for g,j in sorted(W-Z.keys()):
            k=g,j;m=I[k]
            if k in F:
                q=get(F,k);q['multiplicity']=m;A[k]=q;continue
            Rv=[]
            for p,name,w,B in options(g,j,maxc):
                G=[available_spec(F,V,b) for b in B]
                if all(x is not None for x in G):
                    n=sum(x[0] for x in G)
                    if n<=200000:Rv.append((n,p,name,w,G))
            if not Rv:continue
            n,p,name,w,G=min(Rv,key=lambda r:r[:4])
            B=[json.loads(__import__('zlib').decompress(v[1])) for v in G]
            q=dict(head=g,first=j,multiplicity=m,status='closed',profile=p,nodes=n,children=B)
            q[name]=w;A[k]=q
        counts=Counter()
        for k,q in A.items():
            add(F,k,q);add(Z,k,q);counts[q['profile']]+=I[k]
        M.update(counts)
        print(dict(pass_number=step+1,heads=len(A),configurations=sum(counts.values()),profiles=dict(counts)),flush=True)
        if not A:break
    with lzma.open(WORK/f'{tag}composed.xz','wt',preset=3) as f:
        for k in sorted(Z):f.write(json.dumps(get(Z,k),separators=(',',':'))+'\n')
    C=Counter();S=Counter()
    for g,j in W-Z.keys():
        for _,_,_,B in options(g,j,maxc):
            D=[b for b in B if available_spec(F,V,b) is None]
            if len(D)!=1:continue
            (t,r),s=D[0];C[t,r]+=I[g,j]
            if s is not None:S[t,r,s]+=I[g,j]
    (WORK/f'{tag}one-missing.json').write_text(json.dumps([[list(k),m] for k,m in C.most_common()],separators=(',',':'))+'\n')
    (WORK/f'{tag}one-missing-sorted.json').write_text(json.dumps([[*k,m] for k,m in S.most_common()],separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(M.values()),profiles=dict(M),missing_sources=len(C)),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--max-branches',type=int,default=5);a.add_argument('--passes',type=int,default=4);a.add_argument('--skip-history',action='store_true');a.add_argument('--tag',default='');o=a.parse_args();solve(o.max_branches,o.exclude,not o.skip_history,o.passes,o.tag)
