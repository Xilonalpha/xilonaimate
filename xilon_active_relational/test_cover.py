"""Finite exact controls and rejection tests for the three-way kernel rule."""
from itertools import product
import unittest
import round17
import relation_kernel
import phase_wave

class Covers(unittest.TestCase):
    def test_exact_disjoint_integer_partition(self):
        for d,x,y in product(range(-7,8),repeat=3):
            pts=(x,y)
            got=[all(sum(a*b for a,b in zip(row,pts))<=rhs for row,rhs in u)
                 for u in relation_kernel.cases(2,0,1,d)]
            self.assertEqual(got,[x-y<d,x-y==d,x-y>d])
    def test_relational_arity_and_open_child_rejected(self):
        relation_kernel.activate()
        G=((0,0),(1,1),(2,2))
        D=[((1,-1,0),0),((-1,1,0),-1)]
        close=[[],'diff-cycle'];open_leaf=[[],'pending']
        def node(children):return [[],['rel-cover',0,1,0,children]]
        self.assertTrue(phase_wave.check(G,2,3,node([close]*3),raw=D))
        for children in ([close,close,open_leaf],[close,close],[close]*4):
            with self.assertRaises(ValueError):phase_wave.check(G,2,3,node(children),raw=D)
    def test_partial_cover_remains_pending(self):
        relation_kernel.activate()
        G=((0,0),(1,1),(2,2))
        D=[((1,-1,0),0),((-1,1,0),-1)]
        close=[[],'diff-cycle']
        p=[[],['rel-open',0,1,0,[None,close,None]]]
        F={}
        phase_wave.check(G,2,3,p,raw=D,frontier=F)
        self.assertIn((),F)
        with self.assertRaises(ValueError):phase_wave.check(G,2,3,p,raw=D)
    def test_interval_weight_against_brute_force(self):
        from band import maximum
        for a,b in product(range(32),repeat=2):
            if a<=b:self.assertEqual(maximum(a,b),max(n.bit_count() for n in range(a,b+1)))
    def test_declines_invalid_geometry(self):
        for t in ((2,1,0,0),(2,1,1,0),(2,0,2,0),(2,0,1,False)):
            with self.assertRaises(ValueError):relation_kernel.cases(*t)
    def test_shift_gain_is_a_nonnegative_score(self):
        from screen import shift_gain
        G=((0,0),(1,1),(2,2))
        self.assertGreater(shift_gain(G,0,1,0),0)
        self.assertGreaterEqual(shift_gain(G,0,1,-1),0)
if __name__=='__main__':unittest.main()
