"""Finite exact controls for the terminal permutation argument."""
from fractions import Fraction
from itertools import product
from math import prod
from random import Random
import json
from order_wave import current,suffix,model,read_plan,read_modules,terminal_modules,module_model,read_diamonds,arms,diamond_model

def check_steps(u,gaps):
    seq=[u]
    for g in gaps:seq.append(seq[-1]*(1+Fraction(1,1<<g)))
    return seq

rng=Random(13512);tested=0;crossings=0;strict=0
for m in range(2,10):
    for k in range(3500):
        q=[rng.randrange(1,35) for _ in range(m)]
        f=prod((1+Fraction(1,1<<g) for g in q),start=Fraction(1))
        raw=((4/f)*(1<<18))
        center=(raw.numerator+raw.denominator-1)//raw.denominator
        u=Fraction(center+rng.randrange(4),1<<18)
        if not 2<=u<4:continue
        X=check_steps(u,q);Y=check_steps(u,sorted(q,reverse=True))
        assert Y[-1]==X[-1] and Y[-2]<=X[-2]
        tested+=1
        if X[-2]<4<=X[-1]:
            assert all(y<4 for y in Y[:-1]) and Y[-1]>=4
            crossings+=1;strict+=Y[-2]<X[-2]
R=current()
for r in read_plan(R):
    g=tuple(map(tuple,r['graph']));j=r['first'];B=suffix(g,j);n=len(g);D=model(g,j)
    assert 2<=len(B)<=n-j and all(g[i]==(i,i) and i>=j for i in B)
    assert all((tuple(int(x==b)-int(x==a) for x in range(n)),0) in D for a,b in zip(B,B[1:]))
def tile_values(u,layout,a):
    out=[u];z=0
    for m in layout:
        start=out[-1]
        for j in range(m):out.append(out[-1]+start*Fraction(1,1<<a[z+j]))
        z+=m
    return out

combined=0
for layout in [(1,2,1),(2,1,2,1),(1,1,2,1,1),(2,2,1,1,1)]:
    at=0;single=[];pairs=[]
    for m in layout:
        if m==1:single.append(at)
        else:pairs.append((at,at+1))
        at+=m
    for q in range(1200):
        a=[rng.randrange(1,22) for _ in range(at)]
        b=a[:]
        for i,v in zip(single,sorted((a[i] for i in single),reverse=True)):b[i]=v
        for i,j in pairs:b[i],b[j]=max(a[i],a[j]),min(a[i],a[j])
        u=Fraction(rng.randrange(2<<10,4<<10),1<<10)
        X=tile_values(u,layout,a);Y=tile_values(u,layout,b)
        assert Y[-1]==X[-1] and Y[-2]<=X[-2]
        if X[-2]<4<=X[-1]:assert all(y<4 for y in Y[:-1])
        combined+=1
for r in read_modules(R):
    g=tuple(map(tuple,r['graph']));j=r['first'];B,T=terminal_modules(g,j);n=len(g)
    D=module_model(g,j);assert B[-1]==n-1 and T
    assert all((tuple(int(x==b)-int(x==a) for x in range(n)),0) in D for a,b in tuple(zip(B,B[1:]))+T)
diamonds=0
for _ in range(6000):
    u=Fraction(rng.randrange(1024,1800),1024)
    a,b,c=[rng.randrange(1,14) for _ in range(3)]
    def f(i):return 1+Fraction(1,1<<i)
    x,y,z=u*f(a),u*f(c),u*f(a)*f(b)
    if not u<x<y<z<2:continue
    a,b=max(a,b),min(a,b)
    xx=u*f(a);zz=u*f(a)*f(b)
    assert u<xx<y<zz==z and xx<=x
    diamonds+=1
for r in read_diamonds(R):
    g=tuple(map(tuple,r['graph']));j=r['first'];A=arms(g,j,suffix(g,j));n=len(g)
    D=diamond_model(g,j)
    for v,w in A:
        assert g[v]==(v,v) and g[w]==(v+1,v+1) and w<j-1
        assert [i for i,p in enumerate(g) if v+1 in p]==[w]
        assert (tuple(int(x==w)-int(x==v) for x in range(n)),0) in D
print(json.dumps(dict(dyadic_controls=tested,crossings=crossings,strict_penultimate_decreases=strict,
                      eligible_historical=len(read_plan(R)),module_controls=combined,eligible_modules=len(read_modules(R)),diamond_controls=diamonds,eligible_diamonds=len(read_diamonds(R)))))
