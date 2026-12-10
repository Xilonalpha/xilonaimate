"""Phase-free Hamming certificates on exact affine gap equalities.

The verifier uses integer coefficients and positive dyadic arithmetic.
No particular exponent value, floating point, or external result is used.
"""
from collections import Counter, defaultdict
from fractions import Fraction


def checked_equalities(rows):
    """Extract equalities only when BOTH exact opposite inequalities occur."""
    src = set((tuple(c), b) for c,b in rows)
    return sorted((c,b) for c,b in src if any(c) and
        (tuple(-x for x in c), -b) in src and next(x for x in c if x) > 0)


def echelon(eqs, n):
    pivots = {}
    for c,b in eqs:
        if len(c)!=n or any(type(x) is not int for x in (*c,b)):
            raise ValueError('bad equality')
        v = list(map(Fraction, (*c,b)))
        for p,row in sorted(pivots.items()):
            k=v[p]
            if k:v=[x-k*y for x,y in zip(v,row)]
        i=next((i for i in range(n) if v[i]),None)
        if i is None:
            if v[-1]:return None
            continue
        k=v[i]
        pivots[i]=[x/k for x in v]
    return tuple(sorted(pivots.items()))


def quotient_cap(support, n, rows):
    """Bound weight of sum(2**(-sum(g_i for i in m)) for m in support)."""
    return cap_with_equalities(support,n,checked_equalities(rows))


def cap_with_equalities(support,n,eqs):
    r=echelon(eqs,n)
    if r is None:return 0
    coeffs=defaultdict(Counter)
    for m in support:
        if type(m) is not int or not 0<=m<(1<<n):
            raise ValueError('bad support')
        v=[Fraction(-((m>>i)&1)) for i in range(n)]
        const=Fraction(0)
        for p,row in r:
            z=v[p]
            if z:
                const+=z*row[-1]
                for i in range(p,n):v[i]-=z*row[i]
        # Shift only by integer offsets inside each key. The separated
        # fractional residual is harmless, including on empty domains.
        offs=const.numerator//const.denominator
        coeffs[tuple(v),const-offs][offs]+=1
    total=0
    for terms in coeffs.values():
        # Sparse positive carries avoid materializing extremely wide integers.
        import heapq
        queue=list(terms);heapq.heapify(queue)
        while queue:
            t=heapq.heappop(queue);k=terms.pop(t)
            total+=k&1
            if k>=2:
                if t+1 not in terms:
                    heapq.heappush(queue,t+1)
                    terms[t+1]=0
                terms[t+1]+=k//2
    return total


def alias_cap(support, n, blocks):
    """Specialization for repeated exponents, faster but same upper bound."""

    flat=[i for b in blocks for i in b]
    if any(not b for b in blocks) or len(set(flat))!=len(flat) or any(
        type(i) is not int or not 0<=i<n for i in flat):
        raise ValueError('invalid equality partition')
    masks=[sum(1<<i for i in b) for b in blocks]
    taken=sum(masks)
    counts=Counter((m&~taken,tuple((m&b).bit_count() for b in masks))
                   for m in support)
    return sum(k.bit_count() for k in counts.values())
