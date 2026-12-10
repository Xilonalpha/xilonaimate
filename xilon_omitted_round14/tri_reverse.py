"""Sort the two lower monomials of an isolated physical trinomial."""
from collections import defaultdict
from backwards import backlinks

def edges(g,j,checker=False):
    if checker:
        return tuple(i for i in range(len(g)-2)
                     if j not in (i+1,i+2) and g[i]==(i,i)
                     and g[i+1]==(i+1,i)
                     and all(i+1 not in row for row in g[i+2:]))
    U=defaultdict(set)
    for k,row in enumerate(g):
        for v in row:U[v].add(k)
    return tuple(i for i in range(len(g)-2)
                 if j not in (i+1,i+2) and g[i]==(i,i)
                 and g[i+1]==(i+1,i) and U[i+1]=={i+1})

def canonical(g,j,checker=False):
    D=dict(backlinks(g,j,checker,True));n=len(g)
    for i in edges(g,j,checker):
        a=tuple(int(x==i+1)-int(x==i) for x in range(n))
        D[a]=min(D.get(a,0),0)
    return list(D.items())

def zero_canonical(g,j,checker=False):
    """Retain the projected copy constraints from concentrating doublings."""
    n=len(g);D=dict(canonical(g,j,checker))
    Z={i+1 for i in edges(g,j,checker)}
    Z.update(k for i,(p,q) in enumerate(g) for k in range(p+1,i+1))
    M={i for i,row in enumerate(g) if row==(i,i)}
    if Z&M:
        D[(1,)+(0,)*(n-1)]=-1
        return list(D.items())
    if checker:
        A=[{k for k in range(q+1,i+1) if k not in Z} for i,(p,q) in enumerate(g)]
        B=[{k for k in range(q,i+1) if k not in Z} for i,(p,q) in enumerate(g)]
        def inside(t,i):return B[t]<=A[i]
        def toll(t,i):return len(M.intersection(A[i]-B[t]))
    else:
        bits=sum(1<<i for i in Z);must=sum(1<<i for i in M)
        B=[((1<<(i+1))-(1<<q))&~bits for i,(p,q) in enumerate(g)]
        A=[B[i]&~(1<<q) for i,(p,q) in enumerate(g)]
        def inside(t,i):return (B[t]&~A[i])==0
        def toll(t,i):return (must&A[i]&~B[t]).bit_count()
    def add(a,b):
        D[a]=min(D.get(a,b),b)
    for i in range(n):
        if not B[i]:add(tuple(int(x==i) for x in range(n)),0)
        for t in range(n):
            if t==i or not inside(t,i):continue
            add(tuple(int(x==t)-int(x==i) for x in range(n)),-toll(t,i))
    return list(D.items())
