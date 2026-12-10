"""Isolated terminal module exchange, with a cover by shorter prefixes."""
from cross_scalar import swap

def options(g,j,a,b):
    # A dummy future row reads the unchanged endpoint and no interior state.
    n=len(g);out=swap(g+((n,n),),0,a,b,n)
    if out is None or out[:-1]==g:return []
    t=out[:-1]
    if j<=a:return [(t[:r],j) for r in range(a+1,n+1)]
    return [(t[:r],k) for r in range(max(a+2,3),n+1)
            for k in range(max(a+1,2),r)]

def independently(g,j,witness):
    if not isinstance(witness,list) or len(witness)!=2 or any(type(x) is not int for x in witness):
        raise ValueError('bad swap witness')
    a,b=witness;n=len(g)
    if not 0<=a<b<n or not 2<=j<n:raise ValueError('bad parent geometry')
    # Independently re-index the sources rather than call the producer.
    def remap(i):
        if i<b:
            if i<a:raise ValueError('old external source in first module')
            return i+n-b
        return i-(b-a)
    for p,q in g[a:b]:
        if not a<=q<=p<b:raise ValueError('external first operand')
    for p,q in g[b:n]:
        if not b<=q<=p<n:raise ValueError('external second operand')
    A=tuple((remap(p),remap(q)) for p,q in g[a:b])
    B=tuple((remap(p),remap(q)) for p,q in g[b:n])
    t=g[:a]+B+A
    if t==g or any(not 0<=q<=p<i for i,(p,q) in enumerate(t,1)):
        raise ValueError('same or invalid swapped graph')
    # Prefix level at operation a is unchanged. For each prospective
    # pair i<r, require exactly the same number of rises before a.
    before=int(j<=a)
    Q=[]
    for r in range(3,n+1):
        for i in range(2,r):
            if r<=a or int(i<=a)!=before:continue
            if before and i!=j:continue
            Q.append((t[:r],i))
    if not Q:raise ValueError('empty rise cover')
    return Q
