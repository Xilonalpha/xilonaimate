"""Dyadic product margins and exact popcount capacity for a binary window."""
from collections import Counter
from fractions import Fraction
from windows import full_atoms
from packets import Packets
from bands import polys,sign
from strength import mass_cap

def max_popcount(A,B):
    """Max popcount over the integer interval using endpoint prefixes."""
    if B<A or A<0:raise ValueError('bad interval')
    best=B.bit_count()
    # Candidate with first smaller bit than B; fill every lower bit.
    for k in range(B.bit_length()):
        if B>>k&1:
            v=(B>>k<<k)-(1)
            if v>=A:best=max(best,v.bit_count())
    return best


def tight(joints,floor,ceiling,qnum,qshift):
    if not joints:return 0
    N=len(joints)
    ex=[u for u,l in joints]
    scale=max(0,qshift,-min(ex))
    if scale>2048:return N
    raw=Counter(joints)
    ordered=sorted(((1<<(u+scale),l,c) for (u,l),c in raw.items()),
                   reverse=True,key=lambda a:a[0])
    q=qnum<<(scale-qshift)
    A=sum(u*c for u,l,c in ordered)
    if A<q:return 0
    div=1<<scale
    A=min(A,(1<<(ceiling+1+scale))-1)
    if A<q:return 0
    # Candidate exact windows; dense head is enough. An omitted cut
    # weakens the bound but never changes the admitted domain.
    H={h for h in range(max(-18,-scale),ceiling+1)}
    H|={l for u,l in joints if l is not None and -scale<=l<=ceiling and l>=ceiling-N}
    cap=N
    for h in H:
        unit=1<<(h+scale)
        a,b=q//unit,A//unit
        if b<a:return 0
        capacity=max_popcount(a,b)
        forced=[(u,c) for u,l,c in ordered if l is not None and l>=h]
        total=sum(u*c for u,c in forced); count=sum(c for u,c in forced)
        target=max(q-unit+1,(1<<(floor+scale)) if h<=floor else 0)
        if total<target:
            for u,l,c in ordered:
                if l is not None and l>=h:continue
                take=min(c,(target-total+u-1)//u)
                total+=u*take;count+=take
                if total>=target:break
            else:return 0
        cap=min(cap,max(0,N-count+capacity))
    return cap


def richer(graph,j,rows,ep,items,P=None):
    if P is None:P=polys(graph)
    E=Packets(rows,*ep,row_strength=True)
    if E.bad:return (0,'integer')
    lo,hi=ep;n=len(graph)
    end=n
    while end>j and graph[end-1]==(end-1,end-1):
        end-=1
    tails=list(range(end,n))
    if not tails:return (len(P[-1]),'margin')
    cap=tight(full_atoms(E,P[-1]),2,2,4,0)
    if E.bad:return (0,'integer')
    if len(tails)>1:
        orders=[sorted(tails,key=lambda i:(hi[i] is None,hi[i] or 0,lo[i])),
                [n-1]+tails[:-1],
                tails]
        for perm in dict.fromkeys(map(tuple,orders)):
            Q=P[end]
            for t in range(len(perm)):
                rest=perm[t:]
                M=Fraction(1)
                for k in rest:
                    # For a large gap substitute its larger upward estimate.
                    d=min(lo[k],24)
                    M*=Fraction((1<<d)+1,1<<d)
                z=max(2<<14,(4<<14)*M.denominator//M.numerator)
                a=full_atoms(E,Q)
                if E.bad:return (0,'integer')
                p=tight(a,1,2,z,14)<<(len(perm)-t)
                cap=min(cap,p)
                k=perm[t]
                Q=Q+tuple(m|(1<<k) for m in Q)
    return cap,'margin'
