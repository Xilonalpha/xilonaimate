"""Finite integer regression for the two new canonicalization rules."""
from screen15 import verify_head
from crossing import candidates,cover
from alternate import alternate
from test_pure_order import numeric,evaluation
from hybrid_order import blocks
from random import Random

def test(N=6000):
    r=Random(1701);exchanges=relocated=alternates=0
    for _ in range(N):
        g=[];x=[];d=[]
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
            gg=tuple(g[:q]);xx=x[:q];dd=d[:q]
            for t,J,w in candidates(gg,j):
                a,b,c=w
                assert cover(gg,j,w,checker=True)==(t,J)
                y=xx[:a]+xx[b:c]+xx[a:b]+xx[c:]
                D=dd[:a]+dd[b:c]+dd[a:b]+dd[c:]
                assert numeric(gg,xx,dd)==numeric(t,y,D)
                B=evaluation(t,y)
                assert B[-1]==A[q] and all(B[k-1]<B[k]<4 for k in range(1,q))
                k=next(k for k in range(1,q) if B[k]>=2)
                assert k in J
                exchanges+=1;relocated+=k!=j
            T,P=blocks(gg,j)
            if T and P:
                for m in ('tri-rising','tri-falling'):
                    y=xx[:];D=dd[:]
                    sign=1 if m=='tri-rising' else -1
                    while True:
                        t=next((i for i in P if sign*y[i]<sign*y[i+1]),None)
                        if t is None:break
                        y[t],y[t+1]=y[t+1],y[t];D[t],D[t+1]=D[t+1],D[t]
                    for i in T:
                        if sign*y[i]>sign*y[i+1]:y[i],y[i+1]=y[i+1],y[i]
                        D[i]+=D[i+1];D[i+1]=0
                    assert numeric(gg,xx,dd)==numeric(gg,y,D)
                    B=evaluation(gg,y)
                    assert all((A[k]>=2)==(B[k]>=2) for k in range(1,q))
                    U=alternate(gg,j,mode=m)
                    assert dict(U)==dict(alternate(gg,j,True,m))
                    assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in U)
                    alternates+=1
            break
    assert min(exchanges,relocated,alternates)>50
    print(dict(chains=N,crossing_exchanges=exchanges,changed_rise=relocated,mixed_direction=alternates))
if __name__=='__main__':test()
