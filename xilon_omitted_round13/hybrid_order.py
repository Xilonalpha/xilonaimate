"""Combine independent physical binomial and trinomial rewrites."""
from pure_order import physical_edges
from tri_order import edges as tri_edges,zero_canonical
from backwards import backlinks
def blocks(g,j,checker=False):
    tri=tri_edges(g,j,checker)
    moved={v for t in tri for v in (t,t+1)}
    pure=tuple(t for t in physical_edges(g,j,checker) if t not in moved and t+1 not in moved)
    return tri,pure
def domain(g,j,checker=False):
    T,P=blocks(g,j,checker)
    # The binomial switches are disjoint from all trinomial modules.
    # After sorting the binomial stretches, do the trinomial moves;
    # neither class changes any gap order already imposed by the other.
    D=dict(zero_canonical(g,j,checker) if T else backlinks(g,j,checker,True));n=len(g)
    for t in P:
        a=tuple(int(x==t)-int(x==t+1) for x in range(n));D[a]=min(D.get(a,0),0)
    return list(D.items())
