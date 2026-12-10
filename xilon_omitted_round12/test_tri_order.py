"""Validate the exact integer lift of isolated trinomial swaps."""
import screen12
from tri_order import edges,canonical,zero_canonical
from test_pure_order import numeric,evaluation
from random import Random

def permute(g,j,x,d):
    E=edges(g,j);assert E==edges(g,j,True)
    y=x[:];D=d[:]
    for i in E:
        if y[i]>y[i+1]:y[i],y[i+1]=y[i+1],y[i]
        D[i]+=D[i+1];D[i+1]=0
    return y,D

def checked(g,j,x,d):
    y,D=permute(g,j,x,d)
    assert numeric(g,x,d)==numeric(g,y,D)
    A,B=evaluation(g,x),evaluation(g,y)
    assert A[-1]==B[-1]
    lev=lambda Q:[1 if z<2 else 2 if z<4 else 3 for z in Q]
    assert lev(A)==lev(B) and all(B[k-1]<B[k] for k in range(1,len(B)))
    U=canonical(g,j)
    assert dict(U)==dict(canonical(g,j,True))
    assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in U)
    Z=zero_canonical(g,j)
    assert dict(Z)==dict(zero_canonical(g,j,True))
    assert all(sum(a*b for a,b in zip(row,y))<=rhs for row,rhs in Z)
    return sum(a!=b for a,b in zip(x,y))//2

def random_chains(N):
    r=Random(1701);eligible=swaps=0
    for _ in range(N):
        V=[1];R=[(0,0)];d=[0];g=[];e=[];x=[]
        for _ in range(25):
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
        if len(J)!=2 or J[-1]!=len(g):continue
        g=tuple(g);j=J[0]
        if not edges(g,j):continue
        eligible+=1;swaps+=checked(g,j,x,d)
    assert eligible>5 and swaps>0
    return eligible,swaps

def module_chains(N):
    r=Random(210);eligible=swaps=0
    for _ in range(N):
        g=[];x=[];d=[];j=None
        while len(g)<10:
            i=len(g);a,b=r.randrange(1,6),r.randrange(1,6)
            D=max(a,b)+r.randrange(3);z=r.randrange(min(b,D-a)+1)
            g.extend([(i,i),(i+1,i)]);x.extend([a,b]);d.extend([D-z,z])
            A=evaluation(g,x);n=len(g);q=next((k for k in range(1,n+1) if A[k]>=4),None)
            if q is None:continue
            j=next(k for k in range(1,q) if A[k]>=2)
            gg=tuple(g[:q])
            if not edges(gg,j):break
            eligible+=1;swaps+=checked(gg,j,x[:q],d[:q]);break
    assert eligible>50 and swaps>30
    return eligible,swaps
if __name__=='__main__':
    print(dict(physical=random_chains(30000),modules=module_chains(4000)))
