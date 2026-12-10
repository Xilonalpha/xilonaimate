"""Upper bounds from joint binary-window occupancy and leading-bit ancestry."""
from collections import Counter
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
for d in ('xilon_affine_packets','xilon_proof_resume','xilon_proof_engine'):
    sys.path.insert(0,str(ROOT/d))
from packets import Packets
from bands import polys,sign
from strength import mass_cap,prefix_cap,grow


def fast_cap(joints,floor,ceiling):
    """Atoms (upper exponent, lower exponent or None); actual lead in [floor,ceiling]."""
    N=len(joints)
    if not N:return 0
    allupper=Counter(u for u,l in joints)
    cap=mass_cap(allupper,floor)
    # The useful finite cuts are at represented lower endpoints. Values
    # below the height cutoff are ignored for work only, never rejected.
    cuts={l for u,l in joints if l is not None and ceiling-N<l<=ceiling}
    if not cuts:return cap
    ordered=sorted(joints,key=lambda a:a[0],reverse=True)
    shift=min(min(cuts),min(allupper),floor)
    if max(allupper)-shift>2048:
        # Basic capacity remains independent of the width of sparse gaps.
        return min(cap,min(N-sum(l is not None and l>=h for _,l in joints)+ceiling-h+1 for h in cuts))
    upper=[(1<<(u-shift),l) for u,l in ordered]
    target=1<<(floor-shift)
    for h in cuts:
        slots=ceiling-h+1
        H=[u for u,l in upper if l is not None and l>=h]
        count=len(H)
        total=sum(H)
        if total<target:
            for u,l in upper:
                if l is not None and l>=h:continue
                total+=u;count+=1
                if total>=target:break
        cap=min(cap,max(0,N-count+slots))
    return cap


def full_atoms(E,support):
    out=[]
    for u,l,value in E.packed((m,0,1) for m in support):
        if value<0:raise ValueError('only positive packets')
        while value:
            q=value&-value;i=q.bit_length()-1;value-=q
            out.append((u+i,None if l is None else l+i))
    return out


def caps(graph,j,rows,ep,items,P=None,restrict=False):
    """Each returned bound applies to the whole slice; no exponents are sampled."""
    P=polys(graph) if P is None else P
    lo,hi=ep
    E=Packets(rows,lo,hi,row_strength=True)
    if E.bad:return (0,'integer')
    if not restrict:
        for i,seq in enumerate(items[:4]):
            p=E.test_phase(seq,i%2==1)
            if p[0] is not None:return (0,'phase')
    n=len(graph); w=[1]
    for i,(p,q) in enumerate(graph):
        k=i+1
        up=w[p]+w[q]
        di=int(i>=j)-int(p>=j); dq=int(i>=j)-int(q>=j)+lo[i]
        if k in (j,n):
            up-=max(di,dq)+1
        elif lo[i]==hi[i] and di==dq:
            up-=1
        if k in (j,n) or (k>j and len(P[k])<=192):
            a=full_atoms(E,P[k])
            if E.bad:return (0,'integer')
            lev=2 if k==n else 1
            up=min(up,fast_cap(a,lev,lev))
        if up<=0:return (0,'phase')
        w.append(up)
    cap=w[-1]
    # The suffix is a product of commutative pure binomials. Short-gap
    # factors may be analyzed first without changing the product.
    end=n
    while end>j and graph[end-1]==(end-1,end-1):
        end-=1
    tails=list(range(end,n))
    if len(tails)>1:
        orders=[
            sorted(tails,key=lambda i:(hi[i] is None,hi[i] or 0,lo[i])),
            [n-1]+tails[:-1],
        ]
        for order in orders:
            F=P[end]
            for t,k in enumerate(order[:-1],1):
                F=F+tuple(m|(1<<k) for m in F)
                # Reordered product is >=2; distinguish whether >=4 is
                # certified by the coefficient packets. The actual
                # product is <= terminal, so lead at most 2.
                a=full_atoms(E,F)
                if E.bad:return (0,'integer')
                lb=sign([(l,1) for _,l in a if l is not None]+[(2,-1)])
                u=sign([(u,1) for u,_ in a]+[(2,-1)])
                low=2 if lb>=0 else 1
                high=1 if u<0 else 2
                if low>high:return (0,'phase')
                q=fast_cap(a,low,high)<<(len(order)-t)
                cap=min(q,cap)
    return cap,'window'
