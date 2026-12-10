from collections import Counter
import random
import unittest
from packets import ROOT,Packets,packet_bound
from strength import grow
from resume import unpack
from cells import accepts,geometry,setup
from model import cases


class PacketTest(unittest.TestCase):
    def test_equal_nonconstant_exponents(self):
        rows=[((1,-1),0),((-1,1),0)]
        p=Packets(rows,[1,1],[None,None])
        self.assertTrue(p.hard)
        self.assertEqual(p.atoms((0,1,2,3)),Counter({0:2,-2:1}))
        self.assertFalse(p.bad)

    def test_affine_fraction_contradiction(self):
        # g0=g1+1/2 has rational points but not integer exponents.
        p=Packets([((-2,2),-1),((2,-2),1)],[0,0],[None,None])
        self.assertTrue(p.hard)
        p.atoms((1,2))
        self.assertTrue(p.bad)

    def test_joint_row_forces_a_deeper_token(self):
        p=Packets([((-1,-1),-7)],[0,0],[None,None],row_strength=True)
        self.assertEqual(p.strengthened_range(1),(0,None))
        self.assertEqual(p.strengthened_range(3),(-7,None))
        self.assertEqual(p.atoms((3,)),Counter({-7:1}))

    def test_paused_coefficients_and_ranges(self):
        rng=random.Random(826246)
        for t in range(250):
            n=5
            w=[rng.randrange(0,7) for _ in range(n)]
            A=[]
            for _ in range(3):
                c=tuple(rng.randrange(-2,3) for _ in range(n))
                b=sum(x*y for x,y in zip(c,w))
                A.extend(((c,b),(tuple(-v for v in c),-b)))
            p=Packets(sorted(dict(A).items()),[0]*n,[8]*n)
            for _ in range(4):
                terms=[(rng.randrange(1<<n),rng.randrange(0,2),rng.choice((-1,1))) for _ in range(12)]
                # Independently compare all integer values at a known member against signed interval bands.
                origin=64
                actual=sum(z<<(origin+c-sum(w[i] for i in range(n) if m>>i&1)) for m,c,z in terms)
                parts=list(p.packed(terms))
                self.assertFalse(p.bad)
                upper=sum(z<<(origin+(u if z>0 else l)) for u,l,z in parts)
                lower=sum(z<<(origin+(l if z>0 else u)) for u,l,z in parts)
                self.assertLessEqual(lower,actual);self.assertLessEqual(actual,upper)

    def test_all_witnesses_remain_under_affine_caps(self):
        W={v['id']:v['witness'] for v in unpack(ROOT/'xilon_proof_resume'/'lifted-witnesses.jsonl.gz')}
        rng=random.Random(832)
        for i,g,j in cases(ROOT/'xilon_commute'/'registru.csv', ROOT/'xilon_one_skip'/'root-receipt.json'):
            x=W[i]['gaps']; n=len(g)
            _,items,_=setup(g,j)
            for _ in range(4):
                rows=geometry(g,j)
                for k in range(n):
                    row=tuple(int(k==a) for a in range(n))
                    rows.append((tuple(-v for v in row),-max(0,x[k]-rng.randrange(4))))
                for _ in range(2):
                    a,b=rng.sample(range(n),2)
                    c=tuple(int(k==a)-int(k==b) for k in range(n)); h=x[a]-x[b]
                    rows.extend(((c,h),(tuple(-v for v in c),-h)))
                rows,ep,proof=grow(rows,items,n)
                self.assertTrue(accepts(rows,x))
                self.assertIsNone(proof)
                p=packet_bound(g,j,items,rows,*ep)
                self.assertTrue(p is None or (p[0]=='strong-affine-weight' and p[1]>=W[i]['weight']),(i,x,p))


if __name__=='__main__':
    unittest.main()
