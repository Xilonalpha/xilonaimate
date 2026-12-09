import copy, random, unittest
from fractions import Fraction
from replay_tail import checker,source_id
from tail import cases,certificate,components,capped
from produce import all_affine,old

class TailProof(unittest.TestCase):
    def test_predecessor_required(self):
        p=list(cases())[1][:7]
        first=certificate(p[:-1],0,500,True,True,None,(components,capped),False)
        second=certificate(p,0,1000,True,True,None,(components,capped),True)
        self.assertEqual(first['status'],'closed')
        self.assertEqual(second['status'],'closed')
        self.assertTrue(checker.verify(first,source_id(p[:-1]),{},universal=True))
        self.assertTrue(checker.verify(second,source_id(p),{},universal=True,proven_tails={p[:-1]}))
        with self.assertRaises(ValueError):
            checker.verify(second,source_id(p),{},universal=True)

    def test_reverse_affine(self):
        # The producer's simultaneous derivatives match the older
        # exact coordinate-at-a-time recurrence.
        r=random.Random(582)
        for _ in range(500):
            n=r.randrange(2,12)
            p=[r.randrange(i+1) for i in range(n)]
            g=[r.choice([None,1,1,3,7,10]) for _ in p]
            for i,a,b,c in all_affine(p,g,n):
                self.assertEqual((a,b,c),old.affine(p,g,n,i))
            self.assertEqual(checker.integer_mass(p,g,n),checker.base.mass(p,g,n))
            lo=[r.randrange(7) for _ in p]
            hi=[v if r.randrange(2) else None for v in lo]
            tables,scale,_=checker.scaled_group_mass(p,lo,hi)
            frac=checker.group_mass(p,lo,hi)
            for x,y in zip(tables,frac):
                self.assertEqual({frozenset(i for i in range(n) if mask>>i&1):Fraction(c,1<<scale)
                                  for mask,c in x.items()},dict(y))

if __name__=='__main__':unittest.main()
