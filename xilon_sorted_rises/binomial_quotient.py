"""Sorted exact dyadic product audit, independent of uploaded implementation."""
from collections import Counter
import json
from time import monotonic

def explore(s):
    B=1<<s
    all_roots={}
    m=s
    stop=monotonic()+35
    while pow(3,m) >= 1<<(2*m-s):
        d=m-s
        stack=[(1,0,m,1)]
        stats=Counter()
        while stack:
            p,R,q,least=stack.pop()
            stats['nodes']+=1
            if stats['nodes']%1024==0 and monotonic()>stop:
                raise TimeoutError((s,m,stats))
            if p.bit_count()*(1<<q)<=B:
                stats['weight']+=1;continue
            if p>=1<<(R+d+1):
                stats['too_high']+=1;continue
            if not q:
                if p>=1<<(R+d):
                    raise ValueError(('witness candidate',s,m,p,R))
                stats['too_low']+=1;continue
            if p>=1<<(R+d):
                raise ValueError(('unclosed infinite tail',s,m,p,R,q,least))
            def feasible(t):
                return p*pow((1<<t)+1,q)>=1<<(R+d+t*q)
            if feasible(least):
                lo=least; hi=least+1
                while feasible(hi):lo,hi=hi,2*hi
                while hi-lo>1:
                    step=(hi+lo)//2
                    if feasible(step):lo=step
                    else:hi=step
                for a in range(lo,least-1,-1):
                    stack.append((p*((1<<a)+1),R+a,q-1,a))
            stats['branch']+=1
        all_roots[m]=dict(stats)
        m+=1
    return dict(s=s,max_m=m-1,roots=len(all_roots),
                nodes=sum(v['nodes'] for v in all_roots.values()),root_m11=all_roots.get(11))
if __name__=='__main__':
    for s in range(13):
        try:print(json.dumps(explore(s)),flush=True)
        except (ValueError,TimeoutError) as e:
            print(json.dumps({'unresolved':s,'reason':str(e)}),flush=True);break

from functools import lru_cache


@lru_cache(maxsize=1)
def certify_auxiliary():
    """Replay the finite auxiliary covering of every required small-step index."""
    return tuple(explore(s) for s in range(13))


def fast_cap(g,j):
    n=len(g); W=[1]; lev=lambda u:int(u>=j)+int(u>=n)
    pure=[int(a==b==i) for i,(a,b) in enumerate(g)]
    chains=[[]]
    for v,(p,q) in enumerate(g,1):
        toll=1+lev(v-1)-lev(q)+sum(pure[q+1:v]) if v in (j,n) else 0
        w=min(W[p]+W[q]-toll,1<<(v-int(v>=j)))
        A=[(p,1)]+[(r,m+1) for r,m in chains[p]] if p==q else []
        chains.append(A)
        for r,m in A:
            d=max(0,lev(v)-lev(r)-int(r!=0))
            if d>m:return 0
            w=min(w,W[r]*(1<<(m-d)))
        if w<1:return 0
        W.append(w)
    return W[-1]


def checked_cap(g,j):
    """Independent row-order implementation; no solver, exponents, or table supplied."""
    certify_auxiliary()
    n=len(g)
    if not 2<=j<n<=11:raise ValueError('invalid two-rise head')
    J=(j,n)
    # Block t is compulsory-doubling when its immediate retained successor
    # reads both operands from t.
    compulsories={t for t,parents in enumerate(g) if parents==(t,t)}
    W={0:1}
    for v,(p,q) in enumerate(g,1):
        if not 0<=q<=p<v:raise ValueError('invalid chronological parent')
        C=0
        if v in J:
            C=1+sum(q<h<v for h in J)+sum(q<t<v for t in compulsories)
        caps=[W[p]+W[q]-C,2**(v-(j<=v))]
        r=v; m=0
        while r>0 and g[r-1][0]==g[r-1][1]:
            r=g[r-1][0]
            m+=1
            L=sum(r<h<=v for h in J)
            low=max(0,L-(r>0))
            if low>m:return 0
            caps.append(W[r]*2**(m-low))
        W[v]=min(caps)
        if W[v]<=0:return 0
    return W[n]
