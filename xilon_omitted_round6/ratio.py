"""Exact multiplicative path bounds on ratios of normalized positive values."""
from fractions import Fraction as Q
from functools import lru_cache
from mantissa_grid import logfloor
S=1<<30
P=Q(S)
def up(x):
    y=x*P
    return Q(-(-y.numerator//y.denominator),S)
def dn(x):
    y=x*P
    return Q(y.numerator//y.denominator,S)
def lg(x):return logfloor(x.numerator,x.denominator)
@lru_cache(maxsize=256)
def bounds(g,j,L,H):
    n=len(g);e=[int(v>=j)+int(v>=n) for v in range(n+1)]
    D=[[Q(1) if b<=a else Q(1<<(e[b]-e[a]+1)) for b in range(n+1)] for a in range(n+1)]
    for a in range(n+1):
        for b in range(a):
            k=e[a]-e[b]-1
            if k>0:D[a][b]=Q(1,1<<k)
    for _ in range(2):
        for i,(p,q) in enumerate(g):
            v=i+1;l,h=L[i],H[i]
            upper=D[p][q];lower=1/D[q][p]
            x=up(upper/(1<<l)) if l<=36 else Q(1,S)
            y=dn(lower/(1<<h)) if h is not None and h<=36 else Q(0)
            D[p][v]=min(D[p][v],1+x)
            D[v][p]=min(D[v][p],up(1/(1+y)))
        # Exact rationals: do not round path composition. This closure
        # dominates every sequence of outward-rounded producer paths.
        for k in range(n+1):
            for a in range(n+1):
                u=D[a][k]
                for b in range(n+1):
                    D[a][b]=min(D[a][b],u*D[k][b])
                if D[a][a]<1:return None
    LL=[];HH=[]
    for i,(p,q) in enumerate(g):
        v=i+1;x=1/D[v][p]-1;y=D[p][v]-1
        if y<=0:return None
        LL.append(max(0,-lg(y*D[q][p])))
        HH.append(lg(D[p][q]/x) if x>0 else None)
    return LL,HH
def project(g,j,lo,hi):return bounds(tuple(map(tuple,g)),j,tuple(lo),tuple(hi))
def ratio_empty(g,j,lo,hi):return project(g,j,lo,hi) is None
def ratio_cut(g,j,lo,hi,high,i,z,k):
    if k!=0:return False
    R=project(g,j,lo,hi)
    if R is None:return True
    b=R[high][i];return b is not None and (z>=b if high else z<=b)
