"""Small exact regression tests for the ten-case arithmetic guards."""
import itertools,random,unittest
from fractions import Fraction as F
import replay_ten
from corners import upper_nonpositive
from order_guard import guards
from sparse_prefix import strictly_below

class Arithmetic(unittest.TestCase):
    def test_strict_prefix_rounding(self):
        for d in range(1,18):
            for a in range(1,22):
                q=F(a,d)
                last=0
                for m in range(7):
                    y=strictly_below(q,m)
                    self.assertLess(y,q)
                    self.assertGreaterEqual(y,last)
                    self.assertLessEqual(y.numerator.bit_count(),m)
                    last=y
                    for grid in (16,64,256):
                        b=(a*grid-1)//d
                        v=max(x for x in range(b+1) if x.bit_count()<=m)
                        self.assertGreaterEqual(y,F(v,grid))
    def test_exact_corners(self):
        r=random.Random(921)
        for n in (1,2,3,4):
            terms=list(itertools.chain.from_iterable(itertools.combinations(range(n),k) for k in range(n+1)))
            for _ in range(120):
                p=tuple((a,r.randrange(-3,4)) for a in terms)
                L=[r.randrange(3) for _ in range(n)]
                H=[r.choice((x,x+1,x+2,None)) for x in L]
                def f(v):
                    s=F(0)
                    for a,b in p:
                        if all(v[i] is not None for i in a):s+=F(b,1<<sum(v[i] for i in a))
                    return s
                grid=[list(range(a,b+1)) if b is not None else [a,a+1,a+2,None] for a,b in zip(L,H)]
                self.assertEqual(upper_nonpositive(p,L,H),max(map(f,itertools.product(*grid)))<=0)
    def test_chronological_premise(self):
        for dist in (1,2,3):
            p=dist+1;q=1
            g=tuple((t,t) for t in range(p))+((p,q),(p,p),(p+2,p+1))
            for prefix in itertools.product(range(1,5),repeat=p):
                L=(*prefix,1,1,0)
                for k,row in guards(g,L):
                    self.assertEqual(replay_ten.checked_order(g,L,['chrono-order',k,row[1],None]),row)
                    z=F(1)
                    for t in range(q,p):z*=1+F(1,1<<L[t])
                    for x,y in itertools.product(range(1,10),repeat=2):
                        if z*F(1,1<<y)>F(1,1<<x):
                            self.assertLessEqual(y-x,row[1])
    def test_motif_certificates_against_integer_expansion(self):
        import distinct_motif,motif
        rng=random.Random(310)
        for q,d,t in ((0,1,1),(2,1,5),(2,2,4),(1,3,4)):
            p=q+d;k=p+1;n=k+2+t
            g=tuple((a,a) for a in range(p))+((p,q),(p,p),(k+1,k))
            g+=tuple((a,a) for a in range(k+2,n))
            u,a,b=motif.anchor(g)
            T=1<<(n-2)
            for _ in range(1250):
                L=[rng.randrange(1,9) for i in range(n)];L[k+1]=0
                H=[lo+rng.choice((0,0,1,3,7)) for lo in L];H[k+1]=0
                lo=list(L);hi=list(H)
                closed=distinct_motif.leaf(g,[],L,H,T,['distinct-motif'])
                for __ in range(4):
                    x=[rng.randint(a,b) for a,b in zip(L,H)]
                    y=1<<sum(x);A=[y]
                    for i,(l,r) in enumerate(g):A.append(A[l]+(A[r]>>x[i]))
                    if closed and A[-1]>=4*y:self.assertLessEqual(A[-1].bit_count(),T)
                    x[k-1]=x[k];y=1<<sum(x);A=[y]
                    for i,(l,r) in enumerate(g):A.append(A[l]+(A[r]>>x[i]))
                    self.assertTrue(motif.leaf(g,[],x,x,['motif-collision',a,b],T))
                    self.assertLessEqual(A[-1].bit_count(),T)
    def test_canonical_identity_and_equal_join(self):
        from math import prod
        from equal_joins import leaf as ej
        for G in (2,4,8,16,32):
            for a in range(G):
                self.assertEqual(((1<<G)-1).bit_count(),
                                 (((1<<G)-1)*((1<<a)+1)).bit_count())
            k=G.bit_length()-1
            for mask in range(1<<k):
                S=[1<<i for i in range(k) if mask>>i&1]
                f=prod((1+(1<<x)) for x in S)
                for x in range(G-1):
                    scale=max(G-2,sum(S)+x)
                    v=((1<<G)-1)<<(scale-G+2)
                    v+=f<<(scale-sum(S)-x)
                    self.assertLessEqual(v.bit_count(),G)
        g=((0,0),(1,1),(2,2),(3,2),(3,3),(5,4),(6,6))
        rng=random.Random(1376)
        for _ in range(500):
            x=[rng.randrange(1,20) for _ in g];x[5]=x[4]
            root=1<<sum(x);A=[root]
            for k,(a,b) in enumerate(g):A.append(A[a]+(A[b]>>x[k]))
            self.assertTrue(ej(g,[],x,x,1<<(len(g)-2),['equal-join']))
            if A[-1]>=4*root:self.assertLessEqual(A[-1].bit_count(),1<<(len(g)-2))
    def test_checker_rejects_bad_guard(self):
        replay_ten.activate()
        g=((0,0),(1,1),(2,2),(3,2),(3,3),(5,4))
        L=(1,1,1,1,1,0);H=(None,)*6
        with self.assertRaises(ValueError):
            replay_ten.phase_wave.check(g,4,len(g),[[],['chrono-order',4,-1,[[],'carry']]],raw=[],initial_box=(L,H))
        with self.assertRaises(ValueError):
            replay_ten.phase_wave.check(g,4,len(g),[[],['chrono-order',4,0,[[],'pending']]],raw=[],initial_box=(L,H))
        self.assertEqual(len(replay_ten.scope()),10)

if __name__=='__main__':unittest.main()
