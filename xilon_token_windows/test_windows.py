import random
import unittest
from windows import ROOT,fast_cap,caps
from layer import unpack
from margin import tight,max_popcount,richer
from strength import grow
from cells import accepts,geometry,setup
from model import cases


class Windows(unittest.TestCase):
    def test_exact_intervals_against_real_values(self):
        r=random.Random(784716)
        for t in range(2500):
            e=[r.randrange(-28,3) for _ in range(r.randrange(2,120))]
            A=sum(1<<(x+28) for x in e)
            k=A.bit_length()-29
            lim=[(x+r.randrange(5),x-r.randrange(5) if r.random()<0.7 else None) for x in e]
            bound=fast_cap(lim,k-r.randrange(3),k+r.randrange(2))
            self.assertGreaterEqual(bound,A.bit_count())

    def test_occupancy_can_strictly_improve_ancestry(self):
        x=[(2,2)]+[(0,-2)]*10
        # A leading token supplied by itself does not predict the
        # extra competition for the 1 and 2 twos-power columns.
        y=[(2,2)]+[(0,-2)]*4+[(-1,-1)]*4
        self.assertEqual(fast_cap(x,2,2),5)
        self.assertLess(fast_cap(y,2,2),len(y))

    def test_magnitude_windows(self):
        r=random.Random(741723)
        for t in range(500):
            a=r.randrange(300);b=a+r.randrange(60)
            self.assertEqual(max_popcount(a,b),max(v.bit_count() for v in range(a,b+1)))
            e=[r.randrange(-18,3) for _ in range(r.randrange(2,70))]
            A=sum(1<<(x+18) for x in e)
            k=A.bit_length()-19
            Q=max(0,A-r.randrange(0,10000))
            lim=[(x+r.randrange(5),x-r.randrange(5) if r.random()<0.7 else None) for x in e]
            bound=tight(lim,k-r.randrange(3),k+r.randrange(2),Q,18)
            self.assertGreaterEqual(bound,A.bit_count())

    def test_reachable_witness_caps(self):
        W={z['id']:z['witness'] for z in unpack(ROOT/'xilon_proof_resume'/'lifted-witnesses.jsonl.gz')}
        rr=random.Random(184)
        for i,g,j in cases(ROOT/'xilon_commute'/'registru.csv',ROOT/'xilon_one_skip'/'root-receipt.json'):
            x=W[i]['gaps'];n=len(g)
            _,I,_=setup(g,j)
            for _ in range(3):
                rows=geometry(g,j)
                for k,v in enumerate(x):
                    c=tuple(int(k==a) for a in range(n))
                    rows.append((tuple(-t for t in c),-max(0,v-rr.randrange(6))))
                    if rr.random()<0.7:rows.append((c,v+rr.randrange(6)))
                R,e,z=grow(rows,I,n)
                self.assertIsNone(z)
                self.assertTrue(accepts(R,x))
                w,_=caps(g,j,R,e,I)
                self.assertGreaterEqual(w,W[i]['weight'],i)
                z,_=richer(g,j,R,e,I)
                self.assertGreaterEqual(z,W[i]['weight'],i)

if __name__=='__main__':unittest.main()
