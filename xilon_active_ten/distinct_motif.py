"""Use multiplicative uniqueness required by a violating Hamming weight."""
from fractions import Fraction
from itertools import combinations
from functools import lru_cache
from motif import equation,geometry

def split_terms(g,lo,hi):
    geo=geometry(g)
    if geo is None:return
    q,p,k=geo
    if lo[k+1]==hi[k+1]==0:
        _,T=equation(g)
    elif lo[k]==hi[k]==0:
        M=[tuple((v,1) for v in range(q,p) if mask>>(v-q)&1) for mask in range(1<<(p-q))]
        T=[(t,-1) for t in M]+[(t+((k+1,1),),0) for t in M]+[(((k-1,1),(k+1,1)),0)]
    else:return
    E=tuple((*range(q),*range(k+2,len(g))))
    return T,E

def roles(g,L,H):
    _,_,k=geometry(g)
    return (k,(k-1,)) if L[k+1]==H[k+1]==0 else (k+1,(k-1,k+1))

def coefficients(T,lo,hi,pure):
    bins={}
    for A,c in T:
        m=tuple(i for i,_ in A if lo[i]!=hi[i])
        c+=sum(lo[i] for i,_ in A if lo[i]==hi[i])
        bins.setdefault(m,[]).append(c)
    z=[];loose=0
    for A in bins.values():
        shift=max(A)
        if shift-min(A)>2000:loose+=len(A)
        else:z.append(sum(1<<(shift-a) for a in A))
    a=1;carry=1
    for g in pure:
        if g>1100:carry*=2
        else:a*=1+(1<<g)
    return [v*a for v in z],carry,loose*len_subsets(pure)

def len_subsets(pure):
    return 1<<len(pure)

def can_drop(T,E,L,H,threshold):
    F=[L[i] for i in E if L[i]==H[i]]
    K=len(E)-len(F)
    C,f,rem=coefficients(T,L,H,F)
    if (f*sum(v.bit_count() for v in C)+rem)<<K<=threshold:return True,()
    bad=()
    if K:
        bad=tuple(d for d in range(12)
                  if ((f*sum(((v<<d)+v).bit_count() for v in C)+2*rem)<<(K-1))<=threshold)
    return False,bad

def leaf(g,D,L,H,threshold,tag):
    if not isinstance(tag,list) or len(tag)!=1:return False
    g=tuple(map(tuple,g));data=split_terms(g,L,H)
    if data is None:return False
    T,E=data
    cut,forbidden=can_drop(T,E,L,H,threshold)
    if cut:return True
    q,p,k=geometry(g)
    t,X=roles(g,L,H)
    B=[(i,0) for i in (*range(q,p),*E)]+[(t,1)]
    N=len(B);m=len(E)
    if 3*(1<<(N-2))+(1<<m)>threshold:return False
    # The main term is 2*prod(1+2^-b), b=(bridge,prefix,tail,g_y+1).
    # If two entries agree, their product has at most three ones.
    F=[L[i]+off for i,off in B if L[i]==H[i]]
    if len(F)!=len(set(F)):return True
    G=list(F);V=set(F)
    for t in sorted(L[i]+off for i,off in B if L[i]!=H[i]):
        while t in V:t+=1
        V.add(t);G.append(t)
    def prod(xs,lower=False):
        a=Fraction(1)
        for t in xs:
            if lower and t>1100:continue
            a*=1+Fraction(1,1<<min(t,1100))
        return a
    main=prod(G)
    # Bound the small addend separately, using the stronger forbidden set
    # shared by all exterior factors. It is not shared by the bridge.
    F=[L[i] for i in E if L[i]==H[i]];V=set(F)|set(forbidden)
    for t in sorted(L[i] for i in E if L[i]!=H[i]):
        while t in V:t+=1
        V.add(t);F.append(t)
    f=prod(F)
    x=sum(L[i] for i in X)
    for row,b in D:
        if b<=0 and all(c==int(i==k)-int(i==k-1) for i,c in enumerate(row)):
            x=max(x,L[k]-b+sum(L[i] for i in X if i!=k-1))
    if 2*main+f*Fraction(1,1<<min(x,1100))<4:return True

    # A rise in an early prefix of the same distinct binomials consumes
    # enough tokens even after the remaining factors double the deficit.
    # Sort actual positive gaps increasingly: gap at position t is >= t.
    cap=0
    for t in range(1,N+1):
        if (t+1)*(1<<(N-t)) >= (1<<N)+(1<<m)-threshold:cap=t
        else:break
    highs=sorted((H[i]+a if H[i] is not None else None for i,a in B),key=lambda t:(t is None,t))
    if cap and all(t is not None for t in highs[:cap]) and all(L[i]+a>=1 for i,a in B):
        if prod(highs[:cap],lower=True)>=2:return True
    return False
