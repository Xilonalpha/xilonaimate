"""Exact box extrema of reduced signed dyadic polynomials."""
from collections import Counter
from itertools import product
from functools import lru_cache

@lru_cache(maxsize=256)
def terms(g,j,kind,k):
    import check_head,ratio_kernel
    if kind=='phase':
        U,V=ratio_kernel.operands(g,j,k)
    elif kind=='chron':
        U,V=check_head.core_polynomials(g,k) or ((),())
        if not U:return None
    else:raise ValueError('bad corner tag')
    C=Counter(U);C.subtract(V)
    return tuple((tuple(i for i in range(len(g)) if m>>i&1),c) for m,c in C.items() if c)

def upper_nonpositive(poly,lo,hi):
    if poly is None:return False
    axes=sorted({i for a,_ in poly for i in a})
    ends={i:(min(lo[i],1100),None if hi[i] is None or hi[i]>1100 else hi[i]) for i in axes}
    grid=[tuple(dict.fromkeys(ends[i])) for i in axes]
    for corner in product(*grid):
        X=dict(zip(axes,corner));S=0
        # A single common dyadic scale; monomials use each variable at most once.
        d=sum(t for t in corner if t is not None)
        for a,b in poly:
            q=d
            for i in a:
                t=X[i]
                if t is None:break
                q-=t
            else:S+=b<<q
        if S>0:return False
    return True

def leaf(g,j,lo,hi,tag):
    if not isinstance(tag,list) or len(tag)!=3:return False
    _,kind,k=tag
    if type(k) is not int:return False
    if not ((kind=='phase' and 0<=k<4) or (kind=='chron' and 0<=k<len(g) and g[k][0]!=k)):return False
    return upper_nonpositive(terms(tuple(map(tuple,g)),j,kind,k),lo,hi)

def propose(g,j,lo,hi):
    for k in (3,1,2,0):
        s=['corners','phase',k]
        if leaf(g,j,lo,hi,s):return s
    for k,(a,b) in enumerate(g):
        if a==k:continue
        s=['corners','chron',k]
        if leaf(g,j,lo,hi,s):return s
