"""Finite arbitrary-run profile sieve; profiles are not graph IDs."""
import argparse,hashlib,json
from functools import lru_cache
from pathlib import Path
from retained_runs import check as verify_base
CUT=513

def signatures(f,lo=1):
    if not f:yield ()
    for k in range(lo,f+1):
        for P in signatures(f-k,k):yield k,*P

def check_receipt(base,method):
    S=base['growth_table']
    verify_base(base)
    def pop_cap(k,m):
        low,high=0,min(1<<k,m*(k+1))+1
        while high-low>1:
            B=(low+high)//2;a,t=divmod(B,m)
            if ((m+t)<<a)-m<=1<<k:low=B
            else:high=B
        return low
    T=[()]+[tuple((min(CUT,pop_cap(k,j+1)),b) for j,(_,b) in enumerate(S[k-1],1))
                  for k in range(1,len(S)+1)]
    @lru_cache(maxsize=40000)
    def extend(P):
        if not P:return ((1,1),)
        D={}
        for w,M in extend(P[:-1]):
            for x,b in T[P[-1]]:
                W=min(CUT,w*x);U=M*b
                if U>D.get(W,0):D[W]=U
        if method=='dense':return tuple(D.items())
        M=0;kept=[]
        for w,u in sorted(D.items(),reverse=True):
            if u>M:kept.append((w,u));M=u
        return tuple(kept)
    C=[];hashes={}
    for f in range(12,30):
        N=[0,0,0];H=hashlib.sha256();max_=0
        for P in signatures(f):
            B=1<<(f+len(P)-9)
            x=max((w for w,M in extend(P) if M>=B),default=0)
            N[(0 if x==0 else 1 if x<CUT else 2)]+=1
            if 0<x<CUT:max_=max(max_,x)
            H.update((json.dumps([P,x],separators=(',',':'))+'\n').encode())
        C.append(dict(f=f,impossible=N[0],bounded=N[1],open=N[2],max_bounded_weight=max_))
        hashes[f]=H.hexdigest()
    return dict(schema='xilon.retained-run-profiles.exact.v1',per_f=C,
                totals={k:sum(r[k] for r in C) for k in ('impossible','bounded','open')},
                profiles_sha256=hashes)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('input',type=Path)
    a.add_argument('--check',type=Path);o=a.parse_args()
    base=json.loads(o.input.read_bytes())
    proof=check_receipt(base,'dense' if o.check else 'pareto')
    if o.check and json.loads(json.dumps(proof))!=json.loads(o.check.read_bytes()):
        raise ValueError('independent dense replay disagrees')
    print(json.dumps(proof,indent=2,sort_keys=True))
