"""Canonical permutations of closed, no-rise runs of pure binomial steps."""
from collections import Counter

def blocks(g,j):
    n=len(g)
    uses=Counter(p for pair in g for p in set(pair))
    groups=[]
    a=0
    while a<n:
        if g[a]!=(a,a) or a+1 in (j,n):
            a+=1;continue
        b=a+1
        while b<n and b+1 not in (j,n) and g[b]==(b,b) and uses[b]==1:
            b+=1
        if b-a>1:groups.append(tuple(range(a,b)))
        a=b
    return tuple(groups)

def canonical_domain(g,j):
    from family_heads import domain
    D=domain(g,'colored',j)
    groups=blocks(g,j)
    moved={v for B in groups for v in B}
    if not groups:return D
    # Keep restrictions on unchanged variables; the only necessary pure
    # restrictions used on a permuted gap are nonnegativity and gap >= 1.
    D=[(c,b) for c,b in D if not any(c[v] for v in moved)]
    n=len(g)
    for r in sorted(moved):
        D.append((tuple(-int(x==r) for x in range(n)),-1))
    for B in groups:
        for u,v in zip(B,B[1:]):
            D.append((tuple(int(x==u)-int(x==v) for x in range(n)),0))
    return D
