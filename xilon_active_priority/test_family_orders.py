"""Finite exact comparison of canonical and original normalized chains."""
from fractions import Fraction
from random import Random
import json
from family_wave import scope,models,suffix,terminal_modules
from symmetry import blocks
from family_heads import domain
from mass import inputs,tables
from priority_wave import ROOT

def values(g,x):
    U=[Fraction(1)]
    for i,(p,q) in enumerate(g):U.append(U[p]+U[q]*Fraction(1,1<<x[i]))
    return U

def valid(j,U):
    n=len(U)-1
    return (U[j-1]<2<=U[j] and U[n-1]<4<=U[n]
            and all(a<b for a,b in zip(U,U[1:])))

def satisfies(x,R):return all(sum(t*z for t,z in zip(c,x))<=b for c,b in R)

def canonical(g,j,x):
    x=list(x);n=len(g)
    for B in blocks(g,j):
        for u,v in zip(B,sorted(x[i] for i in B)):x[u]=v
    B,T=terminal_modules(g,j)
    if not (len(B)>=2 and B[-1]==n-1 and T):B=suffix(g,j);T=()
    if len(B)>=2:
        for i,k in zip(B,sorted((x[a] for a in B),reverse=True)):x[i]=k
        for a,b in T:x[a],x[b]=max(x[a],x[b]),min(x[a],x[b])
    return x

a=inputs().parse_args(['--ledger',str(ROOT/'xilon_commute'/'registru.csv')])
_,_,_,_,W=tables(a)
R=Random(73512);counts=0;feasible=0;real=0
for i,(g,j) in scope().items():
    raw=domain(g,'colored',j);new=models(g,j)
    X=[[R.randrange(1,9) for _ in g] for k in range(50)]
    if i in W:X.append(W[i]['gaps'])
    for k,x in enumerate(X):
        zz=canonical(g,j,x);A=values(g,x);B=values(g,zz)
        assert A[-1]==B[-1]
        assert B[j]==A[j] and B[j-1]==A[j-1] and B[-2]<=A[-2]
        if valid(j,A) and satisfies(x,raw):
            assert satisfies(zz,new) and valid(j,B)
            feasible+=1;real+=int(k>=50)
        counts+=1
print(json.dumps(dict(normalized_chains=counts,feasible_phase_controls=feasible,ledger_witness_controls=real)))
