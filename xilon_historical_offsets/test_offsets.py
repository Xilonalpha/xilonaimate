"""Finite exact controls for the checker; not used as a proof premise."""
from itertools import product, permutations
from random import Random
import json
from offset_wave import scope,refinements,cells,census
from check_head import difference_paths,inferred_affine

def test_matrix():
    rng=Random(30512)
    assignments=0; arcs_tested=0
    n=4
    for _ in range(250):
        base=[rng.randrange(4) for _ in range(n)]
        D=[]
        for a,b in permutations(range(n),2):
            if rng.randrange(3)==0:
                row=tuple(int(i==a)-int(i==b) for i in range(n))
                D.append((row,base[a]-base[b]+rng.randrange(3)))
        W=difference_paths(tuple(D),n)
        assert W is not None
        for g in product(range(4),repeat=n):
            if not all(sum(x*y for x,y in zip(r,g))<=d for r,d in D):continue
            assignments+=1
            for a,b in permutations(range(n),2):
                k=W[a][b]
                if k is None:continue
                arcs_tested+=1
                assert g[a]-g[b]<=k
                assert g[b]>=g[a]-k
    assert difference_paths((((1,-1),-1),((-1,1),0)),2) is None
    return assignments,arcs_tested

def test_covers():
    checks=0
    for x in scope():
        g=tuple(map(tuple,x['graph']));j=x['first']
        for c in x['open_cells']:
            Ds=refinements(g,j,c)
            if not Ds:continue
            n=len(g);start=2 if c==2 else 0
            a,b,d=inferred_affine(Ds[0]);assert d==start
            assert inferred_affine(Ds[1])==(a,b,start+1)
            for d in range(start,16):
                y=[3]*n;y[b]+=d
                good=[k for k,D in enumerate(Ds) if all(sum(u*v for u,v in zip(r,y))<=z for r,z in D[-(1 if k==2 else 2):])]
                assert good==[min(2,d-start)]
                checks+=1
    return checks
def test_census():
    S=[dict(id='A',open_cells=[0,2]),dict(id='B',open_cells=[1,2]),dict(id='C',open_cells=[2])]
    seen={(0,0,-1),(1,1,-1),(1,2,0),(1,2,1),(1,2,2),(2,2,-1)}
    closed,full,left=census(S,seen)
    assert len(closed)==4 and full=={'B','C'} and left=={'A':[2]}

if __name__=='__main__':
    test_census()
    a,b=test_matrix()
    print(json.dumps(dict(generated_systems=250,satisfying_integer_assignments=a,path_inequalities_checked=b,refinement_checks=test_covers())))
