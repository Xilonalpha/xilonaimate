import random
import unittest
from separation import representation, safe_cut, score_case


class Separation(unittest.TestCase):
    def test_explicit_huge_gap(self):
        self.assertEqual(score_case(*representation([0,10**9,10**9],[3,2,1])),(1,4))
        self.assertEqual(score_case(*representation([0,10**9,10**9],[1,-1,1])),(1,None))
        self.assertEqual(score_case(*representation([0,10**9],[1,-1])),(-1,None))

    def test_zero_and_empty(self):
        self.assertEqual(score_case([],[]),(0,0))
        self.assertEqual(score_case([0,0],[None]),(0,0))
        self.assertEqual(score_case([3,-3],[0]),(0,None))

    def test_cut_boundaries(self):
        self.assertEqual(safe_cut([1,1,1]),2)
        self.assertEqual(score_case([1,1,2],[0,2]),(1,2))
        with self.assertRaises(ValueError):
            score_case([1,1],[2])

    def test_random_against_direct_integer_arithmetic(self):
        rng=random.Random(631)
        for positive in (False,True):
            for _ in range(3000):
                size=rng.randint(1,60)
                exps=[rng.randrange(-64,500) for _ in range(size)]
                coeff=[rng.randint(0 if positive else -4,4) for _ in range(size)]
                total=sum(c << (e-min(exps)) for e,c in zip(exps,coeff))
                self.assertEqual(score_case(*representation(exps,coeff)),
                    ((total>0)-(total<0), total.bit_count() if min(coeff)>=0 else None))


if __name__=="__main__":
    unittest.main()
