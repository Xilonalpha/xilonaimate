"""Certified cumulative carry lower bounds over disjoint binary windows."""
from functools import lru_cache


@lru_cache(maxsize=131072)
def min_popcount(lo,hi):
    if type(lo) is not int or type(hi) is not int or not 0<=lo<=hi:
        raise ValueError('bad unsigned integer interval')
    w=lo.bit_count()
    if not w:return 0
    # In each first-different-bit prefix class, the all-zero suffix
    # is both smallest and minimum weight.
    for i in range(hi.bit_length()):
        if lo>>i&1:continue
        x=(lo>>(i+1)<<(i+1))|(1<<i)
        if x<=hi:
            w=min(w,x.bit_count())
            if not w:break
    return w


def residual_min(lo,hi,width):
    if width<=0 or not 0<=lo<=hi:
        raise ValueError('bad quotient interval')
    A,a=divmod(lo,1<<width);B,b=divmod(hi,1<<width)
    return 0 if A!=B else min_popcount(a,b)


def schedule(x,y,base,top,forbidden):
    """Select a maximum-weight disjoint family among all tested windows.

    x,y bound floor(operand/2**base), not masked operands. The forbidden
    interval consists of *outgoing columns already counted*.
    """
    if any(not (0<=a<=b) for a,b in (x,y)) or base>top:
        raise ValueError('bad window data')
    ranges=[(base,top+1)]
    if forbidden is not None:
        a,b=forbidden
        if a>b:raise ValueError('bad forbidden columns')
        ranges=[(base,min(a,top+1)),(max(b+1,base),top+1)]
    result=0; proof=[]
    for a,b in ranges:
        if b<=a:continue
        d=[0]*(b-a+1); back=[None]*(b-a+1)
        for t in range(a+1,b+1):
            d[t-a]=d[t-a-1]
            for s in range(a,t):
                k=s-base; w=t-s
                ax=residual_min(x[0]>>k,x[1]>>k,w)
                by=residual_min(y[0]>>k,y[1]>>k,w)
                v=max(0,ax+by-w)
                if v and d[s-a]+v>d[t-a]:
                    d[t-a]=d[s-a]+v
                    back[t-a]=(s,t-1,ax,by,v)
        result+=d[-1]
        t=b
        while t>a:
            z=back[t-a]
            if z is None:t-=1
            else:
                proof.append(z)
                t=z[0]
    return result,sorted(proof)


def quots(graph,coords,H,upper):
    d=sum(g for g in coords if g is not None)
    if d<=4096:
        v=[1<<d]
        for (p,q),g in zip(graph,coords):
            v.append(v[p]+(0 if g is None else v[q]>>g))
        z=d+H
        return [u>>z if z>=0 else u<<-z for u in v]
    # Optional bounded-memory enclosure: flooring a sum can lose
    # at most one unit relative to the sum of the two integer floors.
    v=[1<<-H]
    for (p,q),g in zip(graph,coords):
        v.append(v[p]+(0 if g is None else v[q]>>g)+int(upper and g is not None))
    return v


def phase_levels(n,j):
    return [int(i>=j)+int(i==n) for i in range(n+1)]


def interval_data(graph,j,lo,hi,H):
    n=len(graph); level=phase_levels(n,j)
    L=quots(graph,hi,H,False)
    U=quots(graph,lo,H,True)
    out=[]
    for i in range(n+1):
        a,b=level[i]-H,level[i]+1-H
        out.append((max(L[i],1<<a),min(U[i],(1<<b)-1)))
    return out,level


def evaluate(graph,j,lo,hi,prior_weights,H=-16,*,details=False,with_windows=True,operand_ranges=None):
    """Return a certified weight cap, and optionally the actual window cuts.

    The domain is a realizable motif with two prescribed normalized rises
    j and n, and chronological normalization U_(i+1)=U_p+2^-g_i U_q.
    Uses only previous certified upper weights, never a conjectural bound.
    """
    if H>0:raise ValueError('choose a nonpositive scanned position')
    n=len(graph)
    val,lvl=interval_data(graph,j,lo,hi,H)
    got=[]
    if any(a>b for a,b in val):return 0,got
    w=[1]
    for i,(p,q) in enumerate(graph):
        x1,x2=val[p]
        y1=0 if hi[i] is None else val[q][0]>>hi[i]
        y2=val[q][1]>>lo[i]
        if operand_ranges is not None:
            (p1,p2),(q1,q2)=operand_ranges[i]
            x1,x2=max(x1,p1),min(x2,p2)
            y1,y2=max(y1,q1),min(y2,q2)
        sl,su=val[i+1]
        # At most one carry enters the scanned quotient from below.
        for _ in range(2):
            x1,x2=max(x1,sl-y2-1),min(x2,su-y1)
            y1,y2=max(y1,sl-x2-1),min(y2,su-x1)
        if x1>x2 or y1>y2:return 0,got
        f=None
        rise=i+1 in (j,n)
        if rise:
            m=min(lvl[p],lvl[q]-lo[i])
            f=(m,lvl[i])
        elif lo[i]==hi[i] and lvl[p]==lvl[q]-lo[i]:
            f=(lvl[p],lvl[p])
        base_loss=0 if f is None else f[1]-f[0]+1
        candidate=w[p]+w[q]-base_loss
        if candidate<=0:return 0,got
        # Both intervals lie below their certified leading columns;
        # above the minor upper top no additional overlap is possible.
        top=min(lvl[p],lvl[q]-lo[i])
        extra,proof=(0,[]) if top<H or not with_windows else schedule((x1,x2),(y1,y2),H,top,f)
        w.append(min(prior_weights[i+1],candidate-extra))
        if details and extra:
            got.append(dict(operation=i+1,excluded_leading_columns=f,base=H,
                operand_quotients=((x1,x2),(y1,y2)),selected_windows=proof,
                additional=extra))
        if w[-1]<=0:return 0,got
    return w[-1],got
