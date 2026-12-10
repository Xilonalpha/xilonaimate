"""Canonicalize independent trinomial factors and binomial stretches differently."""
from hybrid_order import blocks
from backwards import backlinks
from tri_order import zero_canonical as rising
from tri_reverse import zero_canonical as falling

def alternate(g,j,checker=False,mode='tri-rising'):
    if mode not in ('tri-rising','tri-falling'):
        raise ValueError('unknown alternate order')
    T,P=blocks(g,j,checker)
    n=len(g)
    reverse_binomial=mode=='tri-rising'
    tri=rising if reverse_binomial else falling
    D=dict(tri(g,j,checker) if T else backlinks(g,j,checker,True))
    for t in P:
        p,q=(t+1,t) if reverse_binomial else (t,t+1)
        a=tuple(int(x==p)-int(x==q) for x in range(n))
        D[a]=min(D.get(a,0),0)
    return list(D.items())
