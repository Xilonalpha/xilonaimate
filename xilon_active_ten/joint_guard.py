"""Nonnegative combinations of strictly positive chronology/phase guards."""
from collections import Counter
from fractions import Fraction
from itertools import product
from functools import lru_cache
from corners import terms,upper_nonpositive

@lru_cache(maxsize=256)
def conditions(g,j):
    rows=[terms(g,j,'phase',i) for i in range(4)]
    rows.extend(terms(g,j,'chron',i) for i in range(len(g)) if g[i][0]!=i)
    return tuple(rows)

def combined(rows,indices,weights):
    C=Counter()
    for i,w in zip(indices,weights):
        for a,b in rows[i]:C[a]+=w*b
    return tuple((a,b) for a,b in C.items() if b)

def leaf(g,j,lo,hi,tag):
    if not isinstance(tag,list) or len(tag)!=3:return False
    _,indices,weights=tag
    if not isinstance(indices,list) or not isinstance(weights,list) or not 1<=len(indices)==len(weights)<=8:return False
    R=conditions(tuple(map(tuple,g)),j)
    if any(type(i) is not int or not 0<=i<len(R) or R[i] is None for i in indices):return False
    if any(type(w) is not int or not 1<=w<=100000 for w in weights):return False
    return upper_nonpositive(combined(R,indices,weights),lo,hi)

def propose(g,j,lo,hi):
    R=conditions(tuple(map(tuple,g)),j)
    good=[i for i,t in enumerate(R) if t]
    if len(good)<2:return None
    axes=sorted({i for k in good for a,_ in R[k] for i in a})
    if len(axes)>9:return None
    grid=[tuple(dict.fromkeys((min(lo[i],1100),None if hi[i] is None or hi[i]>1100 else hi[i]))) for i in axes]
    X=[]
    for pts in product(*grid):
        p=dict(zip(axes,pts))
        X.append([sum((Fraction(b,1<<sum(p[i] for i in a)) for a,b in R[k] if all(p[i] is not None for i in a)),Fraction(0)) for k in good])
    # Exact feasibility of a two-condition convex combination. Endpoints
    # are rational, so no numerical LP decision is part of the proof.
    for j1 in range(len(good)):
        for j2 in range(j1+1,len(good)):
            L=Fraction(0);H=Fraction(1)
            for x in X:
                A=x[j1]-x[j2];B=-x[j2]
                if A>0:H=min(H,B/A)
                elif A<0:L=max(L,B/A)
                elif B<0:break
                if L>H:break
            else:
                M=(L+H)/2
                if 0<M<1 and max(M.numerator,M.denominator-M.numerator)<=100000:
                    t=['joint-corners',[good[j1],good[j2]],[M.numerator,M.denominator-M.numerator]]
                    if leaf(g,j,lo,hi,t):return t
