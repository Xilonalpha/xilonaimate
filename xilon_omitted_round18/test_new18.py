"""Finite integer regressions for common-minor sorting and separated lifts."""
import scope18
from random import Random
from test_pure_order import numeric,evaluation
from lift18 import expand,independent
from shared_copy18 import options,targets,domain

def test(N=4000):
    r=Random(1705);L=C=X=0
    for _ in range(N):
        q0=r.randrange(0,3);a0=q0+r.randrange(1,3)
        c0=a0+r.randrange(2,5)
        g=[];d=[];x=[]
        for i in range(10):
            d.append(r.randrange(1,5))
            q=q0 if a0<=i<c0 else i
            g.append((i,q))
            if q==i:x.append(r.randrange(1,d[i]+1))
            else:
                z=sum(d[q+1:i+1]);x.append(z+r.randrange(d[q]+1))
        A=evaluation(g,x);n=next((k for k in range(1,len(A)) if A[k]>=4),None)
        if n is None:continue
        j=next(k for k in range(1,n) if A[k]>=2)
        gg=tuple(g[:n]);xx=x[:n];dd=d[:n];Y=numeric(gg,xx,dd)
        for a in range(n):
            H=expand(gg,j,a)
            if H is None:continue
            t,k=H;K=Y.bit_length()+2
            y=xx[:a]+[K]+xx[a:];D=dd[:a]+[K]+dd[a:]
            Z=numeric(t,y,D)
            assert Z==Y*((1<<K)+1) and Z.bit_count()==2*Y.bit_count()
            B=evaluation(t,y)
            assert next(i for i,v in enumerate(B) if v>=4)==n+1
            assert next(i for i,v in enumerate(B) if v>=2)==k
            assert independent(gg,j,[a])==H
            L+=1
        for w in options(gg):
            a,c=w;v=xx[:a]+sorted(xx[a:c])+xx[c:]
            assert numeric(gg,v,dd)==Y
            B=evaluation(gg,v)
            s=next(i for i,t in enumerate(B) if t>=4)
            k=next(i for i,t in enumerate(B) if t>=2)
            assert (gg[:s],k) in targets(gg,j,w)
            G=domain(gg[:s],k,[a,min(c,s)])
            assert dict(G)==dict(domain(gg[:s],k,[a,min(c,s)],checker=True))
            assert all(sum(x*y for x,y in zip(row,v))<=rhs for row,rhs in G)
            C+=1;X+=v!=xx
    assert min(L,C,X)>50
    print(dict(chains=N,lift_realizations=L,common_minor_runs=C,actual_reorders=X))
if __name__=='__main__':test()
