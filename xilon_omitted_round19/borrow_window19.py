"""Normalize a pure run whose entry is borrowed only as a later minor."""
from sum_copy19 import project
from hybrid_order import blocks

def geometry(g,w,checker=False):
    if not isinstance(w,list) or len(w)!=2 or any(type(x) is not int for x in w):return False
    a,c=w;n=len(g)
    if not 0<=a<c-1<n-1 or not all(g[t]==(t,t) for t in range(a,c)):return False
    if checker:
        if any(v in range(a+1,c) for z in g[c:] for v in z):return False
        return not any(z[0]==a for z in g[c:]) and any(z[1]==a for z in g[c:])
    return (any(q==a for p,q in g[c:]) and
            not any(a<=p<c or a<q<c for p,q in g[c:]))

def placements(g,j,w):
    if not geometry(g,w,True):raise ValueError('bad borrowed window')
    a,c=w
    return list(range(j,c+1)) if a<j<=c else [j]

def plans(g,j):
    n=len(g)
    for a in range(n-2):
        for c in range(a+2,n):
            if any(g[t]!=(t,t) for t in range(a,c)):break
            w=[a,c]
            if geometry(g,w):yield w

def domain(g,j,w,checker=False,mixed=False):
    if not geometry(g,w,checker):raise ValueError('bad borrowed window')
    a,c=w
    if not mixed:return project(g,j,checker,range(a+1,c),[(a,c)])
    T,P=blocks(g,j,checker)
    T=tuple(t for t in T if t+1<a or t>=c)
    P=tuple(t for t in P if t+1<a or t>=c)
    D=dict(project(g,j,checker,range(a+1,c),[(a,c)],fixed_zero=(t+1 for t in T)))
    for t in (*T,*P):
        v=tuple(int(i==t)-int(i==t+1) for i in range(len(g)))
        D[v]=min(D.get(v,0),0)
    return list(D.items())
