"""Chronological and Hamming invariance after canonical binomial permutations."""
import screen11
from pure_order import edges,canonical,physical,physical_edges
from fractions import Fraction
from random import Random

def evaluation(g,L):
    A=[Fraction(1)]
    for i,(p,q) in enumerate(g):A.append(A[p]+A[q]/(1<<L[i]))
    return A

def sort(g,j,x):
    E=edges(g,j)
    assert E==edges(g,j,True)
    y=x[:]
    while True:
        t=next((i for i in E if y[i]>y[i+1]),None)
        if t is None:break
        y[t],y[t+1]=y[t+1],y[t]
    return y

def numeric(g,x,d):
    vals=[1]
    for i,(p,q) in enumerate(g):
        c=sum(d[q:i+1])-x[i]
        assert 0<=c<=d[q]
        a=(vals[p]<<d[p])+(vals[q]<<c)
        assert a>vals[-1]<<d[i]
        vals.append(a)
    return vals[-1]

def test(N=20000):
    r=Random(311);hits=changed=heads=phits=pchanged=0
    for _ in range(N):
        V=[1];R=[(0,0)];d=[0];g=[];e=[];x=[]
        for i in range(24):
            if r.randrange(3)==0 or len(V)<2:u=v=len(V)-1
            else:
                opts=[(u,v) for u in range(len(V)) for v in range(u+1) if V[u]+V[v]>V[-1]]
                u,v=r.choice(opts)
            a=V[u]+V[v]
            if a==2*V[-1]:
                d[-1]+=1;R.append((len(d)-1,d[-1]));V.append(a);continue
            p,b=R[u];q,c=R[v]
            x.append(sum(d[q:])-c);e.append(a.bit_length()-V[-1].bit_length());g.append((p,q))
            d.append(0);R.append((len(d)-1,0));V.append(a)
            if len(g)>=11:break
        J=[i+1 for i,t in enumerate(e) if t]
        if len(J)!=2 or J[1]!=len(g):continue
        j=J[0];g=tuple(g);heads+=1
        if not edges(g,j):continue
        y=sort(g,j,x);A,B=evaluation(g,x),evaluation(g,y)
        assert A[-1]==B[-1]
        assert all(B[k-1]<B[k] for k in range(1,len(B)))
        assert [1 if z<2 else 2 if z<4 else 3 for z in A]==[1 if z<2 else 2 if z<4 else 3 for z in B]
        C=canonical(g,j)
        assert dict(C)==dict(canonical(g,j,True))
        assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in C)
        hits+=1;changed+=x!=y
        F=physical_edges(g,j);assert F==physical_edges(g,j,True)
        if not F:continue
        L=x[:];D=d[:]
        while True:
            i=next((i for i in F if L[i]>L[i+1]),None)
            if i is None:break
            L[i],L[i+1]=L[i+1],L[i];D[i],D[i+1]=D[i+1],D[i]
        assert numeric(g,x,d)==numeric(g,L,D)
        T=physical(g,j)
        assert dict(T)==dict(physical(g,j,True))
        assert all(sum(a*b for a,b in zip(row,L))<=rhs for row,rhs in T)
        phits+=1;pchanged+=x!=L
    assert hits>10 and changed>0
    print(dict(chains=N,two_rise_heads=heads,eligible=hits,reordered=changed,physical=phits,physical_reordered=pchanged))
if __name__=='__main__':test()

def test_star_products(N=3000):
    r=Random(1701);hits=changed=0
    for _ in range(N):
        G=[];L=[];D=[];u=Fraction(1);j=None
        for i in range(11):
            g=r.randrange(1,7);G.append((i,i));L.append(g);D.append(g+r.randrange(3))
            u*=1+Fraction(1,1<<g)
            if j is None and u>=2:j=i+1
            if u>=4:break
        else:continue
        G=tuple(G);S=physical_edges(G,j);assert S==physical_edges(G,j,True)
        X=L[:];Y=D[:]
        while True:
            i=next((i for i in S if X[i]>X[i+1]),None)
            if i is None:break
            X[i],X[i+1]=X[i+1],X[i]
            Y[i],Y[i+1]=Y[i+1],Y[i]
        assert numeric(G,X,Y)==numeric(G,L,D)
        assert all(sum(a*b for a,b in zip(row,X))<=c for row,c in physical(G,j))
        hits+=1;changed+=L!=X
    assert hits>50 and changed>30
    print(dict(star_products=N,eligible=hits,reordered=changed))
if __name__=='__main__':test_star_products()
