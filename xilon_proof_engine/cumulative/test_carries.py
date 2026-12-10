"""Independent integer oracle and physical-chain regression checks."""
import random
import unittest
from pathlib import Path
from carries import min_popcount,residual_min,schedule,evaluate
from apply import ROOT,unpack
from bands import polys
from model import chain,cases


def bits_generated(x,y):
    # At column i, outgoing carry is 1 iff majority of the two bits
    # and incoming bit is 1. Independent of the weight identity.
    b=0; carried=set()
    for i in range(max(x.bit_length(),y.bit_length())+1):
        q=((x>>i)&1)+((y>>i)&1)+b
        b=q>=2
        if b:carried.add(i)
    return carried

class CarryTest(unittest.TestCase):
    def test_prefix_minimum_against_exhaustive_intervals(self):
        for a in range(256):
            cur=20
            for b in range(a,256):
                cur=min(cur,b.bit_count())
                self.assertEqual(min_popcount(a,b),cur)
        self.assertEqual(residual_min(7,9,3),0)
        self.assertEqual(min_popcount(2**300+2**180-1,2**300+2**180+10),2)

    def test_window_selection(self):
        self.assertEqual(schedule((1,1),(1,1),0,0,(0,0)),(0,[]))
        v,p=schedule((27,27),(25,25),0,4,(3,4))
        self.assertEqual(v,1)
        self.assertTrue(all(b<3 for _,b,*_ in p))

    def test_174251_rising_additions(self):
        r=random.Random(9261971)
        n=0
        while n<174251:
            k=r.randrange(1,63)
            x=r.randrange(1<<k,1<<(k+1))
            y=r.randrange(1,1<<(k+1))
            if (x+y).bit_length()!=k+2:continue
            n+=1
            L=min(x.bit_length(),y.bit_length())-1
            C=bits_generated(x,y)
            self.assertTrue(set(range(L,k+1))<=C)
            if L>0:
                u=0; found=0
                while u<L:
                    w=min(r.randrange(1,17),L-u)
                    mask=(1<<w)-1
                    a=((x>>u)&mask).bit_count()
                    b=((y>>u)&mask).bit_count()
                    c=max(0,a+b-w)
                    self.assertLessEqual(c,len(C.intersection(range(u,u+w))))
                    found+=c;u+=w
                self.assertLessEqual(k-L+1+found,len(C))
            self.assertEqual(x.bit_count()+y.bit_count()-(x+y).bit_count(),len(C))

    def test_caps_on_the_87_physical_witnesses(self):
        r=random.Random(9672)
        cert={x['id']:x['witness'] for x in unpack(ROOT/'xilon_proof_resume'/'lifted-witnesses.jsonl.gz')}
        for i,g,j in cases(ROOT/'xilon_commute'/'registru.csv',ROOT/'xilon_one_skip'/'root-receipt.json'):
            x=cert[i]['gaps']; L,A,rises,d=chain(g,j,x)
            raw=[len(q) for q in polys(g)]
            for _ in range(6):
                lo=[max(v-r.randrange(0,7),0) for v in x]
                hi=[v+r.randrange(0,7) if r.random()<0.8 else None for v in x]
                cap,_=evaluate(g,j,lo,hi,raw,details=True)
                self.assertGreaterEqual(cap,L[-1].bit_count(),i)

if __name__=='__main__':unittest.main()
