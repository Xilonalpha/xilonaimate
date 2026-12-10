from collections import Counter
import gzip
import json
from pathlib import Path
import random
import unittest
from resume import ROOT,symmetry
from strength import phase_equations,grow,mass_cap,prefix_cap
from engine import normalize
from cells import accepts,geometry,setup
from model import cases


class Resume(unittest.TestCase):
    def test_affine_envelope(self):
        D=1<<12
        z,forms=phase_equations([(0,2,-1),(1,0,1),(3,0,1),(4,0,1),(5,0,1)],
                               [4,8,None],3)
        self.assertEqual(z, -4*D+(D>>4)+(D>>12))
        self.assertEqual(forms[2],(z,D+(D>>4)))
        self.assertEqual(forms[0],(-4*D,D+(D>>8)))

    def test_small_towers(self):
        self.assertEqual(mass_cap(Counter({-2:16,-3:3}),2),4)
        self.assertEqual(mass_cap(Counter({2:1,-10000000:4}),2),5)
        self.assertEqual(mass_cap(Counter({-1:3}),1),0)

    def test_all_realizations_and_random_envelopes(self):
        base=ROOT/'xilon_proof_engine'/'incumbents.jsonl.gz'
        with gzip.open(base,'rt') as f:
            w={z['id']:z['witness'] for z in map(json.loads,f)}
        rng=random.Random(99551)
        for i,g,j in cases(ROOT/'xilon_commute'/'registru.csv', ROOT/'xilon_one_skip'/'root-receipt.json'):
            x=w[i]['gaps']; truth=w[i]['weight']
            base=geometry(g,j)
            _,items,_=setup(g,j)
            groups,sym=symmetry(g,j)
            # Sort witness values within the proved exchange classes.
            y=x[:]
            for group in groups:
                for k,v in zip(group,sorted(x[t] for t in group)):y[k]=v
            self.assertTrue(accepts(sym,y))
            for _ in range(10):
                lo=[max(v-rng.randrange(0,8),0) for v in y]
                hi=[v+rng.randrange(0,8) if rng.random()<0.8 else None for v in y]
                b=base+sym
                for k in range(len(x)):
                    row=tuple(int(a==k) for a in range(len(x)))
                    b.append((tuple(-v for v in row),-lo[k]))
                    if hi[k] is not None:b.append((row,hi[k]))
                rows,ep,proof=grow(b,items,len(x))
                self.assertIsNone(proof,(i,y))
                self.assertTrue(accepts(rows,y))
                self.assertGreaterEqual(prefix_cap(g,j,*ep),truth)


if __name__=='__main__':
    unittest.main()
