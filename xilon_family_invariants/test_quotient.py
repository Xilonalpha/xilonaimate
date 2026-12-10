from itertools import product
import random
import unittest
from quotient import checked_equalities, quotient_cap, alias_cap


def pair(c,b):
    return [(tuple(c),b),(tuple(-v for v in c),-b)]


def value(support, g):
    e=[sum(v for i,v in enumerate(g) if m>>i&1) for m in support]
    return sum(1<<(max(e)-v) for v in e).bit_count()


class QuotientTest(unittest.TestCase):
    def test_unilateral_row_is_not_equality(self):
        support=(0,1,2,3)
        self.assertEqual(4,quotient_cap(support,2,[((1,-1),0)]))
        self.assertEqual(3,quotient_cap(support,2,pair((1,-1),0)))

    def test_factor_patterns(self):
        support=tuple(range(16))
        self.assertEqual(9,alias_cap(support,4,[(0,1),(2,3)]))
        self.assertEqual(6,alias_cap(support,4,[(0,1,2,3)]))
        self.assertEqual(9,quotient_cap(support,4,pair((1,-1,0,0),0)+pair((0,0,1,-1),0)))

    def test_exact_mixed_copy_equation(self):
        support=(1,6)
        self.assertEqual(1,quotient_cap(support,3,pair((1,-1,-1),0)))
        self.assertEqual(2,quotient_cap(support,3,pair((1,-1,-1),1)))
        self.assertEqual(2,quotient_cap(support,3,pair((1,-1,-1),2)))

    def test_large_offsets_and_integer_domain(self):
        self.assertEqual(2,quotient_cap((1,2),2,pair((1,-1),10**80)))
        self.assertEqual(0,quotient_cap((0,1),2,pair((1,-1),0)+pair((1,-1),1)))
        self.assertGreaterEqual(quotient_cap((0,1,2,3),2,pair((2,-1),1)),value((0,1,2,3),(2,3)))

    def test_random_against_independent_integer_evaluation(self):
        rng=random.Random(92103)
        for _ in range(90):
            n=rng.randrange(2,6)
            P=tuple(rng.choices(range(1<<n),k=rng.randrange(1,22)))
            g=tuple(rng.randrange(5) for i in range(n))
            rows=[]
            for j in range(rng.randrange(n+1)):
                c=tuple(rng.randrange(-2,3) for i in range(n))
                rows.extend(pair(c,sum(v*x for v,x in zip(c,g))))
            bound=quotient_cap(P,n,rows)
            for x in product(range(5),repeat=n):
                if all(sum(v*k for v,k in zip(c,x))<=b for c,b in rows):
                    self.assertGreaterEqual(bound,value(P,x),(P,rows,x))

if __name__=='__main__':unittest.main()
