"""Descending terminal factors and exhaustive earlier-rise prefix labels."""
from backwards import backlinks

def pure_start(g):
    a=len(g)
    while a and g[a-1]==(a-1,a-1):a-=1
    return a

def label_options(g,j,a):
    n=len(g)
    if type(a) is not int or not pure_start(g)<=a<=n-2:raise ValueError('bad terminal ordering window')
    if not 2<=j<n:raise ValueError('bad initial rise')
    if j<=a:return [(g[:r],j) for r in range(a+1,n+1)]
    return [(g[:r],k) for r in range(max(a+2,3),n+1)
            for k in range(max(a+1,2),min(j,r-1)+1)]

def independent(g,j,a):
    n=len(g)
    if type(a) is not int or not 0<=a<n-1 or not 2<=j<n or any(g[u]!=(u,u) for u in range(a,n)):
        raise ValueError('invalid terminal geometry')
    # Reconstruct the changed first/second comparisons from phase counts.
    K=[]
    for r in range(3,n+1):
        for k in range(2,r):
            if r<=a or k>j:continue
            if j<=a and k!=j:continue
            if j>a and k<=a:continue
            K.append((g[:r],k))
    return K

def domain(g,j,a,checker=False):
    n=len(g)
    if type(a) is not int or not 0<=a<n or any(g[u]!=(u,u) for u in range(a,n)):
        raise ValueError('bad descending conditional domain')
    D=dict(backlinks(g,j,checker,True))
    # Choosing the largest factors first means g_i <= g_(i+1).
    for k in range(a,n-1):
        if checker:
            v=[0]*n;v[k]=1;v[k+1]=-1;t=tuple(v)
        else:t=tuple(int(i==k)-int(i==k+1) for i in range(n))
        D[t]=min(D.get(t,0),0)
    return list(D.items())
