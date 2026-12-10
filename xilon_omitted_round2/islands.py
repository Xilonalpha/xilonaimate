"""Canonical shape for isolated trinomial blocks in one binade."""
from collections import defaultdict
from family_heads import domain
from cross_order import dominator
def shape(g,j):
    n=len(g);U=defaultdict(set)
    for k,row in enumerate(g):
        for v in row:U[v].add(k)
    A=[]
    for i in range(n-1):
        if i+1 in (j,n) or i+2 in (j,n):continue
        if g[i]==(i,i) and g[i+1]==(i+1,i) and U[i+1]=={i+1}:A.append(i)
    return A,U
def core(g,j,checker=False):
    n=len(g);A,U=shape(g,j);T={k for i in A for k in (i,i+1)}
    D={row:b for row,b in domain(g,'colored',j) if not any(row[k] for k in T)}
    for k in sorted(T):D[tuple(-int(i==k) for i in range(n))]=-1
    for i in A:
        # Put the smaller factor contribution first.
        D[tuple(int(k==i+1)-int(k==i) for k in range(n))]=0
        # Identical adjacent modules may move across a boundary only when
        # neither internal vertex is read outside the next module.
        if i+2 in A and U[i+2]=={i+2,i+3}:
            D[tuple(int(k==i+2)-int(k==i) for k in range(n))]=0
    return dominator(g,j,list(D.items()),checker)
