"""Check ordered geometry against actual integer addition chains."""
import random
import unittest
from fractions import Fraction
from family_heads import domain


class NormalizedGeometry(unittest.TestCase):
    def test_exact_chain_simulations(self):
        randomizer=random.Random(938401321)
        seen_order=0
        seen_floor=0
        seen_skip=0
        seen_colored=0
        for _ in range(900):
            # blocks[i] stores its base followed by consecutive doubles.
            blocks=[[1]]
            starts=[0]
            graph=[]
            gaps=[]
            U=[Fraction(1)]
            for i in range(8):
                r=randomizer.randrange(4)
                for _ in range(r):
                    blocks[i].append(blocks[i][-1]*2)
                current=blocks[i][-1]
                nums=[(p,u,v) for p,b in enumerate(blocks) for u,v in enumerate(b)]
                choices=[]
                for a,(p,u,x) in enumerate(nums):
                    for q,t,y in nums[:a+1]:
                        if current<x+y<2*current:
                            choices.append((p,u,x,q,t,y))
                if not choices:break
                p,u,x,q,t,y=randomizer.choice(choices)
                scale=starts[-1]+r
                gap=scale-starts[q]-t
                value=x+y
                self.assertEqual(value,Fraction(2)**scale*(U[p]+Fraction(2)**(-gap)*U[q]))
                normalized=Fraction(value,1<<scale)
                self.assertGreater(normalized,U[-1])
                graph.append((p,q));gaps.append(gap)
                seen_skip+=p<i
                U.append(normalized);blocks.append([value]);starts.append(scale)
            g=tuple(graph)
            for row,hi in domain(g,'ordered'):
                self.assertLessEqual(sum(x*y for x,y in zip(row,gaps)),hi)
                seen_order+=sum(x!=0 for x in row)==2
                seen_floor+=hi<-1
            levels=[u.numerator.bit_length()-u.denominator.bit_length() for u in U]
            rises=[i for i in range(1,len(U)) if levels[i]>levels[i-1]]
            if len(rises)>=2:
                j,n=rises[:2]
                for row,hi in domain(g[:n],'colored',j):
                    self.assertLessEqual(sum(x*y for x,y in zip(row,gaps)),hi)
                seen_colored+=1
        self.assertGreater(seen_order,10)
        self.assertGreater(seen_floor,10)
        self.assertGreater(seen_skip,10)
        self.assertGreater(seen_colored,10)

    def test_only_named_profiles(self):
        with self.assertRaises(ValueError):
            domain(((0,0),),'unverified')
        with self.assertRaises(ValueError):
            domain(((0,0),(1,0),(2,0)),'colored')


if __name__=='__main__':unittest.main()
