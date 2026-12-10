"""One exact collision in a factored two-arm motif at zero join gap."""
from functools import lru_cache

@lru_cache(maxsize=256)
def geometry(g):
    n=len(g)
    for k in range(1,n-1):
        p,q=g[k-1]
        if not (p==k-1 and 0<=q<p and g[k]==(p,p) and g[k+1]==(k+1,k)):continue
        if any(g[t]!=(t,t) for t in range(q,p)):continue
        if any(g[t]!=(t,t) for t in (*range(q),*range(k+2,n))):continue
        return q,p,k
    return None

def equation(g):
    m=geometry(tuple(map(tuple,g)))
    if m is None:return
    q,p,k=m;n=len(g)
    # Exponents relative to a common factor. The coefficient 2 has
    # already been carried: 2P + yP + x with x=2^-g_(k-1), y=2^-g_k.
    T=[tuple((v,1) for v in range(q,p) if mask>>(v-q)&1) for mask in range(1<<(p-q))]
    terms=[(t,-1) for t in T]+[(t+((k,1),),0) for t in T]+[(((k-1,1),),0)]
    return k,terms

def leaf(g,D,L,H,tag,threshold):
    if not isinstance(tag,list) or len(tag)!=3:return False
    _,a,b=tag
    z=equation(g)
    if z is None:return False
    k,T=z
    if not L[k+1]==H[k+1]==0:return False
    if any(type(x) is not int or not 0<=x<len(T) for x in (a,b)) or a==b:return False
    n=len(g)
    A,c=T[a];B,d=T[b]
    x=[0]*n
    for v,z in A:x[v]+=z
    for v,z in B:x[v]-=z
    c=d-c
    lo=hi=0;bad=False
    for v,s in enumerate(x):
        if not s:continue
        if H[v] is None:bad=True;break
        lo+=s*(L[v] if s>0 else H[v]);hi+=s*(H[v] if s>0 else L[v])
    equal=not bad and lo==hi==c
    row=tuple(x);neg=tuple(-v for v in row)
    equal |= (row,c) in D and (neg,-c) in D
    if not equal:return False
    q,p,k=geometry(tuple(map(tuple,g)))
    pure_outside=q+n-(k+2)
    return (len(T)-1)*(1<<pure_outside)<=threshold

def anchor(g):
    z=equation(g)
    if z is None:return
    k,T=z
    return k,(len(T)-1)//2,len(T)-1
