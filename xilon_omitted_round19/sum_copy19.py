"""Exact affine projections from physical literal-doubling windows."""
from backwards import backlinks

def project(g,j,checker=False,equality=(),order=(),base=None,fixed_zero=()):
    n=len(g);D=dict(backlinks(g,j,checker,True) if base is None else base)
    zero={t for i,(p,q) in enumerate(g) for t in range(p+1,i+1)}
    zero.update(fixed_zero)
    pure={t for t,row in enumerate(g) if row==(t,t)}
    E=set(equality)
    if not E<=pure:raise ValueError('bad copy equality')
    def row(adds,subs=()):
        V=[0]*n
        for t in adds:V[t]+=1
        for t in subs:V[t]-=1
        return tuple(V)
    def put(v,b):
        if any(v) or b<0:D[v]=min(D.get(v,b),b)
    if pure&zero:
        put(row([0]),-1);return list(D.items())
    if not checker:
        Z=sum(1<<t for t in zero);M=sum(1<<t for t in pure);k=sum(1<<t for t in E)
        B=[((1<<(i+1))-(1<<q))&~Z for i,(p,q) in enumerate(g)]
        A=[B[i]&~(1<<q) for i,(p,q) in enumerate(g)]
        A0=[x&~k for x in A];B0=[x&~k for x in B]
        def members(x):return [i for i in range(n) if x>>i&1]
        Q=[members(t&k) for t in A];U=[members(t&k) for t in B]
        for i in range(n):
            put(row(Q[i]+members(A0[i]&M),[i]),0)
            if B0[i]==0:put(row([i],U[i]),0)
            for s in range(n):
                if B0[s]&~A0[i]:continue
                put(row([s]+Q[i]+members(A0[i]&~B0[s]&M),[i]+U[s]),0)
    else:
        A=[set(range(q+1,i+1))-zero for i,(p,q) in enumerate(g)]
        B=[set(range(q,i+1))-zero for i,(p,q) in enumerate(g)]
        for t in range(n):
            L=A[t]-E
            put(row(A[t]&pure,[t]),0)
            for s in range(n):
                H=B[s]-E
                if not H:put(row([s],B[s]&E),0)
                if H<=L:
                    put(row([s]+list(A[t]&E)+list((L-H)&pure),[t]+list(B[s]&E)),0)
    for a,c in order:
        for i in range(a,c-1):put(row([i+1],[i]),0)
    return list(D.items())
