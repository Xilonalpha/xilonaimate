import sys
import unittest
from pathlib import Path
from math import prod
from fractions import Fraction
from itertools import product
from packets import packets, weight_upper
from replay import verified_packets, bound
from binomial import replay, path_default
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_one_rise'))
from produce import all_prefixes, poly

class Packets(unittest.TestCase):
    def test_existing_binomial_coverage(self):
        self.assertIn((10,9),replay(path_default()))

    def test_packet_factorization_every_prefix(self):
        for p in all_prefixes():
            terms=[frozenset(i for i in range(len(p)) if x>>i&1) for x in poly(p)[-1]]
            a=sorted(sorted(f) for f,_ in packets(p))
            b=sorted(sorted(f) for f in verified_packets(terms,p))
            self.assertEqual(a,b,p)

    def test_concrete_mixed_values(self):
        p=(0,0,2,2,4)
        pp=packets(p)
        for gaps in product(range(1,4),repeat=len(p)):
            v=[Fraction(1)]
            for i,q in enumerate(p):
                v.append(v[-1]+v[q]/(1<<gaps[i]))
            result=sum(prod(1+Fraction(1,1<<gaps[i]) for i in f)
                       / (1<<sum(gaps[i] for i in s)) for f,s in pp)
            self.assertEqual(result,v[-1])
            self.assertLessEqual(result.numerator.bit_count(),weight_upper(pp,gaps,gaps))

    def test_pure_threshold(self):
        p=tuple(range(10))
        self.assertEqual(weight_upper(packets(p),[1]*10,[None]*10),512)
        self.assertEqual(bound([tuple(range(10))],[1]*10,[None]*10),512)

if __name__=='__main__':
    unittest.main()
