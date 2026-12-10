"""Regression controls against changing previously certified branches."""
import copy
import unittest
from fractions import Fraction
from itertools import product
from phase_wave import diff
class Checks(unittest.TestCase):
    def setUp(self):
        self.old=[[],['split',1,5,[[[1,2,7,0,1]],'pending'],[[],'carry']]]
        self.new=copy.deepcopy(self.old)
        self.new[1][3][0].append([0,2,3,8,2])
        self.new[1][3][1]='phase'
    def test_only_new_proof(self):
        self.assertEqual(list(diff(self.old,self.new)),[[(0,),[[[0,2,3,8,2]],'phase']]])
    def test_wrong_sibling(self):
        self.new[1][4][1]='empty'
        with self.assertRaises(ValueError):list(diff(self.old,self.new))
    def test_changed_parent_propagation(self):
        self.new[1][3][0][0][2]=6
        with self.assertRaises(ValueError):list(diff(self.old,self.new))
    def test_changed_branch(self):
        self.new[1][2]=6
        with self.assertRaises(ValueError):list(diff(self.old,self.new))
class JointPhase(unittest.TestCase):
    def test_exact_discarded_semispaces(self):
        graphs = ([(0,0),(1,1),(2,2),(3,3)], [(0,0),(1,1),(2,0),(3,1)])
        checked=0
        for g,permutation,edge,offset in product(graphs,((0,1,2,3),(3,2,0,1)),(0,1,2),(-1,0,2)):
            d=[[None]*4 for _ in range(4)]
            for i in range(4):d[i][i]=0
            pairs=[(permutation[k],permutation[k+1],offset if k==edge else 0) for k in range(3)]
            for u,v,w in pairs:d[u][v]=w
            for k,i,j in product(range(4),repeat=3):
                if d[i][k] is not None and d[k][j] is not None:
                    v=d[i][k]+d[k][j]
                    d[i][j]=v if d[i][j] is None else min(d[i][j],v)
            vals={}
            def value(x):
                x=tuple(x)
                if x not in vals:
                    f=[Fraction(1)]
                    for (a,b),t in zip(g,x):
                        f.append(f[a]+f[b]/2**t)
                    vals[x]=f
                return vals[x]
            points=[x for x in product(range(5),repeat=4) if all(x[u]-x[v]<=w for u,v,w in pairs)]
            for i,b,up,(k,B) in product(range(4),range(5),(True,False),((2,2),(3,2),(3,4),(4,4))):
                p=([0]*4 if up else [4]*4)
                for v in range(4):
                    w=d[i][v] if up else d[v][i]
                    if w is not None:p[v]=max(0,b-w) if up else min(4,b+w)
                empty=any(t<0 or t>4 for t in p)
                bad=empty or (value(p)[k]<B if up else value(p)[k]>=B)
                if bad:
                    checked+=1
                    for y in points:
                        if y[i]>=b if up else y[i]<=b:
                            self.assertTrue(value(y)[k]<B if up else value(y)[k]>=B)
        self.assertGreater(checked,1000)

if __name__=='__main__':unittest.main()
