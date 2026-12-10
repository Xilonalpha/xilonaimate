"""Rigorous joint height and coefficient-mass envelope for retained runs."""
import argparse,hashlib,json
from collections import Counter
from functools import lru_cache
from pathlib import Path
C=513
def maximal(S):
    A=tuple(set(S));return tuple(sorted(z for z in A if not any(w!=z and all(a<=b for a,b in zip(z,w)) for w in A)))
def generate(m):
    D={(1,1):((2,3,1,2),)}
    for k in range(2,m+1):
        for j in range(1,k+1):
            X=[(b,a+b,d,c+d) for a,b,c,d in D.get((k-1,j),())]
            X+=[(b,b+1,d,d+1) for a,b,c,d in D.get((k-1,j-1),())]
            if X:D[k,j]=maximal(X)
    return D
def independent(m):
    F=[0,1]
    for _ in range(m):F.append(F[-1]+F[-2])
    def normal(a,b,t):
        if not t:return a,b
        return F[t-1]*a+F[t]*b,F[t]*a+F[t+1]*b
    D={}
    for k in range(1,m+1):
        D[k,1]=(normal(2,3,k-1)+normal(1,2,k-1),)
        for j in range(2,k+1):
            X=set()
            for v in range(j,k+1):
                for _,b,_,d in D[v-1,j-1]:
                    X.add(normal(b,b+1,k-v)+normal(d,d+1,k-v))
            # Descending lexicographic scan is equivalent to directly
            # deleting every componentwise-dominated state.
            R=[]
            for z in sorted(X,reverse=True):
                if not any(all(a<=b for a,b in zip(z,w)) for w in R):R.append(z)
            D[k,j]=tuple(sorted(R))
    return D
def cap(coef,roots,alternative=False):
    if alternative:
        # Convex shell capacities: each extra set bit at grade q costs 2^q.
        q=0;B=0
        while coef>=roots*(1<<q):
            coef-=roots*(1<<q);B+=roots;q+=1
        return B+coef//(1<<q)
    lo,hi=0,coef+1
    while hi-lo>1:
        B=(lo+hi)//2;q,t=divmod(B,roots)
        if ((roots+t)<<q)-roots<=coef:lo=B
        else:hi=B
    return lo
def partitions(f,k=1):
    if not f:yield ()
    for i in range(k,f+1):
        for p in partitions(f-i,i):yield (i,*p)
def profiles(D,alt=False,overrides=None,hook=None):
    T={}
    for (k,j),P in D.items():
        T.setdefault(k,[]).extend((min(C,cap(coef,j+1,alt)),b) for _,b,_,coef in P)
    T={k:maximal(v) for k,v in T.items()}
    if overrides:T.update(overrides)
    @lru_cache(maxsize=30000)
    def power(P):
        if not P:return ((1,1),)
        R={}
        for w,M in power(P[:-1]):
            for x,b in T[P[-1]]:
                q=min(C,w*x);u=M*b
                R[q]=max(u,R.get(q,0))
        if alt:return tuple(R.items())
        M=0;A=[]
        for w,u in sorted(R.items(),reverse=True):
            if u>M:A.append((w,u));M=u
        return tuple(A)
    out=[];H={}
    for f in range(12,30):
        N=[0,0,0];M=0;h=hashlib.sha256()
        for P in partitions(f):
            v=max((w for w,q in power(P) if q>=1<<(f+len(P)-9)),default=0)
            if hook:hook(P,v)
            N[(0 if not v else 1 if v<C else 2)]+=1
            if 0<v<C:M=max(M,v)
            h.update((json.dumps([P,v],separators=(',',':'))+'\n').encode())
        H[str(f)]=h.hexdigest()
        out.append(dict(f=f,impossible=N[0],bounded=N[1],open=N[2],max_bounded_weight=M))
    return dict(schema='xilon.retained-run-profiles.joint.v1',per_f=out,profiles_sha256=H,
                totals={k:sum(r[k] for r in out) for k in ('impossible','bounded','open')},
                states=sum(map(len,D.values())),remaining_f_for_shortest=max(r['f'] for r in out if r['open'] and r['f']!=29))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',type=Path);o=a.parse_args()
    D=independent(29) if o.check else generate(29)
    r=profiles(D,alt=bool(o.check))
    if o.check and r!=json.loads(o.check.read_bytes()):raise ValueError('independent exact replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
