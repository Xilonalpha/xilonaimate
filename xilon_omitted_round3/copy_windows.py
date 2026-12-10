"""Necessary projected constraints from physical doubling-copy windows."""
from family_heads import domain
from cross_order import dominator

def projected(g,j,checker=False):
    n=len(g)
    D=dict(domain(g,'colored',j))
    if not checker:
        zero=0
        for i,(p,q) in enumerate(g):
            if p<i:zero|=((1<<(i+1))-1)^((1<<(p+1))-1)
        must=sum(1<<i for i,row in enumerate(g) if row==(i,i))
        A=[];B=[]
        for i,(p,q) in enumerate(g):
            upper=((1<<(i+1))-1)^((1<<q)-1)
            B.append(upper&~zero);A.append(B[-1]&~(1<<q))
        def subset(a,b):return not (a&~b)
        def toll(a,b):return (a&~b&must).bit_count()
        none=0
    else:
        zero={v for i,(p,q) in enumerate(g) for v in range(p+1,i+1)}
        must={i for i,(p,q) in enumerate(g) if p==q==i}
        A=[set(range(q+1,i+1))-zero for i,(p,q) in enumerate(g)]
        B=[set(range(q,i+1))-zero for i,(p,q) in enumerate(g)]
        def subset(a,b):return a<=b
        def toll(a,b):return len((a-b)&must)
        none=set()
    for i in range(n):
        if B[i]==none:D[tuple(int(k==i) for k in range(n))]=0
        for t in range(n):
            if i==t or not subset(B[t],A[i]):continue
            u=-toll(A[i],B[t])
            c=tuple(int(k==t)-int(k==i) for k in range(n))
            D[c]=min(D.get(c,u),u)
    return dominator(g,j,list(D.items()),checker)

from functools import lru_cache

@lru_cache(maxsize=35000)
def short_cycles(g,checker=False):
    """Project cycles with at most three minor-window edges."""
    n=len(g);zero={v for i,(p,q) in enumerate(g) for v in range(p+1,i+1)}
    must={i for i,row in enumerate(g) if row==(i,i)}
    if must&zero:return ()
    E=[(q,i,i,1) for i,(p,q) in enumerate(g)]
    E.extend((i,q-1,i,-1) for i,(p,q) in enumerate(g))
    if not checker:
        pos={-1:0};H=[0]
        for i in range(n):
            pos[i]=len(H)-1
            if i not in zero:
                H.append(H[-1]+int(i in must));pos[i]+=1
        def bridge(a,b):
            a=pos[a];b=pos[b]
            return H[b]-H[a] if b<=a else None
    else:
        def bridge(a,b):
            if a<b and any(k not in zero for k in range(a+1,b+1)):return None
            return -len(must.intersection(range(b+1,a+1)))
    N=len(E);G=[[] for _ in E];B={}
    for i,(_,a,_,_) in enumerate(E):
        for j,(b,_,_,_) in enumerate(E):
            d=bridge(a,b)
            if d is not None:G[i].append(j);B[i,j]=d
    D={}
    def add(P,rhs):
        row=[0]*n
        for i in P:
            _,_,k,sign=E[i];row[k]-=sign
        if not any(row):return
        c=tuple(row);D[c]=min(D.get(c,rhs),rhs)
    if not checker:
        for i in range(N):
            for j in G[i]:
                if j<=i:continue
                for k in G[j]:
                    if k<=i or k==j:continue
                    if (k,i) in B:add((i,j,k),B[i,j]+B[j,k]+B[k,i])
    else:
        from itertools import combinations
        for i,j,k in combinations(range(N),3):
            for a,b in ((j,k),(k,j)):
                if (i,a) in B and (a,b) in B and (b,i) in B:
                    add((i,a,b),B[i,a]+B[a,b]+B[b,i])
    return tuple(sorted(D.items()))

def cyclic(g,j,checker=False):
    D=dict(projected(g,j,checker))
    for c,u in short_cycles(g,checker):D[c]=min(D.get(c,u),u)
    return list(D.items())

