"""Interchange adjacent single-input modules inside a single binade."""
def swap(g,j,a,b,c,check=False):
    if any(type(x) is not int for x in (a,b,c)) or not 0<=a<b<c<len(g) or a<j<=c:return
    if check:
        if any(u<a for r in g[a:b] for u in r):return
        if any(u<b for r in g[b:c] for u in r):return
        if any(a<=u<c for r in g[c:] for u in r):return
    else:
        if min(q for _,q in g[a:b])<a or min(q for _,q in g[b:c])<b:return
        if any(a<=p<c or a<=q<c for p,q in g[c:]):return
    v=c-b;u=b-a
    Q=tuple((p-u,q-u) for p,q in g[b:c])
    P=tuple((p+v,q+v) for p,q in g[a:b])
    return g[:a]+Q+P+g[c:]

def neighbors(g,j,max_len=4):
    n=len(g)
    for a in range(n-1):
        for b in range(a+1,min(n-1,a+max_len)+1):
            if min(q for _,q in g[a:b])<a:break
            for c in range(b+1,min(n-1,b+max_len)+1):
                if a<j<=c or min(q for _,q in g[b:c])<b:break
                s=swap(g,j,a,b,c)
                if s is not None and s!=g:yield s,(a,b,c)

def check_path(g,j,path):
    for p in path:
        if not isinstance(p,list) or len(p)!=3:raise ValueError('bad scalar module geometry')
        S=swap(g,j,*p,check=True)
        if S is None or S==g:raise ValueError('illegal scalar module exchange')
        g=S
    return g
