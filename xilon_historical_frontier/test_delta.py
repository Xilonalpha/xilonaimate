"""Finite exact cross-checks for the optimized inherited-box replay."""
from fractions import Fraction
from random import Random
import json
from frontier_wave import scope,jobs
from check_head import check,rise_penalties,component_atoms,exponent_components
from bands import polys

def dyadic(e):return Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)
def reference(g,j,lo,hi):
    bottom=[Fraction(1)];result=[0]*len(g)
    for i,(p,q) in enumerate(g,1):
        gap=hi[i-1]
        bottom.append(bottom[p]+(0 if gap is None else bottom[q]/(1<<gap)))
        if i not in (j,len(g)):continue
        d=max(int(i>j)-int(p>=j),lo[i-1]+int(i>j)-int(q>=j))
        h=1 if i==j else 2
        result[i-1]=int(bottom[i]>=(1<<h)+Fraction(1<<h,1<<(d+1)))
    return result

def main():
    R=Random(16512);S=scope();n=0;atom=0
    for _,_,_,g,j,D in jobs(S):
        cm=exponent_components(tuple(D),len(g));p=polys(g)
        for _ in range(24):
            lo=[R.randrange(1,20) for i in g]
            hi=[a+R.randrange(15) if R.randrange(3) else None for a in lo]
            assert reference(g,j,lo,hi)==rise_penalties(g,j,lo,hi)
            n+=1
        for _ in range(7):
            q=[R.randrange(1,12) for _ in g]
            lo=[q[i]+d for i,d in cm]
            hi=[x if R.randrange(2) else x+8 for x in lo]
            M=p[R.randrange(1,len(g)+1)];X=component_atoms(M,lo,hi,cm)
            v=sum((dyadic(-sum(lo[t] for t in range(len(g)) if m>>t&1)) for m in M),Fraction())
            assert sum((dyadic(t)*k for t,k in X.items()),Fraction())==v
            atom+=1
    # A row contradiction is provable on the inherited box, not from the unbounded root.
    g=((0,0),(1,1),(2,2));D=[((1,0,0),1)];P=[[],['row',0]]
    assert check(g,2,3,P,raw=D,initial_box=((2,0,0),(None,)*3))['row']==1
    try:check(g,2,3,P,raw=D)
    except ValueError:pass
    else:raise ValueError('inherited box test failed')
    print(json.dumps(dict(rise_fraction_controls=n,component_mass_controls=atom,inherited_box_controls=2)))

if __name__=='__main__':main()