def phase_caps(g,j,checker=False):
    """Finite exact upper gap cuts from phase minima and sparse mantissas."""
    from fractions import Fraction
    n=len(g);D=dict(cyclic(g,j,checker))
    E=lambda v:int(v>=j)+int(v>=n)
    L=[max(0,-D.get(tuple(-int(i==k) for i in range(n)),0)) for k in range(n)]
    def cut(v,a,b,ap,bp):
        A,h=ap; B,k=bp
        if not A or not B:return 0,Fraction(0)
        lower=Fraction(1<<E(v))
        if h<lower:
            x=lower-h
            if checker:
                e=0
                while x<(Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)):e-=1
                while x>= (Fraction(1<<(e+1)) if e+1>=0 else Fraction(1,1<<(-e-1))):e+=1
            else:
                e=x.numerator.bit_length()-x.denominator.bit_length()
                if x < (Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)):e-=1
            c=tuple(int(i==v-1) for i in range(n))
            D[c]=min(D.get(c,E(b)-e),E(b)-e)
        g0=L[v-1];y=min(E(a),E(b)-g0)
        must=E(v)-y if max(E(a),E(b)-g0)<E(v) else 0
        W=min(A+B-must,1<<(v-int(v>=j)))
        if W<=0:return 0,Fraction(0)
        sparse=Fraction(1<<(E(v)+1))-Fraction(1<<(E(v)+1),1<<W)
        U=min(sparse,h+k/(1<<g0))
        return (W,U) if U>=lower else (0,Fraction(0))
    if checker:
        @lru_cache(maxsize=n+1)
        def state(v):
            if v==0:return 1,Fraction(1)
            a,b=g[v-1];return cut(v,a,b,state(a),state(b))
        A=[state(v) for v in range(n+1)]
    else:
        A=[(1,Fraction(1))]
        for v,(a,b) in enumerate(g,1):A.append(cut(v,a,b,A[a],A[b]))
    if any(w==0 for w,_ in A):
        D[(1,)+(0,)*(n-1)]=-1
    return list(D.items())

def fixedpoint(g,j,checker=False):
    """Three rounds of certified box and phase-mantissa propagation."""
    from fractions import Fraction
    n=len(g);D=dict(phase_caps(g,j,checker))
    E=lambda v:int(v>=j)+int(v>=n)
    L=[0]*n;H=[None]*n
    def add(i,sign,k):
        c=tuple(sign*int(a==i) for a in range(n));D[c]=min(k,D.get(c,k))
    def fail():
        add(0,1,-1);return list(D.items())
    def logfloor(z):
        i=z.numerator.bit_length()-z.denominator.bit_length()
        if checker:
            A=z.numerator;B=z.denominator
            below=(A<(B<<i)) if i>=0 else ((A<<-i)<B)
        else:below=z<(Fraction(1<<i) if i>=0 else Fraction(1,1<<-i))
        return i-int(below)
    def logceil(z):return -logfloor(1/z)
    for _ in range(3):
        q=list(D.items())
        for row,b in q:
            terms=[(i,c) for i,c in enumerate(row) if c]
            if not terms:
                if b<0:return fail()
                continue
            for i,c in terms:
                low=0
                for t,k in terms:
                    if t==i:continue
                    a=L[t] if k>0 else H[t]
                    if a is None:break
                    low+=a*k
                else:
                    if c>0:
                        v=(b-low)//c
                        H[i]=v if H[i] is None else min(H[i],v)
                    else:
                        v=-((b-low)//-c)
                        L[i]=max(L[i],v)
        if any(h is not None and h<l for l,h in zip(L,H)):return fail()
        A=[Fraction(1)];B=[Fraction(1)];W=[1]
        for i,(p,q) in enumerate(g):
            v=i+1;x=E(v);g0=L[i]
            lo=A[p]+(A[q]/(1<<H[i]) if H[i] is not None and H[i]<=8192 else 0)
            lo=max(lo,Fraction(1<<x))
            hi=B[p]+B[q]/(1<<min(g0,8192))
            y=min(E(p),E(q)-g0)
            toll=x-y if max(E(p),E(q)-g0)<x else 0
            w=min(W[p]+W[q]-toll,1<<(v-int(v>=j)))
            if w<=0:return fail()
            sparse=Fraction(1<<(x+1))-Fraction(1<<(x+1),1<<w)
            hi=min(hi,sparse)
            if lo>hi:return fail()
            A.append(lo);B.append(hi);W.append(w)
        for i,(p,q) in enumerate(g):
            v=i+1;x=A[v]-B[p];y=B[v]-A[p]
            if y<=0:return fail()
            if x>0:add(i,1,logfloor(B[q]/x))
            add(i,-1,-max(0,logceil(A[q]/y)))
    return list(D.items())
