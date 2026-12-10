"""Symbolic copy-window cycles, with exact gap penalties on pure blocks."""
from itertools import combinations
from functools import lru_cache
from sum_copy19 import project

@lru_cache(maxsize=4096)
def cycles(g,checker=False):
    n=len(g);Z={k for i,(p,q) in enumerate(g) for k in range(p+1,i+1)}
    P={i for i,R in enumerate(g) if R==(i,i)}
    if Z&P:return ()
    W=[(q+1,i+1,i,1) for i,(p,q) in enumerate(g)]
    W += [(i+1,q,i,-1) for i,(p,q) in enumerate(g)]
    S=set()
    def save(c,links):
        v=[0]*n
        for e in c:
            _,_,i,s=W[e];v[i]-=s
        for b in links:
            for i in b:v[i]+=1
        if any(v) and sum(x!=0 for x in v)<=5:S.add(tuple(v))
    if not checker:
        B={}
        G=[[] for _ in W]
        for i,(_,a,_,_) in enumerate(W):
            for j,(b,_,_,_) in enumerate(W):
                if a<b and any(t not in Z for t in range(a,b)):continue
                B[i,j]=tuple(t for t in range(b,a) if t in P)
                G[i].append(j)
        for i,J in enumerate(G):
            for j in J:
                if j<=i:continue
                for k in G[j]:
                    if k<=i or k==j or (k,i) not in B:continue
                    save((i,j,k),(B[i,j],B[j,k],B[k,i]))
    else:
        for i,j,k in combinations(range(len(W)),3):
            for t in ((i,j,k),(i,k,j)):
                H=[]
                for a,b in zip(t,t[1:]+t[:1]):
                    p,q=W[a][1],W[b][0]
                    if p<q and not set(range(p,q))<=Z:break
                    H.append(P.intersection(range(q,p)))
                else:save(t,H)
    return tuple(sorted(S,key=lambda r:(sum(x!=0 for x in r),sum(abs(x) for x in r),r))[:110])

def domain(g,j,checker=False):
    D=dict(project(g,j,checker))
    for row in cycles(g,checker):D[row]=min(D.get(row,0),0)
    return list(D.items())
