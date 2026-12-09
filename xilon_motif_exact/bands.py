"""Exact dyadic signs and positive digit weights without expanding huge gaps."""
from collections import Counter


def summarize(terms):
    """Terms are (integer exponent, signed integer coefficient).

    Returns cut spacing and (base exponent, signed integer) bands, low first.
    Integer widths depend on the input support, not on the largest exponent.
    """
    hist=Counter()
    for exponent,coeff in terms:
        hist[exponent]+=coeff
    occupied=sorted((e,c) for e,c in hist.items() if c)
    spacing=sum(abs(c) for _,c in occupied).bit_length()
    if not occupied:
        return spacing,[]
    out=[]
    base=prev=occupied[0][0]
    value=0
    for e,c in occupied:
        if e-prev>=spacing:
            out.append((base,value))
            base,value=e,0
        value+=c<<(e-base)
        prev=e
    out.append((base,value))
    return spacing,out


def sign(terms):
    for _,v in reversed(summarize(terms)[1]):
        if v:
            return 1 if v>0 else -1
    return 0


def weight(terms):
    ts=list(terms)
    if any(v<0 for _,v in ts):
        raise ValueError('only positive decompositions admit additive band weights')
    return sum(v.bit_count() for _,v in summarize(ts)[1])


def polys(graph):
    """Repeatedly shift and add sparse formal polynomials."""
    out=[(0,)]
    for i,(p,q) in enumerate(graph):
        out.append(out[p]+tuple(s|(1<<i) for s in out[q]))
    return out


def evaluate(support,g,subtract=None):
    e={0:0}
    out=[]
    for mask in support:
        if mask not in e:
            e[mask]=-sum(g[i] for i in range(len(g)) if mask>>i&1)
        out.append((e[mask],1))
    if subtract is not None:
        out.append((subtract,-1))
    return out
