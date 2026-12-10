"""Dyadic chronological cut for crossed operand pairs.

Older operation t precedes i. If its major index is at least the
new major index, strict chronology implies
    2**(g_i-g_t) < U_(q_i)/U_(q_t).
The right-hand side is bounded by the phase levels and, on a
pure common arm, by the product of its binomial upper bounds.
"""
from fractions import Fraction

def profile(g,j,domain):
    n=len(g);L=[0]*n
    for c,b in domain:
        I=[i for i,x in enumerate(c) if x]
        if len(I)==1 and c[I[0]]==-1:L[I[0]]=max(L[I[0]],-b)
    E=lambda v:int(v>=j)+int(v>=n)
    D=dict(domain)
    for i,(p,q) in enumerate(g):
        for t,(a,b) in enumerate(g[:i]):
            if a<p:continue
            u=-1 if q<=b else E(q)-E(b)
            r=q;M=Fraction(1)
            while r>b:
                s,z=g[r-1]
                if s!=z:break
                M*=1+Fraction(1,1<<L[r-1]);r=s
            if r==b:
                h=0
                while (1<<h)<M:h+=1
                u=min(u,h-1)
            c=tuple(int(k==i)-int(k==t) for k in range(n))
            D[c]=min(D.get(c,u),u)
    return list(D.items())

def independent(g,j,domain):
    """Derive the same constraints by exact integer numerator products."""
    n=len(g);Z={c:b for c,b in domain}
    for t,(a,b) in enumerate(g):
        for i in range(t+1,n):
            p,q=g[i]
            if p>a:continue
            # At equal/earlier minor index Q<=1. Otherwise the
            # upper phase endpoint is open, so the floor is E(q)-E(b).
            phases=sum(b<e<=q for e in (j,n))
            u=-1 if q<=b else phases
            top=base=1;s=q
            while s>b and g[s-1][0]==g[s-1][1]:
                c=tuple(-int(x==s-1) for x in range(n))
                d=1<<max(0,-Z.get(c,0))
                top*=d+1;base*=d
                s=g[s-1][0]
            if s==b:
                h=0
                while top>base:
                    base*=2;h+=1
                u=min(u,h-1)
            c=tuple((1 if x==i else -1 if x==t else 0) for x in range(n))
            Z[c]=min(Z.get(c,u),u)
    return Z

def dominator(g,j,domain,checker=False):
    """Refine the crossed rule beyond pure bridges using stopped DAGs."""
    n=len(g)
    D=dict(domain)
    E=lambda v:int(v>=j)+int(v>=n)
    L=[max(0,-D.get(tuple(-int(i==k) for i in range(n)),0)) for k in range(n)]
    # Mathematical source data are the pre-symmetry-filtered mandatory
    # lower bounds of the admitted domain, not numerical solver outputs.
    if not checker:
        P=[]
        for r in range(n):
            Q=[None]*r+[Fraction(1)]
            for a,b in g[r:]:
                Q.append(None if Q[a] is None or Q[b] is None else Q[a]+Q[b]/(1<<L[len(Q)-1]))
            P.append(Q)
        def upper(r,v):return P[r][v]
    else:
        def upper(r,v):
            def stop(u):
                if u==r:return (0,)
                if u<r:return None
                a,b=g[u-1];A,B=stop(a),stop(b)
                return None if A is None or B is None else A+tuple(x+L[u-1] for x in B)
            C=stop(v)
            if C is None:return
            h=max(C)
            return Fraction(sum(1<<(h-x) for x in C),1<<h)
    for i,(p,q) in enumerate(g):
        for t,(a,b) in enumerate(g[:i]):
            if a<p:continue
            u=-1 if q<=b else E(q)-E(b)
            if q>=b:
                U=upper(b,q)
                if U is not None:
                    h=0
                    while U>(1<<h):h+=1
                    u=min(u,h-1)
            c=tuple(int(k==i)-int(k==t) for k in range(n))
            D[c]=min(D.get(c,u),u)
    return list(D.items())
