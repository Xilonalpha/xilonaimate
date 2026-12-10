"""Verify graph exchange against actual integer and normalized endpoints."""
import screen13
from cross_modules import neighbors,check_path,paths
from test_pure_order import numeric,evaluation
from random import Random
from hybrid_order import domain as hybrid_domain,blocks
from test_tri_order import permute as sort_tri
from cross_scalar import neighbors as scalar_neighbors,check_path as check_scalar

def move(g,j,x,d):
    for h,k in neighbors(g,j):
        assert check_path(g,j,[k])==h
        assert check_path(h,j,[k])==g
        L=((k,k),(k+1,k+1),(k+2,k+1))
        m=(1,2,0) if g[k:k+3]==L else (2,0,1)
        y=x[:k]+[x[k+i] for i in m]+x[k+3:]
        D=d[:k]+[d[k+i] for i in m]+d[k+3:]
        assert numeric(g,x,d)==numeric(h,y,D)
        A,B=evaluation(g,x),evaluation(h,y)
        assert A[-1]==B[-1]
        lev=lambda S:[1 if z<2 else 2 if z<4 else 3 for z in S]
        assert lev(A)==lev(B) and all(B[k-1]<B[k] for k in range(1,len(B)))
        assert paths(g,j,{(h,j)}) is not None
        yield h
    for h,(a,b,c) in scalar_neighbors(g,j):
        assert check_scalar(g,j,[[a,b,c]])==h
        assert check_scalar(h,j,[[a,a+c-b,c]])==g
        y=x[:a]+x[b:c]+x[a:b]+x[c:]
        D=d[:a]+d[b:c]+d[a:b]+d[c:]
        assert numeric(g,x,d)==numeric(h,y,D)
        A,B=evaluation(g,x),evaluation(h,y)
        assert A[-1]==B[-1]
        lev=lambda S:[1 if z<2 else 2 if z<4 else 3 for z in S]
        assert lev(A)==lev(B) and all(B[k-1]<B[k] for k in range(1,len(B)))
        yield h

def combined(g,j,x,d):
    T,P=blocks(g,j)
    if not T or not P:return False
    assert (T,P)==blocks(g,j,True)
    y=x[:];D=d[:]
    while True:
        t=next((i for i in P if y[i]>y[i+1]),None)
        if t is None:break
        y[t],y[t+1]=y[t+1],y[t];D[t],D[t+1]=D[t+1],D[t]
    y,D=sort_tri(g,j,y,D)
    assert numeric(g,x,d)==numeric(g,y,D)
    U=hybrid_domain(g,j)
    assert dict(U)==dict(hybrid_domain(g,j,True))
    assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in U)
    return True

def test(N=8000):
    r=Random(1701);hits=swaps=mixed=0
    for _ in range(N):
        g=[];x=[];d=[];j=None
        while len(g)<10:
            i=len(g);a,b=r.randrange(1,6),r.randrange(1,6)
            if r.randrange(2):
                g.append((i,i));x.append(a);d.append(a+r.randrange(3))
            else:
                D=max(a,b)+r.randrange(3);z=r.randrange(min(b,D-a)+1)
                g.extend([(i,i),(i+1,i)]);x.extend([a,b]);d.extend([D-z,z])
            A=evaluation(g,x);n=len(g);q=next((k for k in range(1,n+1) if A[k]>=4),None)
            if q is None:continue
            j=next(k for k in range(1,q) if A[k]>=2)
            gg=tuple(g[:q])
            z=len(list(move(gg,j,x[:q],d[:q])))
            if z:hits+=1;swaps+=z
            mixed+=combined(gg,j,x[:q],d[:q])
            break
    assert hits>150 and swaps>150
    print(dict(chains=N,eligible=hits,verified_swaps=swaps,combined=mixed))
if __name__=='__main__':test()
