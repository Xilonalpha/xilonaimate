"""Cross-check exact integer elimination against independent small-grid oracles."""
from itertools import product
import copy
import json
import random
import unittest

from linear import BudgetExceeded, replay, solve


class Decision(unittest.TestCase):
    def assert_decision(self, rows, n, expected):
        proof = json.loads(json.dumps(solve(rows,n)))
        pt = replay(rows,n,proof)
        self.assertEqual(pt is not None,expected)
        return proof

    def test_examples(self):
        for rows,n,good in [
            ([],0,True), ([((),-1)],0,False),
            ([((0,0),0)],2,True),
            ([((2,),1),((-2,),-1)],1,False),
            ([((2,3),1),((-2,-3),-1)],2,True),
            ([((2,3),1),((-2,-3),-1),((1,1),0),((-1,-1),0)],2,True),
            ([((2,3),1),((-2,-3),-1),((1,0),0),((-1,0),0)],2,False),
            ([((-5,0),-5*10**80),((3,0),3*10**80),((2,-1),2)],2,True),
            ([((1,3),0),((-1,-2),-1)],2,True),
        ]:
            with self.subTest(rows=rows,n=n):
                self.assert_decision(rows,n,good)

    def test_random_bounded_systems(self):
        rng = random.Random(17813)
        splinters = 0
        for n in range(1,4):
            bounds = []
            for j in range(n):
                unit=tuple(1 if j==k else 0 for k in range(n))
                bounds.extend(((unit,2),(tuple(-v for v in unit),2)))
            points=list(product(range(-2,3),repeat=n))
            for _ in range(120):
                rows=bounds+[(tuple(rng.randrange(-4,5) for j in range(n)),rng.randrange(-9,10))
                             for t in range(rng.randrange(1,10))]
                good=any(all(sum(a*x for a,x in zip(c,p))<=b for c,b in rows) for p in points)
                pf=self.assert_decision(rows,n,good)
                if pf[0]=='slack':
                    splinters+=1
                    damaged=copy.deepcopy(pf)
                    damaged[1].pop()
                    with self.assertRaises(ValueError):
                        replay(rows,n,damaged)
        explicit=[((1,0),2),((-1,0),2),((0,-1),2),((0,1),2),((-2,4),-3),
                  ((0,-1),0),((2,-5),-3),((-4,-5),1),((4,4),4),
                  ((-4,2),-4),((-3,-5),4),((2,-1),4)]
        pf=self.assert_decision(explicit,2,False)
        self.assertEqual(pf[0],'slack')
        bad=copy.deepcopy(pf)
        bad[1].pop(0)
        with self.assertRaises(ValueError):
            replay(explicit,2,bad)

    def test_exact_conic_multipliers(self):
        rows=[((1,1),2),((-2,0),-3),((0,-1),-2)]
        proof=['conic',[[0,1],[1,1],[2,1]]]
        self.assertIsNone(replay(rows,2,proof))
        for bad in ([['0',1],[1,1],[2,1]],[[0,2],[1,1],[2,1]],[[0,1],[1,-1],[2,1]]):
            with self.assertRaises(ValueError):
                replay(rows,2,['conic',bad])

    def test_budget_and_bad_point(self):
        rows=[((2,3),1),((-2,-3),-1)]
        with self.assertRaises(BudgetExceeded):
            solve(rows,2,budget=1)
        with self.assertRaises(ValueError):
            replay(rows,2,['point',[0,0]])
        with self.assertRaises(ValueError):
            replay(rows,2,['empty'])


if __name__=='__main__':
    unittest.main()
