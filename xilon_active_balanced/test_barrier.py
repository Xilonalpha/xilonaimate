"""Finite exact controls for the separated-prefix barrier."""
import itertools,unittest
from fractions import Fraction
import round20
from barrier_kernel import leaf

class BarrierTests(unittest.TestCase):
    def test_strict_envelope_on_real_phase_interval(self):
        gs=(((0,0),(1,1),(2,2),(3,3)),
            ((0,0),(1,0),(2,2),(3,3)),
            ((0,0),(1,1),(2,0),(3,3)))
        count=0
        for g in gs:
            for lo in itertools.product(range(1,5),repeat=4):
                for t,r in itertools.product(range(2),range(4)):
                    j=3
                    if not leaf(g,j,lo,['dyadic-barrier',t,r]):continue
                    k,B=((j,2),(len(g),4))[t]
                    for point in (lo,tuple(x+1 for x in lo),tuple(x+2 for x in lo)):
                        a=[Fraction(1)]
                        for (i,e),v in zip(g,point):a.append(a[i]+a[e]/2**v)
                        if a[k-1]<B:self.assertLess(a[k],B)
                        count+=1
        self.assertGreater(count,100)
    def test_resource_independence_and_bad_index(self):
        g=((0,0),(1,1),(2,2),(3,3))
        self.assertTrue(leaf(g,3,[1,1,1,12_100_000],['dyadic-barrier',1,3]))
        self.assertFalse(leaf(g,3,[1,1,1,7],['dyadic-barrier',1,3])) # strict at the dyadic boundary
        self.assertFalse(leaf(g,3,[1]*4,['dyadic-barrier',0,3]))
        self.assertFalse(leaf(g,3,[1]*4,['dyadic-barrier',True,1]))
if __name__=='__main__':unittest.main()
