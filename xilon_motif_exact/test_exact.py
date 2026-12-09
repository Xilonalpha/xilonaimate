"""Cross-check compact geometry and sparse bands with separate arithmetic."""
from fractions import Fraction
from pathlib import Path
import random
import unittest
from bands import sign,weight,summarize
from model import cases,runs,shape

ROOT=Path(__file__).resolve().parents[1]
def difference_feasible(graph,g):
    # For B[t] = cumulative doublings before step t.
    n=len(graph)
    inequalities=[]
    for i,(p,q) in enumerate(graph):
        if g[i]==0 and p==q==i:
            return False
        inequalities.extend(((i+1,i,0),(q+1,i+1,g[i]),(i+1,q,-g[i])))
        if p!=i:
            inequalities.append((i,i+1,0))
    dist=[0]*(n+1)
    for _ in range(n+1):
        progress=False
        for a,b,w in inequalities:
            if dist[b]>dist[a]+w:
                dist[b]=dist[a]+w
                progress=True
        if not progress:
            return True
    return False


class Exact(unittest.TestCase):
    def test_signed_and_positive_bands(self):
        rng=random.Random(102511)
        for t in range(2500):
            x=[(rng.randrange(-80,120),rng.randrange(-5,6)) for _ in range(rng.randrange(90))]
            value=sum((Fraction(2)**e)*v for e,v in x)
            self.assertEqual(sign(x),(value>0)-(value<0))
            positive=[(e,abs(c)) for e,c in x]
            scaled=sum(abs(c)<<(e+80) for e,c in x)
            self.assertEqual(weight(positive),scaled.bit_count())

    def test_astronomical_gaps(self):
        m=10**100
        ts=[(-m,1),(-m+1,2),(m,4),(m+2,1)]
        _,packed=summarize(ts)
        self.assertEqual(packed,[(-m,5),(m,8)])
        self.assertEqual(weight(ts),3)
        self.assertEqual(sign([(-m,5),(m,4),(m+2,-1)]),1)
        self.assertEqual(sign([(-m,-5),(m,4),(m+2,-1)]),-1)
        self.assertEqual(sign([(m,4),(m+2,-1)]),0)

    def test_copy_geometry(self):
        rng=random.Random(15887)
        rows=list(cases(ROOT/'xilon_commute'/'registru.csv', ROOT/'xilon_one_skip'/'root-receipt.json'))
        self.assertEqual(len(rows),87)
        for ident,graph,j in rows:
            m,r,h,q,_=shape(graph,j)
            for _ in range(450):
                g=[rng.randrange(8) for p in graph]
                g[m]=rng.randrange(80)
                try:
                    d=runs(graph,j,g)
                    result=True
                except ValueError:
                    result=False
                self.assertEqual(result,difference_feasible(graph,g),(ident,g))
                if result:
                    self.assertEqual(d[r],0)
                    for i,(p,q) in enumerate(graph):
                        low=sum(d[q+1:i+1])
                        self.assertTrue(low<=g[i]<=low+d[q])

if __name__=='__main__':
    unittest.main()
