"""Canonical permutations of isolated binomial factors within one binade."""
from collections import defaultdict
from family_heads import domain
from cross_order import dominator

def edges(g,j,checker=False):
    n=len(g);S=[]
    if not checker:
        uses=defaultdict(set)
        for k,r in enumerate(g):
            for u in r:uses[u].add(k)
        for i in range(n-1):
            if (i+1 not in (j,n) and i+2 not in (j,n)
                and g[i]==(i,i) and g[i+1]==(i+1,i+1)
                and uses[i+1]=={i+1}):S.append(i)
    else:
        for i,(p,q) in enumerate(g[:-1]):
            if i+1==j or i+2==j or i+2==n:continue
            if (p,q)!=(i,i) or g[i+1]!=(i+1,i+1):continue
            if all(i+1 not in pair for pair in g[i+2:]):S.append(i)
    return tuple(S)

def canonical(g,j,checker=False):
    n=len(g);E=edges(g,j,checker)
    moved={v for i in E for v in (i,i+1)}
    D={a:b for a,b in domain(g,'colored',j) if not any(a[i] for i in moved)}
    # All permuted factors had g>=1, which remains true after sorting.
    for i in moved:D[tuple(-int(x==i) for x in range(n))]=-1
    for i in E:D[tuple(int(x==i)-int(x==i+1) for x in range(n))]=0
    return dominator(g,j,D.items(),checker)

def physical_edges(g,j,checker=False):
    E=edges(g,j,checker)
    if checker:
        return tuple(i for i in E if all(i not in a for a in g[i+1:]))
    U=defaultdict(set)
    for k,row in enumerate(g):
        for v in row:U[v].add(k)
    return tuple(i for i in E if U[i]=={i})

def physical(g,j,checker=False):
    from xilon_pure_domain_adapter import physical_base
    D=dict(physical_base(g,j,checker));n=len(g)
    for i in physical_edges(g,j,checker):
        a=tuple(int(x==i)-int(x==i+1) for x in range(n))
        D[a]=min(D.get(a,0),0)
    return list(D.items())
