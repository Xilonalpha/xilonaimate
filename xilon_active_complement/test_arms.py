"""Finite controls for combining relative children without treating absence as proof."""
from copy import deepcopy
from itertools import product
import unittest
import round14
from merge_arms import merge
from relation_kernel import cases

class ComplementTests(unittest.TestCase):
    def test_merge_two_disjoint_complements(self):
        P=[[],'diff-cycle']
        old=[[],['rel-open',0,1,0,[None,P,None]]]
        A=deepcopy(old);A[1][4][0]=P
        B=deepcopy(old);B[1][4][2]=P
        self.assertEqual(merge(old,(A,B)),1)
        self.assertEqual(old[1][0],'rel-cover')
    def test_cannot_overwrite_certified_sibling(self):
        old=[[],['rel-open',0,1,0,[None,[[],'carry'],None]]]
        A=deepcopy(old);A[1][4][1]=[[],'prefix']
        with self.assertRaises(ValueError):merge(old,(A,))
    def test_ladder_covers_the_original_missing_arm(self):
        for d,u,v,side in product(range(-4,5),range(5),range(5),(0,2)):
            original=cases(2,0,1,d)[side]
            pts=(u,v)
            def sat(rows):return all(sum(a*b for a,b in zip(row,pts))<=rhs for row,rhs in rows)
            sub=cases(2,0,1,d+(-1 if side==0 else 1))
            self.assertEqual(sum(sat((*original,*r)) for r in sub),int(sat(original)))
if __name__=='__main__':unittest.main()
