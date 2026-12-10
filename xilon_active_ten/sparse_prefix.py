"""Dyadic sparse-prefix contradiction with a common ancestry factor."""
from functools import lru_cache
from fractions import Fraction
from itertools import product

@lru_cache(maxsize=256)
def factors(g,u,v):
    # Rebuild the recurrence after cutting each common dominator.
    ans=[]
    for r in range(min(u,v),0,-1):
        supports=[None]*r+[(0,)]
        for k in range(r,max(u,v)):
            a,b=g[k];L,R=supports[a],supports[b]
            supports.append(None if L is None or R is None else L+tuple(m|(1<<k) for m in R))
        if supports[u] is not None and supports[v] is not None:
            ans.append((r,supports[u],supports[v]))
    return tuple(ans)

def value(P,x,lower):
    # Capping lower exponent bounds downwards only enlarges the upper
    # value; suppressing terms on huge upper bounds only lowers the lower value.
    terms=[]
    for m in P:
        d=0
        while m:
            t=m&-m;m-=t;i=t.bit_length()-1
            g=x[i]
            if lower and (g is None or g>1100):break
            d+=min(g,1100)
        else:terms.append(d)
    if not terms:return Fraction(0)
    w=max(terms)
    return Fraction(sum(1<<(w-d) for d in terms),1<<w)

def strictly_below(q,m):
    """Greatest nonnegative m-bit dyadic strictly below q>0."""
    out=Fraction(0)
    for _ in range(m):
        p=q-out
        n,d=p.numerator,p.denominator
        h=n.bit_length()-d.bit_length()
        a=Fraction(1<<h,1) if h>=0 else Fraction(1,1<<-h)
        while a>=p:a/=2
        out+=a
    return out

def leaf(g,j,lo,hi,tag,cap_cache=None):
    if not isinstance(tag,list) or len(tag)!=4:return False
    _,a,b,r=tag
    if type(a) is not int or type(b) is not int or a not in (0,1) or b not in (0,1) or type(r) is not int:return False
    g=tuple(map(tuple,g));n=len(g)
    u,H=((j,2),(n,4))[a];v,K=((j-1,2),(n-1,4))[b]
    from check_head import carry,packed_coefficients,fixed_input,polys
    fs=next(((A,B) for rr,A,B in factors(g,u,v) if rr==r),None)
    if fs is None:return False
    A,B=fs
    V=value(B,hi,True)
    if not V:return False
    U=value(A,lo,False)
    if cap_cache is None:cap_cache={}
    if r not in cap_cache:
        P=tuple(polys(g)[r])
        cap_cache[r]=min(max(0,carry(g,j,lo,hi)[r]),packed_coefficients(P,fixed_input(P,lo,hi))[2])
    return strictly_below(K/V,cap_cache[r])*U<H

def propose(g,j,lo,hi):
    g=tuple(map(tuple,g));n=len(g);cache={}
    for a,b in ((1,1),(0,0),(1,0),(0,1)):
        u=(j,n)[a];v=(j-1,n-1)[b]
        for r,_,_ in factors(g,u,v):
            tag=['sparse-prefix',a,b,r]
            if leaf(g,j,lo,hi,tag,cache):return tag
