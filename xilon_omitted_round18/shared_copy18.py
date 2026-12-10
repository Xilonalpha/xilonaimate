"""Sort latest-major translations that share one older minor source."""
from backwards import backlinks
from early_terminal18 import pure_start
from terminal import domain as pure_domain

def geometry(g,w):
    if not isinstance(w,list) or len(w)!=2 or any(type(x) is not int for x in w):return False
    a,c=w;n=len(g)
    if not 1<=a<c-1<n:return False
    q=g[a][1]
    return (q<a and all(g[t]==(t,q) for t in range(a,c)) and
            not any(a<v<c for row in g[c:] for v in row))

def targets(g,j,w):
    if not geometry(g,w):raise ValueError('invalid common-minor run')
    a,c=w;n=len(g)
    J=range(max(2,a+1),j+1) if a<j<=c else (j,)
    R=range(a+1,n+1) if c==n else (n,)
    return [(g[:r],k) for r in R if r>=3 for k in J if k<r]

def options(g):
    n=len(g)
    for a in range(1,n-1):
        q=g[a][1]
        if q>=a:continue
        for c in range(a+2,n+1):
            if any(g[t]!=(t,q) for t in range(a,c)):break
            w=[a,c]
            if geometry(g,w):yield w

def domain(g,j,w,mixed=False,checker=False):
    a,c=w
    if not 1<=a<c<=len(g):raise ValueError('bad shared-minor prefix')
    if c-a>1 and not geometry(g,w):raise ValueError('bad shared-minor cell')
    n=len(g)
    if mixed:
        t=pure_start(g)
        if c>t or j>t or n-t<2:raise ValueError('overlapping or rising terminal sort')
        D=dict(pure_domain(g,j,checker,False))
    else:D=dict(backlinks(g,j,checker,True))
    for k in range(a,c-1):
        if checker:
            v=[0]*n;v[k]=1;v[k+1]=-1;t=tuple(v)
        else:t=tuple(int(i==k)-int(i==k+1) for i in range(n))
        D[t]=min(D.get(t,0),0)
    return list(D.items())
