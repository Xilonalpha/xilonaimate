"""Property checks for the exact signed chronology bound."""
from fractions import Fraction
from itertools import product
import random
import unittest
from check_head import chronological_upper_sign,check
from bands import polys


class ChronologyBounds(unittest.TestCase):
    def test_exact_sign_is_safe_against_integer_grid(self):
        r=random.Random(59840212)
        for _ in range(220):
            graph=tuple(tuple(sorted((r.randrange(i+1),r.randrange(i+1)),reverse=True)) for i in range(5))
            lo=[r.randrange(3) for _ in graph]
            actual_hi=[g+r.randrange(3) for g in lo]
            hi=[None if r.randrange(4)==0 else g for g in actual_hi]
            P=polys(graph)
            for i,(p,q) in enumerate(graph):
                if p==i:continue
                if chronological_upper_sign(P[i+1],P[i],lo,hi)>0:continue
                for point in product(*(range(x,y+1) for x,y in zip(lo,actual_hi))):
                    U=[Fraction(1)]
                    for z,(a,b) in zip(point,graph):
                        U.append(U[a]+U[b]/(1<<z))
                    self.assertLessEqual(U[i+1],U[i])

    def test_guard_does_not_accept_positive_difference(self):
        g=((0,0),(1,0),(1,1)); n=len(g)
        u=(0,1,0); neg=(0,0,-1)
        good=[[1,1,0,0,0],[0,2,4,0,1]]
        counts=check(g,2,3,[good,['chron',2]],raw=[(u,0),(neg,-4)])
        self.assertEqual(counts,{'chron':1})
        with self.assertRaisesRegex(ValueError,'bad arithmetic'):
            check(g,2,3,[[],['chron',2]],raw=[])
        with self.assertRaisesRegex(ValueError,'bad arithmetic'):
            check(g,2,3,[good,['chron',1]],raw=[(u,0),(neg,-4)])


if __name__=='__main__':unittest.main()
