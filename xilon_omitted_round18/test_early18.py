"""Finite integer regression for earlier terminal rises and contextual leaves."""
import scope18
from early_terminal18 import pure_start,label_options,independent,domain
from test_pure_order import numeric,evaluation
from replay18 import validate
from random import Random

def test(N=4000):
    r=Random(1704);cases=first=second=0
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
            for a in range(pure_start(gg),n-1):
                O=label_options(gg,j,a)
                assert O==independent(gg,j,a)
                L=sorted(zip(xx[a:],dd[a:]))
                y=xx[:a]+[v for v,_ in L];D=dd[:a]+[v for _,v in L]
                assert numeric(gg,xx,dd)==numeric(gg,y,D)
                B=evaluation(gg,y)
                r0=next(i for i,v in enumerate(B) if v>=4)
                j0=next(i for i,v in enumerate(B) if v>=2)
                assert r0<=n and j0<=j and (gg[:r0],j0) in O
                T=domain(gg[:r0],j0,a)
                assert dict(T)==dict(domain(gg[:r0],j0,a,True))
                assert all(sum(x*v for x,v in zip(row,y))<=rhs for row,rhs in T)
                cases+=1;first+=j0<j;second+=r0<n
            break
    assert min(cases,first,second)>50
    g=((0,0),(1,1),(2,2))
    q=dict(head=g,first=2,status='closed',profile='descending-cell',start=1,nodes=1,proof=[])
    try:validate(q,(g,2),{}, {})
    except ValueError:pass
    else:raise AssertionError('unjustified narrowing was accepted')
    print(dict(chains=N,physical_sorted_runs=cases,first_earlier=first,second_earlier=second))
if __name__=='__main__':test()
