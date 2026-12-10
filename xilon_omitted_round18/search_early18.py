"""Close all plausible shorter prefixes after a descending terminal sort."""
import argparse,json,lzma
from collections import Counter,defaultdict
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from search16 import add,get,read,structural
from compose17 import snapshots
from early_terminal18 import pure_start,label_options,independent

def seed(q,F,S):
    if q.get('status')!='closed':return
    k=key(q);p=q['profile']
    if p=='descending-cell':
        a=q['start'];add(S[k],a,q)
    elif p=='sorted-cell':
        a,c,s=q['sort']
        if s==-1:add(S[k],a,q)
    else:add(F,k,q)
    for v in q.get('children',[]):seed(v,F,S)

def solve(maxn,historical,exclude,tag):
    I,*_=inputs();E=set()
    for p in exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=set(I)-E;F={};S=defaultdict(dict);N=set()
    def opts(g,j):
        n=len(g)
        for a in range(max(pure_start(g),n-maxn),n-1):
            yield a,label_options(g,j,a)
    targets=set()
    for g,j in W:
        for a,K in opts(g,j):targets.add((g,j));N.update(K)
    for k in N:
        q=structural(k)
        if q:add(F,k,q)
    print(dict(targets=len(targets),physical=sum(I[k] for k in targets),branch_keys=len(N),fast=len(F)),flush=True)
    if historical:read(F,N-F.keys(),ROOT/'xilon_omitted_round15/work/final.xz')
    for p in [ROOT/'xilon_omitted_round16/work/final.xz',ROOT/'xilon_omitted_round17/work/final.xz',*exclude]:
        with lzma.open(p,'rt') as f:
            for l in f:seed(json.loads(l),F,S)
    for q in snapshots(sorted(WORK.glob('descending-*.jsonl'))+sorted((ROOT/'xilon_omitted_round17/work').glob('sorted-*.jsonl'))):seed(q,F,S)
    print(dict(unconditional=len(F),narrowed=sum(map(len,S.values()))),flush=True)
    def pick(k,a):
        B=[(v[0],x) for x,v in S.get(k,{}).items() if x>=a]
        if k in F:B.append((F[k][0],None))
        return min(B,key=lambda t:(t[0],-1 if t[1] is None else t[1])) if B else None
    C=Counter();P=Counter();A=Counter();Z={}
    for g,j in sorted(targets):
        m=I[g,j];L=[];P0=set();u=100000
        for a,K in opts(g,j):
            D=[pick(k,a) for k in K];nr=sum(x is None for x in D);u=min(u,nr)
            if nr==0:L.append((sum(x[0] for x in D),a,K,D))
            if nr==1:
                b=next(k for k,t in zip(K,D) if t is None);P0.add((*b,a))
        C[u]+=m
        if not L:
            for k in P0:
                if len(k[0])>k[2]+1:P[k]+=m
            continue
        n,a,K,D=min(L,key=lambda t:t[:2])
        if independent(g,j,a)!=K:raise ValueError('inconsistent relocated second rise')
        B=[get(F,k) if v is None else get(S[k],v) for k,(_,v) in zip(K,D)]
        Z[g,j]=dict(head=g,first=j,multiplicity=m,status='closed',profile='terminal-early-cover',children=B,nodes=n,start=a)
    with lzma.open(WORK/f'{tag}descending-closed.xz','wt',preset=3) as f:
        for k,r in sorted(Z.items()):f.write(json.dumps(r,separators=(',',':'))+'\n')
    (WORK/f'{tag}descending-missing.json').write_text(json.dumps([[*k,m] for k,m in P.most_common()],separators=(',',':'))+'\n')
    print(dict(heads=len(Z),configs=sum(I[k] for k in Z),min_missing=dict(C),priorities=len(P)),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--max-n',type=int,default=5);a.add_argument('--skip-history',action='store_true');a.add_argument('--tag',default='');o=a.parse_args();solve(o.max_n,not o.skip_history,o.exclude,o.tag)
