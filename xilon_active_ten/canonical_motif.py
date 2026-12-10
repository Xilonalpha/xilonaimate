"""Finite canonical head of a subcritical distinct binomial product."""
from motif import geometry
from fractions import Fraction
from distinct_motif import split_terms,leaf as distinct,roles
from coupled_motif import leaf as coupled

def positive_head_lemma(g,L,H,T):
    g=tuple(map(tuple,g));data=split_terms(g,L,H)
    if data is None:return
    q,p,k=geometry(g);P,E=data
    t,X=roles(g,L,H)
    B=tuple((a,0) for a in (*range(q,p),*E))+((t,1),)
    N=len(B);m=len(E)
    if N<2 or 3*(1<<(N-2))+(1<<m)>T:return
    if any(L[a]+s<1 for a,s in B):return
    return B,k,(1<<m),X

def leaf(g,D,L,H,T,tag):
    return tag==['canonical-motif'] and reduce(g,D,L,H,T,lambda lo,hi:False)

def reduce(g,D,L,H,T,work):
    data=positive_head_lemma(g,L,H,T)
    if data is None:return False
    B,k,budget,X=data
    _,E=split_terms(tuple(map(tuple,g)),L,H)
    # For a violation all binomial gaps are distinct.
    # A product >=2 must first deviate BELOW 1,2,4,... in its sorted
    # gaps; a deviation ABOVE forces the full product <2.
    # In the below case, at position t, the previous gap is 2^(t-2).
    # At least 2^(t-2) carries at that rise propagate into the full
    # product. This pays for the separate xF addend, so R must be <2.
    dxy=None
    for row,b in D:
        if all(c==int(i==k)-int(i==k-1) for i,c in enumerate(row)):
            dxy=b if dxy is None else min(b,dxy)
    def visit(lo,hi,open_,power):
        # Exhaustive stop-branch: no remaining binomial equals this
        # power. A smaller gap would force the already excluded rise.
        L1=list(lo);H1=list(hi);valid=True
        for i,s in open_:
            L1[i]=max(L1[i],power+1-s)
            if H1[i] is not None and L1[i]>H1[i]:valid=False;break
        if valid:
            # H = (2^power-1) * 2^(1-power) contains a contiguous head
            # of 'power' ones. F0 is the product of those canonical
            # factors belonging to F, so its exponents form a subset of
            # {0,...,power-1}. For g_x<=power-2, write 2H+xF0 as
            # 2^(2-power) * (2^power + X - 1), where X=2^(power-2-g_x)*F0.
            # Subtracting 1 replaces one integer bit of X by r new bits.
            # Those r positions were absent from the support of F0 in
            # the same 'power' slots. Consequently w(2H+xF0)<=power.
            # Expanding the other internal factors and then multiplying
            # by the remaining F only restores the ordinary 2^N budget.
            if len(X)==1:
                L1[k-1]=max(L1[k-1],power-1)
                if dxy is not None:L1[k-1]=max(L1[k-1],L1[k]-dxy)
                far=power+len(open_)-2
                H1[k-1]=far if H1[k-1] is None else min(far,H1[k-1])
                schedules=((x,((k-1,x),)) for x in range(L1[k-1],H1[k-1]+1))
            else:
                far=power+len(open_)-2
                g0,g1=X
                def mirror():
                    for x in range(max(power-1,L1[g0]+L1[g1]),far+1):
                        l=max(L1[g0],x-H1[g1] if H1[g1] is not None else L1[g0])
                        h=min(x-L1[g1],H1[g0] if H1[g0] is not None else x)
                        for a in range(l,h+1):yield x,((g0,a),(g1,x-a))
                schedules=mirror()
            # If x is smaller still, compare U/2 < R*(1+x/2).
            # The distinct noncanonical gaps have total dyadic mass at
            # most 2^-power - 2^-(power+number remaining). If x/2
            # supplies no more than the missing tail, the entire extra
            # product is subcritical (product < reciprocal of 1-mass).
            for x,assignment in schedules:
                if x+2>=budget:continue
                L2=list(L1);H2=list(H1)
                for i,v in assignment:L2[i]=H2[i]=v
                if dxy is not None:
                    y=L2[k-1]+dxy
                    H2[k]=y if H2[k] is None else min(H2[k],y)
                    if H2[k]<L2[k]:continue
                if early_rise(open_,power,L2,H2,E,k,x):continue
                if infeasible(D,L2,H2):continue
                if not (distinct(g,D,L2,H2,T,['distinct-motif'])
                        or coupled(g,D,L2,H2,T,['distinct-coupled'])
                        or work(tuple(L2),tuple(H2))):return False
        for v,(i,s) in enumerate(open_):
            x=power-s
            if x<lo[i] or (hi[i] is not None and x>hi[i]):continue
            L1=list(lo);H1=list(hi);L1[i]=H1[i]=x
            # One role receives this canonical power; uniqueness
            # automatically handles competing fixed roles on the next visit.
            if not visit(L1,H1,open_[:v]+open_[v+1:],power*2):return False
        return True
    return visit(L,H,B,1)


def early_rise(open_,power,L,H,E,k,x):
    """Charge the binade rise before too many exterior multiplications."""
    exterior=[i for i,a in open_ if i in E]
    f0=len(E)-len(exterior)
    if 1<<f0>power:return False
    internal=[(i,a) for i,a in open_ if i not in E]
    def low(g):return Fraction(0) if g is None or g>1100 else Fraction(1,1<<g)
    C=Fraction(4)-Fraction(4,1<<power)
    for i,a in internal:C*=1+low(None if H[i] is None else H[i]+a)
    F=Fraction(1)
    for i in E:
        if i not in exterior:F*=1+low(H[i])
    C+=low(x)*F
    if C>=4:return True
    b=len(exterior)
    highs=sorted((H[i] for i in exterior),key=lambda t:(t is None,t))
    for t,h in enumerate(highs,1):
        if power+t+1 < (1<<(f0+t)):break
        C*=1+low(h)
        if C>=4:return True
    return False


def infeasible(D,L,H):
    for row,b in D:
        v=0
        for c,l,u in zip(row,L,H):
            if c<0 and u is None:break
            if c:v+=c*(l if c>0 else u)
        else:
            if v>b:return True
    return False
