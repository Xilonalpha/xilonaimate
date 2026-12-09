import itertools
import unittest
from profiles import patterns,product_of,violates


class Profiles(unittest.TestCase):
    def test_two_pure_steps_one_rise_final_weight_two(self):
        small,large=patterns(2,1,7)
        self.assertIn((1,2),large)
        for a,b in itertools.combinations_with_replacement(range(1,40),2):
            self.assertEqual(violates((a,b),small,large),(a,b)!=(1,1))

    def test_no_finite_bound_is_assumed(self):
        small,large=patterns(5,0,6)
        self.assertTrue(violates((1,1,10**9,10**9,10**9),small,large))
        self.assertFalse(violates((10**9,)*5,small,large))

    def test_exact_soundness_against_direct_rationals(self):
        trials=0
        for n in range(1,9):
            for r in range(min(2,n)+1):
                small,large=patterns(n,r,6)
                for gaps in itertools.combinations_with_replacement(range(1,10),n):
                    if violates(gaps,small,large):
                        P=product_of(gaps)
                        self.assertTrue(P<1<<r or P>=2<<r,(gaps,n,r))
                        trials+=1
        self.assertGreater(trials,10000)


if __name__=='__main__':
    unittest.main()
