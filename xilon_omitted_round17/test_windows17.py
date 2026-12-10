"""Regression for phase orientation, physical factors and proof context."""
import scope17
from ordered_window17 import plans,placements,domain
from test_pure_order import numeric,evaluation
from replay17 import validate
from random import Random

def test(N=4000):
    r=Random(1703);hits=early=late=0
    for _ in range(N):
        g=[];x=[];d=[]
        while len(g)<10:
            i=len(g);a,b=r.randrange(1,6),r.randrange(1,6)
            if r.randrange(4):
                g.append((i,i));x.append(a);d.append(a+r.randrange(3))
            else:
                D=max(a,b)+r.randrange(3);z=r.randrange(min(b,D-a)+1)
                g.extend([(i,i),(i+1,i)]);x.extend([a,b]);d.extend([D-z,z])
            A=evaluation(g,x);n=next((k for k in range(1,len(A)) if A[k]>=4),None)
            if n is None:continue
            j=next(k for k in range(1,n) if A[k]>=2)
            gg=tuple(g[:n]);xx=x[:n];dd=d[:n]
            for w in plans(gg,j):
                a,c,s=w
                L=sorted(zip(xx[a:c],dd[a:c]),key=lambda k:s*k[0],reverse=True)
                y=xx[:a]+[v for v,_ in L]+xx[c:];D=dd[:a]+[v for _,v in L]+dd[c:]
                assert numeric(gg,xx,dd)==numeric(gg,y,D)
                B=evaluation(gg,y)
                assert B[n]>=4 and B[n-1]<4
                k=next(i for i,v in enumerate(B) if v>=2)
                assert k in placements(gg,j,w)
                G=domain(gg,k,w)
                assert dict(G)==dict(domain(gg,k,w,True))
                assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in G)
                if k<j:early+=1
                if k>j:late+=1
                hits+=1
            break
    assert min(hits,early,late)>20
    # A proof of a narrowed cell is never an unconditional certificate.
    g=((0,0),(1,1),(2,2))
    q=dict(head=g,first=2,status='closed',profile='sorted-cell',sort=[0,3,1],nodes=1,proof=[])
    try:validate(q,(g,2),{}, {})
    except ValueError:pass
    else:raise AssertionError('unjustified narrowing was accepted')
    print(dict(chains=N,physical_sorted_runs=hits,first_earlier=early,first_later=late))
if __name__=='__main__':test()
