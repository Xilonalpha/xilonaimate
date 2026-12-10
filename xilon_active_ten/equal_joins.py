"""Close the equal join/second-arm gap in every two-arm motif."""
from motif import geometry

def leaf(g,D,L,H,T,tag):
    if tag!=['equal-join']:return False
    g=tuple(map(tuple,g));c=geometry(g)
    if c is None:return False
    q,p,k=c;n=len(g)
    b=tuple(int(i==k)-int(i==k+1) for i in range(n))
    if not (L[k]==H[k]==L[k+1]==H[k+1]
            or ((b,0) in D and (tuple(-x for x in b),0) in D)):return False
    m=q+n-(k+2)
    d=p-q
    N=m+d+1
    # w(2^a)=1. If g_y=0 or 1, (1+2*y) is a
    # two-bit factor or just a shift, respectively. g_y=0 gives 3;
    # then join shift is zero as well and the known 2P+yP+x applies.
    # The normalized existing pure step need not be >=1 everywhere,
    # but a gap 0 in any exterior/bridge binomial only cuts its weight.
    if L[k]<1:return False
    if 3*(1<<(N-2))+(1<<m)>T:return False
    # Equality gives U=R+x*y*F, R=P*F*(1+2*y). If a gap is zero
    # or two positive gaps repeat, R loses at least 2^(N-2) atoms.
    # With all positive distinct gaps and R>=2, the first noncanonical
    # gap yields at least the same deficit by the canonical-head lemma.
    # Otherwise U<=R+F<=2R<4 because F divides R and x*y<=1.
    return True
