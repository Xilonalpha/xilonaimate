"""Adjacency-preserving physical exchange of a binomial and a trinomial."""
from collections import defaultdict,deque

def neighbors(g,j,checker=False):
    h=len(g)
    if not checker:
        U=defaultdict(set)
        for k,r in enumerate(g):
            for v in r:U[v].add(k)
    for i in range(h-2):
        if i+3==h or i+1<=j<=i+3:continue
        L=((i,i),(i+1,i+1),(i+2,i+1))
        R=((i,i),(i+1,i),(i+2,i+2))
        A=g[i:i+3]
        if A not in (L,R):continue
        if checker:
            if any(set(row).intersection(range(i,i+3)) for row in g[i+3:]):continue
        elif any(k>=i+3 for v in range(i,i+3) for k in U[v]):continue
        B=R if A==L else L
        yield g[:i]+B+g[i+3:],i

def paths(g,j,available,max_nodes=2048):
    Q=deque([(g,())]);seen={g}
    while Q:
        t,p=Q.popleft()
        if p and (t,j) in available:return t,p
        for v,i in neighbors(t,j):
            if v not in seen and len(seen)<max_nodes:seen.add(v);Q.append((v,p+(i,)))
    return None

def check_path(g,j,path):
    for i in path:
        S=[v for v,k in neighbors(g,j,True) if k==i]
        if len(S)!=1:raise ValueError('illegal module exchange')
        g=S[0]
    return g
