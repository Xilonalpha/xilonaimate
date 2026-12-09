"""Independent integer chains, exact covers and tampering regressions."""
import random
import unittest
from engine import replay,solve,append_split
from cells import setup
from general import general_model,reconstruct


class Engine(unittest.TestCase):
    def test_partial_cover_and_counterexample(self):
        graph=tuple(map(tuple,[[0,0],[1,1],[2,2],[3,0],[3,3],[5,4],[6,5],[7,7],[8,8],[9,9],[10,10]]))
        j=6
        # The certified upper branch (formal monomial sum) needs no solver.
        p,n=solve(graph,j,2000,None,budget=2)
        self.assertEqual(p[0],'weight')
        self.assertEqual(replay(graph,j,2000,p),{'weight':1})
        with self.assertRaises(ValueError):
            replay(graph,j,0,p)
        # A split with one unresolved child is still reported as partial.
        forms,_,K=setup(graph,j)
        t=['split',0,1,0,['pending'],['pending']]
        self.assertEqual(replay(graph,j,512,t),{'pending':2,'split':1})
        with self.assertRaises(ValueError):
            replay(graph,j,512,['split',0,0,0,['pending'],['pending']])

    def test_general_chains(self):
        rng=random.Random(954418)
        several=0
        aggregate=0
        for f in range(1,11):
            for _ in range(80):
                A=[1]; blocks=[]; graph=[]; rises=[0]; d=[]; g=[]
                for i in range(f):
                    run=rng.randrange(4) if i else rng.randrange(1,5)
                    block=[A[-1]<<j for j in range(run+1)]
                    d.append(run)
                    blocks.append(block)
                    candidates=[(v,p,q,k) for p in range(i+1) for q in range(p+1)
                                for k,val in enumerate(blocks[q])
                                if block[-1]<(v:=blocks[p][-1]+val)<2*block[-1]]
                    if not candidates:break
                    v,p,q,k=rng.choice(candidates)
                    graph.append((p,q)); A.append(v)
                    g.append(sum(d[q:i+1])-k)
                    rises.append(rises[-1]+v.bit_length()-block[-1].bit_length())
                if len(graph)!=f:continue
                M=general_model(graph,rises)
                C,actual,weights=reconstruct(M,d+g)
                self.assertEqual(C[-1],A[-1])
                self.assertEqual(weights,[v.bit_count() for v in A])
                self.assertEqual(sum(actual),rises[-1])
                several+=sum(i!=p for i,(p,q) in enumerate(graph))>=2
                aggregate+=1
        self.assertGreater(several,0)
        self.assertGreater(aggregate,350)

if __name__=='__main__':
    unittest.main()
