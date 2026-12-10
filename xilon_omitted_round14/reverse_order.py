"""Use the opposite canonical order while retaining physical copy windows."""
from hybrid_order import blocks
from tri_reverse import zero_canonical
from backwards import backlinks
def reverse_domain(g,j,checker=False):
    T,P=blocks(g,j,checker)
    D=dict(zero_canonical(g,j,checker) if T else backlinks(g,j,checker,True));n=len(g)
    for t in P:
        a=tuple(int(x==t+1)-int(x==t) for x in range(n));D[a]=min(D.get(a,0),0)
    return list(D.items())
