"""Finite integer and symbolic regression for copy-window projections."""
import scope19
from random import Random
from test_pure_order import numeric,evaluation
from sum_copy19 import project
from borrow_window19 import geometry,placements,domain

def test(N=4000):
    r=Random(1706);tested=swaps=first_moved=0
    for _ in range(N):
        a=r.randrange(0,4);c=a+r.randrange(2,5)
        g=[];d=[];x=[]
        for i in range(10):
            d.append(r.randrange(1,7))
            q=a if i==c else i
            g.append((i,q))
            if q==i:x.append(r.randrange(1,d[i]+1))
            else:x.append(sum(d[q+1:i+1])+r.randrange(d[q]+1))
        A=evaluation(g,x);n=next((k for k in range(1,len(A)) if A[k]>=4),None)
        if n is None:continue
        j=next(k for k in range(1,n) if A[k]>=2)
        gg=tuple(g[:n]);xx=x[:n];dd=d[:n];Y=numeric(gg,xx,dd)
        P=project(gg,j);Q=project(gg,j,True)
        assert dict(P)==dict(Q)
        assert all(sum(a*b for a,b in zip(row,xx))<=rhs for row,rhs in P)
        tested+=1
        w=[a,c]
        if not geometry(gg,w):continue
        assert geometry(gg,w,True)
        h=sorted(xx[a:c],reverse=True)
        y=xx[:a]+h+xx[c:]
        d1=sum(dd[a:c])-sum(h[1:])
        assert d1>=dd[a] and d1>=h[0]
        D=dd[:a]+[d1]+h[1:]+dd[c:]
        assert numeric(gg,y,D)==Y
        B=evaluation(gg,y)
        assert B[n]>=4 and B[n-1]<4
        k=next(i for i,v in enumerate(B) if v>=2)
        assert k in placements(gg,j,w)
        U=domain(gg,k,w)
        assert dict(U)==dict(domain(gg,k,w,True))
        assert all(sum(s*v for s,v in zip(row,y))<=rhs for row,rhs in U)
        swaps+=y!=xx;first_moved+=k!=j
    assert min(tested,swaps)>150
    print(dict(chains=N,physical_copies=tested,actual_reorders=swaps,relocated_first=first_moved))
if __name__=='__main__':test()
