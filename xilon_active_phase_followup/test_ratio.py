"""Finite controls for the exact ratio guard and independent factor reconstruction."""
from fractions import Fraction
from itertools import product
import unittest
import ratio_screen
import ratio_kernel

class TestRatio(unittest.TestCase):
    def test_control_boxes_and_reconstructed_terms(self):
        graphs = (((0,0),(1,1),(2,2),(3,3)),
                  ((0,0),(1,0),(2,1),(3,3)),
                  ((0,0),(1,1),(1,0),(3,2)))
        def value(g,x):
            V=[Fraction(1)]
            for (p,q),e in zip(g,x):
                V.append(V[p]+V[q]/2**e)
            return V
        checks=0
        for g,j in product(graphs,(2,3)):
            candidate=ratio_screen.conditions(g,j)
            for u in range(4):
                self.assertEqual(candidate[u],ratio_kernel.operands(g,j,u))
            pts=dict((x,value(g,x)) for x in product(range(4),repeat=4))
            for lo in product((0,1,3),repeat=4):
                for hi in (lo,tuple(3 for _ in lo)):
                    for t in range(4):
                        ok=ratio_kernel.leaf(g,j,[],lo,hi,['phase-pair',t,0])
                        if not ok:continue
                        L,H=((j,2),(len(g),4))[t//2]
                        U,K=((j-1,2),(len(g)-1,4))[t%2]
                        for x in product(*(range(l,h+1) for l,h in zip(lo,hi))):
                            self.assertLessEqual(K*pts[x][L],H*pts[x][U]);checks+=1
                self.assertFalse(ratio_kernel.leaf(g,j,[],lo,lo,['phase-pair',True,0]))
        self.assertGreater(checks,1000)
    def test_reject_bad_tag(self):
        for bad in (['phase-pair'],['phase-pair',4,0],['phase-pair',0,3],['phase-pair',0,False]):
            self.assertFalse(ratio_kernel.leaf(((0,0),),1,[],[0],[0],bad))
if __name__=='__main__':unittest.main()
