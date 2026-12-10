"""Regression for moved second rises and the terminal factor order."""
import scope16
from suffix_cover import options,independently
from test_pure_order import numeric,evaluation
from terminal import domain,start,has_mixed
from hybrid_order import blocks
from test_tri_order import permute as sort_tri
from lightweight import checked
from random import Random

def test(N=4000):
    r=Random(1702);exchange=relocated=ordered=mixed=0
    for _ in range(N):
        g=[];x=[];d=[]
        while len(g)<10:
            i=len(g);a,b=r.randrange(1,6),r.randrange(1,6)
            if r.randrange(3):
                g.append((i,i));x.append(a);d.append(a+r.randrange(3))
            else:
                D=max(a,b)+r.randrange(3);z=r.randrange(min(b,D-a)+1)
                g.extend([(i,i),(i+1,i)]);x.extend([a,b]);d.extend([D-z,z])
            A=evaluation(g,x);n=next((k for k in range(1,len(A)) if A[k]>=4),None)
            if n is None:continue
            j=next(k for k in range(1,n) if A[k]>=2)
            gg=tuple(g[:n]);xx=x[:n];dd=d[:n]
            for a0 in range(n-1):
                for b0 in range(a0+1,n):
                    W=options(gg,j,a0,b0)
                    if not W:continue
                    assert W==independently(gg,j,[a0,b0])
                    t=W[-1][0]
                    y=xx[:a0]+xx[b0:]+xx[a0:b0];D=dd[:a0]+dd[b0:]+dd[a0:b0]
                    assert numeric(gg,xx,dd)==numeric(t,y,D)
                    B=evaluation(t,y)
                    r0=next(i for i,v in enumerate(B) if v>=4)
                    j0=next(i for i,v in enumerate(B) if v>=2)
                    assert 2<=j0<r0<=n and (t[:r0],j0) in W
                    c=checked(t[:r0],j0);e=checked(t[:r0],j0,True)
                    assert c==e
                    if c is not None:
                        assert c[0]=='weight' and numeric(t[:r0],y[:r0],D[:r0]).bit_count()<=c[1]
                    exchange+=1;relocated+=r0!=n
            a0=start(gg)
            if j<=a0<=n-2:
                Y=sorted(zip(xx[a0:],dd[a0:]),reverse=True)
                y=xx[:a0]+[v for v,_ in Y];D=dd[:a0]+[v for _,v in Y]
                assert numeric(gg,xx,dd)==numeric(gg,y,D)
                B=evaluation(gg,y)
                assert [v>=2 for v in A[:a0+1]]==[v>=2 for v in B[:a0+1]]
                assert B[n-1]<4<=B[n]
                T=domain(gg,j)
                assert dict(T)==dict(domain(gg,j,True))
                assert all(sum(x*y for x,y in zip(row,y))<=rhs for row,rhs in T)
                ordered+=1
                if has_mixed(gg,j):
                    T,P=blocks(gg,j)
                    P=tuple(k for k in P if k+1<a0)
                    while True:
                        k=next((k for k in P if y[k]>y[k+1]),None)
                        if k is None:break
                        y[k],y[k+1]=y[k+1],y[k]
                        D[k],D[k+1]=D[k+1],D[k]
                    if T:y,D=sort_tri(gg,j,y,D)
                    assert numeric(gg,xx,dd)==numeric(gg,y,D)
                    M=domain(gg,j,mixed=True)
                    assert dict(M)==dict(domain(gg,j,True,True))
                    assert all(sum(x*v for x,v in zip(row,y))<=rhs for row,rhs in M)
                    mixed+=1
            break
    assert min(exchange,relocated,ordered)>50
    print(dict(chains=N,terminal_exchanges=exchange,moved_second_rise=relocated,canonical_runs=ordered,mixed_runs=mixed))
if __name__=='__main__':test()
