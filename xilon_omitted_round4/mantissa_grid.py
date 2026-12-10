"""Outward-rounded integer mantissa envelope for proof nodes."""
F=40
UNIT=1<<F
LIMIT=16*UNIT

def floorshift(x,k):
    return 0 if k is None or k>F+6 else x>>k
def ceilshift(x,k):
    return int(bool(x)) if k>F+6 else (x+(1<<k)-1)>>k
def logfloor(a,b):
    t=a.bit_length()-b.bit_length()
    return t-int((a<(b<<t)) if t>=0 else ((a<<-t)<b))
def box(g,j,L,H):
    n=len(g);e=lambda v:int(v>=j)+int(v>=n)
    A=[UNIT<<e(v) for v in range(n+1)];B=[UNIT]+[UNIT<<(e(v)+1) for v in range(1,n+1)]
    def impossible():return any(a>b for a,b in zip(A,B)) or any(A[v-1]>=B[v] for v in range(1,n+1))
    for _ in range(2):
        for v in range(1,n+1):A[v]=max(A[v],A[v-1])
        for v in range(n-1,-1,-1):B[v]=min(B[v],B[v+1])
        W=[1]
        for i,(p,q) in enumerate(g):
            v=i+1;x=e(v);y=e(q)-L[i]
            w=min(W[p]+W[q]-(x-min(e(p),y) if max(e(p),y)<x else 0),1<<(v-int(v>=j)))
            if w<=0:return None
            W.append(w)
            A[v]=max(A[v],A[p]+floorshift(A[q],H[i]))
            Z=UNIT<<(x+1);B[v]=min(B[v],B[p]+ceilshift(B[q],L[i]),Z-(Z>>w))
        if impossible():return None
        for i in range(n-1,-1,-1):
            p,q=g[i];v=i+1;l,h=L[i],H[i]
            if p==q:
                if l<=F+6:A[p]=max(A[p],(A[v]<<l)//((1<<l)+1))
                if h is None or h>F+6:B[p]=min(B[p],B[v])
                else:
                    d=(1<<h)+1
                    B[p]=min(B[p],((B[v]<<h)+d-1)//d)
            else:
                A[p]=max(A[p],A[v]-ceilshift(B[q],l))
                B[p]=min(B[p],B[v]-floorshift(A[q],h))
                x=A[v]-B[p];y=B[v]-A[p]
                if y<=0:return None
                if x>0:A[q]=max(A[q],min(LIMIT,x<<min(l,F+6)))
                if h is not None and h<=F+6:B[q]=min(B[q],y<<h)
            if A[p]>B[p] or A[q]>B[q]:return None
        if impossible():return None
    LL=[];HH=[]
    for i,(p,q) in enumerate(g):
        v=i+1;x=A[v]-B[p];y=B[v]-A[p];z=A[v-1]-B[p]
        if y<=0:return None
        b=logfloor(B[q],x) if x>0 else None
        if z>0:
            s=-1-logfloor(z,B[q]);b=s if b is None else min(b,s)
        LL.append(max(0,-logfloor(y,A[q])));HH.append(b)
    return LL,HH

def empty(g,j,L,H):return box(g,j,L,H) is None

def inferred(g,j,L,H,high,i,z,k):
    if k!=0:return False
    V=box(g,j,L,H)
    if V is None:return True
    b=V[high][i]
    return b is not None and (z>=b if high else z<=b)
