"""Check descending canonical order by physically replaying integer examples."""
import screen14
from hybrid_order import blocks
from reverse_order import reverse_domain
from test_pure_order import numeric,evaluation
from random import Random

def one(g,j,x,d):
    T,P=blocks(g,j)
    if not T and not P:return False
    assert (T,P)==blocks(g,j,True)
    y=x[:];D=d[:]
    while True:
        t=next((i for i in P if y[i]<y[i+1]),None)
        if t is None:break
        y[t],y[t+1]=y[t+1],y[t];D[t],D[t+1]=D[t+1],D[t]
    for i in T:
        if y[i]<y[i+1]:y[i],y[i+1]=y[i+1],y[i]
        D[i]+=D[i+1];D[i+1]=0
    assert numeric(g,x,d)==numeric(g,y,D)
    A,B=evaluation(g,x),evaluation(g,y)
    assert A[-1]==B[-1]
    lev=lambda S:[1 if z<2 else 2 if z<4 else 3 for z in S]
    assert lev(A)==lev(B) and all(B[k-1]<B[k] for k in range(1,len(B)))
    U=reverse_domain(g,j)
    assert dict(U)==dict(reverse_domain(g,j,True))
    assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in U)
    return y!=x

def test(N=2000):
    r=Random(1701);changed=0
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
            changed+=one(tuple(g[:q]),j,x[:q],d[:q])
            break
    assert changed>50
    print(dict(chains=N,changed=changed))
if __name__=='__main__':test()
