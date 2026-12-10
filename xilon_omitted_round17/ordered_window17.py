"""Oriented canonical form for a pure run crossing the first rise."""
from backwards import backlinks

def support(g,a,c):
    return (type(a) is int and type(c) is int and 0<=a<c-1<len(g)
            and all(g[i]==(i,i) for i in range(a,c))
            and all(not any(a<=v<c for v in x) for x in g[c:]))

def placements(g,j,s,reverse=False):
    if not isinstance(s,list) or len(s)!=3 or type(s[2]) is not int or s[2] not in (-1,1):
        raise ValueError('bad sort witness')
    a,c,sign=s;n=len(g)
    if not support(g,a,c) or not a<j<=c or (sign<0 and c==n):
        raise ValueError('unsafe sort interval')
    # +1: normalized factors ascending leaves each within-block prefix
    # no greater; -1: descending leaves each no smaller.
    return list(range(j,min(c,n-1)+1) if sign>0 else range(max(a+1,2),j+1))

def domain(g,j,witness,checker=False):
    a,c,sign=witness
    if not support(g,a,c) or not a<j<=c or (sign<0 and c==len(g)):
        raise ValueError('unsafe sorted-cell domain')
    D=dict(backlinks(g,j,checker,True));n=len(g)
    for k in range(a,c-1):
        if checker:
            v=[0]*n;v[k]=-sign;v[k+1]=sign;v=tuple(v)
        else:v=tuple(sign*(int(x==k+1)-int(x==k)) for x in range(n))
        D[v]=min(D.get(v,0),0)
    return list(D.items())

def plans(g,j):
    n=len(g)
    for a in range(j-1,-1,-1):
        if g[a]!=(a,a):break
        for c in range(max(a+2,j),n+1):
            if any(g[i]!=(i,i) for i in range(a,c)):break
            if not support(g,a,c):continue
            yield [a,c,1]
            if c<n:yield [a,c,-1]
