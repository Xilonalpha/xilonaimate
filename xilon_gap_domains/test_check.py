import copy
from fractions import Fraction
import unittest
from check import verify, mass
from produce import certificate, floor_log2_ratio

class Domains(unittest.TestCase):
    def entry(self):
        row=certificate((0,0,2,3),1000,False)
        self.assertEqual(row['status'],'closed')
        self.assertTrue(row['types'].get('transport',0)>0)
        return row

    def test_exact_ratio(self):
        for a,b in [(1,3),(3,2),(2,8),(9,2),(2**62,3),(2,2**30+1)]:
            k=floor_log2_ratio(a,b)
            def power(e):
                return Fraction(1<<e) if e>=0 else Fraction(1,1<<(-e))
            self.assertLessEqual(power(k),Fraction(a,b))
            self.assertLess(Fraction(a,b),power(k+1))

    def test_box_replays(self):
        self.assertEqual(verify(self.entry(),{}),(0,0,2,3))

    def test_bad_cut_does_not_replay(self):
        row=self.entry()
        row['proof'][0].insert(0,['end-hi',0,0])
        with self.assertRaises(ValueError):
            verify(row,{})

    def test_false_transport_does_not_replay(self):
        row=self.entry()
        row['proof']=[[],'transport']
        with self.assertRaises(ValueError):
            verify(row,{})

    def test_infinite_bound(self):
        self.assertEqual(mass((0,1,2),[None,1,None],3),Fraction(3,2))

if __name__=='__main__':
    unittest.main()
