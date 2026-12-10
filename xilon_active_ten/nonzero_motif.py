"""Nonzero two-arm join: charge only equality slices of the pure factors."""
from itertools import combinations
from motif import geometry
from relation_kernel import cases
from equal_joins import leaf as equal_join

def reduce(g,D,L,H,T,work):
    g=tuple(map(tuple,g));c=geometry(g)
    if c is None:return False
    q,p,k=c;n=len(g)
    E=tuple((*range(q),*range(k+2,n)))
    pure=tuple((*range(q,p),*E));d=p-q;m=len(E)
    if L[k]<1 or L[k+1]<1 or any(L[i]<1 for i in pure):return False
    if not any(b<=1 and all(c==int(i==k)-int(i==k-1) for i,c in enumerate(row)) for row,b in D):return False
    if 3*(1<<(m+d-1))+(1<<m)>T:return False
    # If all pure gaps are distinct and R>=2, the first noncanonical
    # factor against G consecutive ones leaves exactly G ones:
    # (2^G-1)(1+2^a)=2^(G+a)+(2^G-1-2^a), a<G.
    # This halves the ordinary cap on R and pays for all three copies
    # of R plus the extra shifted F. If R<2 and y,z are unequal
    # positive powers <=1/2, y+z<=3/4 and x*z<=2*y*z<=1/4.
    # Thus U<=2R<4. When y=z, independently use the equal-join guard.
    if not equal_join(g,[*D,*cases(n,k,k+1,0)[1]],L,H,T,['equal-join']):return False
    for a,b in combinations(sorted(pure),2):
        if H[a] is not None and H[a]<L[b] or H[b] is not None and H[b]<L[a]:continue
        row=cases(n,a,b,0)[1]
        l=list(L);h=list(H);v=max(L[a],L[b])
        upper=min((x for x in (H[a],H[b]) if x is not None),default=None)
        l[a]=l[b]=v;h[a]=h[b]=upper
        if not work(tuple(l),tuple(h),row):return False
    return True
