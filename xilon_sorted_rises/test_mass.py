"""Rigorous-cut property tests against independently built integer chains."""
from fractions import Fraction
import random
import unittest
from mass import ROOT,read_records,interval_children
from check_head import head_ones,atom_census,check
from xilon_checkpoint_core import graft
from engine import accepts
from bands import polys
from model import chain,cases


class MassTest(unittest.TestCase):
    def test_exact_checkpoint_and_graft(self):
        g=((0,0),(1,1),(2,2))
        proof=[[],['split',0,2,[[],'pending'],[[],'pending']]]
        branches={}
        counts=check(g,1,1,proof,raw=[],frontier=branches)
        self.assertEqual(counts,{'split':1,'pending':2})
        self.assertEqual(branches,{(0,):((0,0,0),(2,None,None)),
                                   (1,):((3,0,0),(None,None,None))})
        with self.assertRaisesRegex(ValueError,'unknown proof leaf'):
            check(g,1,1,proof,raw=[])
        with self.assertRaisesRegex(ValueError,'bad arithmetic'):
            check(g,1,1,graft(proof,(1,),[[],'empty']),raw=[],frontier={})
        with self.assertRaisesRegex(ValueError,'not an open leaf'):
            graft(proof,(1,),[[],'pending'])

    def test_complementary_integer_intervals(self):
        for coord in range(3):
            segments=list(interval_children(3,[],coord,[0,3,7,10]))
            self.assertEqual(len(segments),5)
            for x in range(400):
                t=[5,5,5];t[coord]=x
                self.assertEqual(sum(accepts(Q,t) for Q in segments),1)
        with self.assertRaises(ValueError):
            list(interval_children(3,[],0,[0,0]))

    def test_both_rises_on_realized_motifs(self):
        rng=random.Random(938421)
        witnesses={v['id']:v['witness'] for v in read_records(ROOT/'xilon_proof_resume'/'lifted-witnesses.jsonl.gz')}
        total=0;mixed_final=0
        for i,g,j in cases(ROOT/'xilon_commute'/'registru.csv',ROOT/'xilon_one_skip'/'root-receipt.json'):
            x=witnesses[i]['gaps']; n=len(g); P=polys(g)
            C,A,rises,d=chain(g,j,x)
            for t,h in [(j,1),(n,2)]:
                p,q=g[t-1]
                upto=x[t-1]+h-int(q>=j)-1
                W=Fraction(A[p],1<<sum(d[:p]))
                if t==n and p!=q:mixed_final+=1
                for c in range(2,min(16,upto)+1):
                    self.assertLess(W,1<<h)
                    self.assertGreater(W,Fraction(1<<h)-Fraction(2)**(h-c))
                    total+=1
                for _ in range(3):
                    lo=[max(0,k-rng.randrange(0,5)) for k in x]
                    hi=[k+rng.randrange(0,6) if rng.random()<0.8 else None for k in x]
                    F=atom_census(P[p],lo,hi)
                    L=lo[t-1]+h-int(q>=j)-1
                    cap=head_ones(F,0,int(p>=j),((h,L),))
                    self.assertGreaterEqual(cap,A[p].bit_count(),i)
        self.assertGreater(total,20)
        self.assertGreater(mixed_final,0)

if __name__=='__main__':unittest.main()
