from collections import Counter
from fractions import Fraction
from random import Random
import json
from frontier_wave import jobs,scope
from check_head import exponent_components,component_atoms
from bands import polys
from xilon_checkpoint_core import graft

def dyadic(e):
    return Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)

r=Random(18512)
controls=0;merged=Counter()
S=scope()
for i,c,k,g,j,D in jobs(S):
    n=len(g);P=exponent_components(tuple(D),n)
    assert all(offset>=0 for _,offset in P)
    merged[sum(z!=a for z,(a,o) in enumerate(P))]+=1
    pol=polys(g)
    for _ in range(20):
        free=[r.randrange(2,8) for _ in range(n)]
        lo=[free[a]+o for a,o in P]
        hi=[x if r.randrange(2) else x+8 for x in lo]
        M=pol[r.randrange(1,n+1)]
        X=component_atoms(M,lo,hi,P)
        actual=sum((dyadic(-sum(lo[t] for t in range(n) if m>>t&1)) for m in M),Fraction())
        assert sum((dyadic(t)*v for t,v in X.items()),Fraction())==actual
        assert sum(X.values())>=actual.numerator.bit_count()
        controls+=1
# Graft must preserve the already certified bounds and the sibling branch.
p=[[],['split',0,1,[[['old']],'pending'],[[],'carry']]]
graft(p,(0,),[[['new']],'phase'])
assert p[1][3]==[[['old'],['new']],'phase'] and p[1][4]==[[],'carry']
print(json.dumps(dict(tasks=sum(merged.values()),classes_merged=dict(merged),exact_controls=controls)))
