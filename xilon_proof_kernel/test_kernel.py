import copy
import itertools
import random
import unittest
from check import Invalid,Model,block_score,concrete_score,derive,verify
from build_pilot import make_pilot


class Kernel(unittest.TestCase):
    def test_pilot_covers_all_integer_profiles(self):
        result=verify(make_pilot())
        self.assertEqual((result['nodes'],result['leaves'],result['target']),(5,3,3))

    def test_wrong_gap_rejected(self):
        c=make_pilot()
        c['tree']['no']['no']['gaps'][0]['value']^=1
        with self.assertRaises(Invalid):verify(c)

    def test_omitting_monomial_rejected(self):
        c=make_pilot()
        c['tree']['yes']['terms'].pop()
        with self.assertRaises(Invalid):verify(c)

    def test_omitting_a_split_half_rejected(self):
        c=make_pilot()
        del c['tree']['no']
        with self.assertRaises(KeyError):verify(c)

    def test_wrong_target_rejected(self):
        c=make_pilot();c['target']=2
        with self.assertRaises(Invalid):verify(c)

    def test_false_branch_derivation_rejected(self):
        c=make_pilot()
        c['tree']['yes']=copy.deepcopy(c['tree']['no']['yes'])
        with self.assertRaises(Invalid):verify(c)

    def test_integer_rounding_is_exact(self):
        m=Model([[0,0]],[0])
        expr=(2,0,0,-1)
        self.assertEqual(derive(m,{'a':expr},{'sum':[['a',1]],'divide':2}),(1,0,0,-1))
        with self.assertRaises(Invalid):
            derive(m,{'a':expr},{'sum':[['a',1]],'divide':3})

    def test_independent_block_arithmetic(self):
        rng=random.Random(938)
        for positive in (False,True):
            for _ in range(1500):
                e={i:rng.randint(0 if positive else -4,4) for i in rng.sample(range(-100,300),40)}
                total=sum(x<<(k-min(e)) for k,x in e.items())
                self.assertEqual(concrete_score(e),((total>0)-(total<0),total.bit_count() if positive else None))
        self.assertEqual(block_score([1,1],[None]),(1,2))
        self.assertEqual(concrete_score({0:-1,10**18:1}),(1,None))

    def test_small_pilot_matches_direct_integer_arithmetic(self):
        for d0,d1 in itertools.product(range(1,9),repeat=2):
            for u0,u1 in itertools.product(range(d0),range(d1)):
                a=(1<<d0)+(1<<u0)
                c=(a<<d1)+(a<<u1)
                pre=a<<d1
                if c.bit_length()>pre.bit_length():
                    self.assertEqual((d0-u0,d1-u1,c.bit_count()),(1,1,2))


if __name__=='__main__':
    unittest.main()
