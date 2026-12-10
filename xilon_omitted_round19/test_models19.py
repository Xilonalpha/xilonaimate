"""Cross-check symbolic cycles and the combined copy transformations."""
import scope19
from random import Random
from test_pure_order import numeric,evaluation
from cycle_copy19 import cycles,domain as cycle_domain
from borrow_window19 import geometry,domain,placements
from hybrid_order import blocks

def test(N=440):
    rng=Random(1708);cases=combined=rows=0
    for _ in range(N):
        a=rng.randrange(0,4);c=a+rng.randrange(2,5)
        G=[];x=[];d=[]
        for i in range(10):
            d.append(rng.randrange(1,6))
            q=a if i==c else i
            G.append((i,q))
            if q==i:x.append(rng.randrange(1,d[i]+1))
            else:x.append(sum(d[q+1:i+1])+rng.randrange(d[q]+1))
        E=evaluation(G,x);n=next((k for k in range(1,len(E)) if E[k]>=4),None)
        if n is None:continue
        j=next(k for k in range(1,n) if E[k]>=2)
        g=tuple(G[:n]);x=x[:n];d=d[:n]
        R=cycles(g)
        assert R==cycles(g,True)
        rows+=len(R)
        assert all(sum(a*b for a,b in zip(row,x))<=0 for row in R)
        cases+=1
        w=[a,c]
        if not geometry(g,w):continue
        r=sorted(x[a:c],reverse=True)
        v=x[:a]+r+x[c:];D=d[:a]+[sum(d[a:c])-sum(r[1:])]+r[1:]+d[c:]
        Y=numeric(g,x,d)
        assert numeric(g,v,D)==Y
        B=evaluation(g,v)
        k=next(i for i,t in enumerate(B) if t>=2)
        assert k in placements(g,j,w)
        T,P=blocks(g,k)
        T=tuple(t for t in T if t+1<a or t>=c)
        P=tuple(t for t in P if t+1<a or t>=c)
        if not T and not P:continue
        for t in T:
            if v[t]>v[t+1]:v[t],v[t+1]=v[t+1],v[t]
            D[t]+=D[t+1];D[t+1]=0
        while True:
            t=next((t for t in P if v[t]>v[t+1]),None)
            if t is None:break
            v[t],v[t+1]=v[t+1],v[t];D[t],D[t+1]=D[t+1],D[t]
        assert numeric(g,v,D)==Y
        Q=domain(g,k,w,mixed=True)
        assert dict(Q)==dict(domain(g,k,w,True,True))
        assert all(sum(a*b for a,b in zip(row,v))<=rhs for row,rhs in Q)
        combined+=1
    assert min(cases,combined,rows)>10
    print(dict(chains=cases,combined=combined,checked_cycles=rows))
if __name__=='__main__':test()
