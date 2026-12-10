"""Independent finite regression test for exact symmetry specialization."""
from fractions import Fraction
import random
from priority import scope,need
from symmetry import blocks,canonical_domain

def test():
    R=random.Random(310512)
    matched=0
    for g,j in scope().values():
        B=blocks(g,j)
        assert B
        inside={i+1 for b in B for i in b[:-1]}
        D=canonical_domain(g,j)
        def eval_gap(gap):
            u=[Fraction(1)]
            for i,(p,q) in enumerate(g):
                u.append(u[p]+u[q]/(1<<gap[i]))
            return u
        for _ in range(18):
            before=[R.randrange(1,10) for p in g]
            after=before[:]
            for b in B:
                for i,x in zip(b,sorted(before[v] for v in b)):after[i]=x
            X,Y=map(eval_gap,(before,after))
            need(all(a==b for i,(a,b) in enumerate(zip(X,Y)) if i not in inside),'changed observable node')
            need({j-1,j,len(g)-1,len(g)}.isdisjoint(inside),'changed phase endpoints')
            if all(sum(x*y for x,y in zip(c,before))<=b for c,b in D if not any(k in {v for x in B for v in x} and a for k,a in enumerate(c))):
                need(all(sum(x*y for x,y in zip(c,after))<=b for c,b in D),'bad canonical point')
            matched+=1
    print(matched)

if __name__=='__main__':test()
