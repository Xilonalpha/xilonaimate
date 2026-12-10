"""Extract a discrete exponent inequality from a strict mixed-arm chronology."""
from fractions import Fraction

def guards(g,lo):
    n=len(g)
    for k in range(1,n):
        p,q=g[k-1];a,b=g[k]
        if a!=b or a!=p or a!=k-1 or not 0<=q<p:continue
        if any(g[t]!=(t,t) for t in range(q,p)):continue
        # U_(k+1)>U_k iff (U_p/U_q)*2^-g_k>2^-g_(k-1).
        # When U_p/U_q <= 2^h, strictness implies g_k-g_(k-1)<=h-1.
        z=Fraction(1)
        for t in range(q,p):z*=1+Fraction(1,1<<min(lo[t],128))
        h=0
        while z>1<<h:h+=1
        row=tuple(int(i==k)-int(i==k-1) for i in range(n))
        yield k,(row,h-1)
