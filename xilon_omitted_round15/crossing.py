"""Scalar module exchange allowing the first retained rise to relocate."""
from cross_scalar import swap
def cover(g,j,witness,checker=False):
    if len(witness)!=3:raise ValueError('bad crossing witness')
    a,b,c=witness
    if not 0<=a<b<c<len(g) or not a<j<=c:raise ValueError('does not cross first rise')
    # j=0 disables the same-binade guard while retaining all read guards.
    t=swap(g,0,a,b,c,check=checker)
    if t is None or t==g:raise ValueError('invalid crossing module exchange')
    return t,range(max(2,a+1),c+1)

def candidates(g,j):
    n=len(g)
    for a in range(j):
        for b in range(a+1,n-1):
            if min(q for _,q in g[a:b])<a:break
            for c in range(max(j,b+1),n):
                if min(q for _,q in g[b:c])<b:break
                t=swap(g,0,a,b,c)
                if t is not None and t!=g:yield t,range(max(2,a+1),c+1),(a,b,c)
