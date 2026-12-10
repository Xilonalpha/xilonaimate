"""Finite exact optimization of a continuous-phase upper bound on the motif."""
from fractions import Fraction
from itertools import product
from distinct_motif import split_terms,can_drop,roles
from motif import geometry

def leaf(g,D,L,H,T,tag):
    g=tuple(map(tuple,g));data=split_terms(g,L,H)
    if data is None or tag!=['distinct-coupled']:return False
    terms,E=data
    q,p,k=geometry(g);t,X=roles(g,L,H);B=[(i,0) for i in range(q,p)]+[(t,1)]
    m=len(E);n=m+len(B)
    if n<2 or 3*(1<<(n-2))+(1<<m)>T:return False
    cut,forbidden=can_drop(terms,E,L,H,T)
    if cut:return True
    F0=[L[i] for i in E if L[i]==H[i]]
    if len(F0)!=len(set(F0)):return True
    Y=[L[i] for i in E if L[i]!=H[i]]
    # If a maximizer places any internal binomial at least n places
    # above its lower endpoint, one of the first n values is unused.
    # Sliding that exponent down only increases the objective.
    ranges=[]
    for i,a in B:
        r=L[i]+a;h=r+n-1 if H[i] is None else min(r+n-1,H[i]+a)
        ranges.append(range(r,h+1))
    if n**len(B)>5000:return False
    diff=None
    for row,b in D:
        if all(c==int(i==k)-int(i==k-1) for i,c in enumerate(row)):
            diff=b if diff is None else min(b,diff)
    def mul(S):
        Q=Fraction(1)
        for t in S:Q*=1+Fraction(1,1<<min(t,1100))
        return Q
    for S in product(*ranges):
        U=set(S)|set(F0)
        if len(U)!=len(S)+len(F0):continue
        F=list(F0);U.update(forbidden)
        for l in sorted(Y):
            while l in U:l+=1
            F.append(l);U.add(l)
        x=L[k-1]
        if diff is not None:x=max(x,(S[-1]-1 if t==k else L[k])-diff)
        if len(X)==2:x+=S[-1]-1
        if mul(F)*(2*mul(S)+Fraction(1,1<<min(x,1100)))>=4:return False
    return True
