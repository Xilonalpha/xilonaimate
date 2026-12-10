"""Finite exact cross-checks of the common positive chronological factor."""
from fractions import Fraction
from random import Random
import json
from core_wave import scope,models
from check_head import core_polynomials,match_monotone,chronological_upper_sign,affine_chron_sign

def weight(x,m):
    return Fraction(1,1<<sum(v for k,v in enumerate(x) if (m>>k)&1))
def eval_graph(g,x):
    U=[Fraction(1)]
    for i,(p,q) in enumerate(g):U.append(U[p]+U[q]*weight(x,1<<i))
    return U

def core_vertex(g,i):
    D=[{0}]
    for v,(a,b) in enumerate(g,1):D.append({v}|(D[a]&D[b]))
    return max(D[i]&D[i+1])

R=Random(550512);S=scope();tested=0;factors=0;matching=0
for g,j in S.values():
    n=len(g);D=models(g,j)
    for i,(p,q) in enumerate(g):
        if p==i:continue
        P=core_polynomials(g,i)
        if P is None:continue
        a,b=P;r=core_vertex(g,i);assert r>0
        factors+=1
        for z in range(24):
            x=[R.randrange(0,20) for _ in g];U=eval_graph(g,x)
            Z=sum((weight(x,m) for m in a),Fraction())-sum((weight(x,m) for m in b),Fraction())
            assert U[i+1]-U[i]==U[r]*Z
            tested+=1
            if all(sum(q*v for q,v in zip(row,x))<=rhs for row,rhs in D):
                lo=[max(0,k-R.randrange(5)) for k in x]
                hi=[k+R.randrange(4) if R.randrange(2) else None for k in x]
                if match_monotone(a,b,D,lo,hi):assert Z<=0;matching+=1
# One-variable swaps are provable even when the ordinary negative mass bound is zero.
a,b=(2,),(1,)
D=[((1,-1),0)];lo=[1,1];hi=[None,None]
assert chronological_upper_sign(a,b,lo,hi)>0
assert match_monotone(a,b,D,lo,hi)
assert not match_monotone(a,b,[],lo,hi)
assert not match_monotone((2,2),b,D,lo,hi)
# Exact zero after grouping free monomials with one affine substitution.
A=[((1,-1,0),1),((-1,1,0),-1)]
assert affine_chron_sign((5,),(7,7),A,[2,1,1],[None,None,None])>0
assert affine_chron_sign((5,5),(6,),A,[2,1,1],[None,None,None])==0
assert affine_chron_sign((5,),(6,),A,[2,1,1],[None,None,None])<=0
print(json.dumps(dict(factorized_events=factors,exact_factor_controls=tested,
                      domain_matching_controls=matching,synthetic_matching_controls=4,signed_affine_controls=3)))
