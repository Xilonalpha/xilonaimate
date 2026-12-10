"""Conservative bidirectional mantissa propagation for physical copy boxes."""
from fractions import Fraction as F
import screen3 as prev
from copy_windows import fixedpoint
from copy_live import edges,path

def backlinks(g,j,checker=False,strict=False):
    n=len(g);D=dict(fixedpoint(g,j,checker))
    e=lambda v:int(v>=j)+int(v>=n)
    lo=[0]*n;hi=[None]*n
    A=[F(1)]+[F(1<<e(v)) for v in range(1,n+1)]
    B=[F(1)]+[F(1<<(e(v)+1)) for v in range(1,n+1)]
    def cut(i,a,b):
        for c,r in ((-1,-a),(1,b)):
            if r is not None:
                key=tuple(c*int(k==i) for k in range(n));D[key]=min(D.get(key,r),r)
    def fail():
        cut(0,0,-1);return list(D.items())
    def logfloor(z):
        i=z.numerator.bit_length()-z.denominator.bit_length()
        if checker:
            A=z.numerator;B=z.denominator
            below=(A<(B<<i)) if i>=0 else ((A<<-i)<B)
        else:below=z<(F(1<<i) if i>=0 else F(1,1<<-i))
        return i-int(below)
    for it in range(5):
        for row,b in list(D.items()):
            terms=[(i,c) for i,c in enumerate(row) if c]
            if not terms:
                if b<0:return fail()
                continue
            for i,c in terms:
                q=0
                for t,k in terms:
                    if t==i:continue
                    a=lo[t] if k>0 else hi[t]
                    if a is None:break
                    q+=a*k
                else:
                    if c>0:
                        v=(b-q)//c;hi[i]=v if hi[i] is None else min(hi[i],v)
                    else:lo[i]=max(lo[i],-((b-q)//-c))
        if any(b is not None and b<a for a,b in zip(lo,hi)):return fail()
        # The normalized values increase in chronological order.
        for v in range(1,n+1):A[v]=max(A[v],A[v-1])
        for v in range(n-1,-1,-1):B[v]=min(B[v],B[v+1])
        W=[1]
        for i,(p,q) in enumerate(g):
            v=i+1;x=e(v);a=lo[i];b=hi[i]
            low=F(0) if b is None or b>4096 else F(1,1<<b)
            high=F(1,1<<min(a,4096))
            y=min(e(p),e(q)-a)
            toll=x-y if max(e(p),e(q)-a)<x else 0
            w=min(W[p]+W[q]-toll,1<<(v-int(v>=j)))
            if w<=0:return fail()
            A[v]=max(A[v],A[p]+low*A[q]);B[v]=min(B[v],B[p]+high*B[q],F(1<<(x+1))-F(1<<(x+1),1<<w))
            W.append(w)
        if any(a>b for a,b in zip(A,B)):return fail()
        # Reverse constraints are necessary even with shared unknowns.
        for i in range(n-1,-1,-1):
            p,q=g[i];v=i+1;a=lo[i];b=hi[i]
            r=F(0) if b is None or b>4096 else F(1,1<<b)
            s=F(1,1<<min(a,4096))
            if p==q:
                A[p]=max(A[p],A[v]/(1+s));B[p]=min(B[p],B[v]/(1+r))
            else:
                A[p]=max(A[p],A[v]-s*B[q]);B[p]=min(B[p],B[v]-r*A[q])
                A[q]=max(A[q],(A[v]-B[p])/s)
                if r:B[q]=min(B[q],(B[v]-A[p])/r)
        if any(a>b for a,b in zip(A,B)):return fail()
        if strict and any(A[v-1]>=B[v] for v in range(1,n+1)):return fail()
        for i,(p,q) in enumerate(g):
            v=i+1;x=A[v]-B[p];y=B[v]-A[p]
            if y<=0:return fail()
            cut(i,max(0,-logfloor(y/A[q])),logfloor(B[q]/x) if x>0 else None)
            if strict and A[v-1]>B[p]:
                z=A[v-1]-B[p]
                cut(i,0,-1-logfloor(z/B[q]))
        if it in (1,3):
            # All-pairs conservative physical-copy paths in the current box.
            S=edges(g,lo,hi)
            for i,(p,q) in enumerate(g):
                Q=path(S,n+1,q);R=path(S,n+1,i+1)
                if Q is None or R is None:return fail()
                cut(i,max(0,-R[q+1]) if R[q+1] is not None else 0,Q[i+1])
    return list(D.items())
