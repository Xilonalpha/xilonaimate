"""Finite exact cross-check of monomial regrouping and exhaustive cell coverage."""
from collections import Counter
import json
import random
from fractions import Fraction
from affine_wave import rawscope,cells,need
from symmetry import blocks
from check_head import inferred_affine,relative_atoms
from bands import polys

def dyadic(e):
    return Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)

r=random.Random(83512)
ct=0
for ident,(g,j) in rawscope():
    n=len(g);D=cells(g,j);p=polys(g)
    a,b,_=inferred_affine(D[0])
    assert inferred_affine(D[1])==(a,b,1)
    for d in range(10):
        for k in range(6):
            lo=[r.randrange(2,12) for _ in g];lo[b]=lo[a]+d
            # The last rows distinguish the relative cells independently from other geometry.
            bins=[c for c in range(3) if all(sum(x*y for x,y in zip(row,lo))<=rhs
                                           for row,rhs in D[c][-(1 if c==2 else 2):])]
            assert bins==[min(d,2)]
            if d>1:continue
            hi=[v if r.choice((True,False)) else v+5 for v in lo]
            hi[a]=lo[a]+5;hi[b]=lo[b]+5
            v=p[r.randrange(1,n+1)]
            atoms=relative_atoms(v,lo,hi,(a,b,d))
            total=sum((count*dyadic(e) for e,count in atoms.items()),Fraction(0))
            direct=sum((dyadic(-sum(lo[t] for t in range(n) if m>>t&1)) for m in v),Fraction(0))
            need(total==direct,'bad affine mass')
            need(sum(atoms.values())>=direct.numerator.bit_count(),'bad affine Hamming bound')
            ct+=1
print(json.dumps(dict(graphs=83,partition_checks=83*10*6,dyadic_controls=ct)))
