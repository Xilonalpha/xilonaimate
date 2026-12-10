"""Ascending normalized multipliers on an isolated pure terminal run."""
from backwards import backlinks
from hybrid_order import blocks
from tri_order import zero_canonical

def start(g):
    a=len(g)
    while a and g[a-1]==(a-1,a-1):a-=1
    return a

def domain(g,j,checker=False,mixed=False):
    a=start(g);n=len(g)
    if n-a<2 or j>a:raise ValueError('run contains first rise or is too short')
    if checker:
        # Derive the terminal run length from the last nonpure operation.
        a=1+max((i for i,row in enumerate(g) if row!=(i,i)),default=-1)
    T,P=blocks(g,j,checker) if mixed else ((),())
    P=tuple(k for k in P if k+1<a)
    if any(k+1>=a for k in T):raise ValueError('intersecting rewrite supports')
    D=dict(zero_canonical(g,j,checker) if T else backlinks(g,j,checker,True))
    for k in P:
        vec=tuple(int(i==k)-int(i==k+1) for i in range(n))
        D[vec]=min(D.get(vec,0),0)
    for k in range(a,n-1):
        # Below, larger gaps give smaller factors.
        vec=tuple(int(i==k+1)-int(i==k) for i in range(n))
        D[vec]=min(D.get(vec,0),0)
    return list(D.items())

def has_mixed(g,j):
    a=start(g);T,P=blocks(g,j)
    return any(k+1<a for k in (*T,*P))
