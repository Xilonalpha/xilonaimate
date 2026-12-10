"""Exact phase propagation and transport-independent bound over a carry subtree."""
from collections import defaultdict, Counter
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_proof_engine'))
from engine import normalize,endpoints
from bands import polys,sign


def phase_equations(seq,coords,n):
    """Return sign and scaled affine constants, using exact integer arithmetic."""
    scale=sum(v for v in coords if v is not None)
    if scale>4096:
        return None # optional inference, never excludes a domain
    total=0
    excluded=[0]*n
    factor=[0]*n
    for m,c,w in seq:
        e=scale+c
        support=[]
        free=[]
        while m:
            t=m&-m;m-=t
            i=t.bit_length()-1
            g=coords[i]
            if g is None:free.append(i)
            else:e-=g;support.append(i)
        if len(free)==1:
            factor[free[0]]+=w<<e
        elif not free:
            v=w<<e;total+=v
            for i in support:
                excluded[i]+=v
                factor[i]+=v<<coords[i]
    return total,tuple((total-excluded[i],factor[i]) for i in range(n))


def grow(raw,items,n,rounds=4):
    rows=normalize(raw)
    for _ in range(rounds):
        ep=endpoints(rows,n)
        if ep is None:return rows,None,['strong-bounds']
        lo,hi=ep
        new=[]
        for k,it in enumerate(items[:4]):
            want=k%2==1
            eq=phase_equations(it,lo if want else hi,n)
            if eq is None:continue
            val,fs=eq
            if (val<0 if want else val>=0):
                return rows,ep,['strong-phase',k]
            for i,(a,b) in enumerate(fs):
                if a>=0 or b<=0:continue
                t=b.bit_length()-(-a).bit_length()
                if (b<(-a)<<t if t>=0 else (b<<(-t))<-a):t-=1
                if want and (hi[i] is None or t<hi[i]):
                    new.append((tuple(int(j==i) for j in range(n)),t))
                if not want and t+1>lo[i]:
                    new.append((tuple(-int(j==i) for j in range(n)),-(t+1)))
        if not new:return rows,ep,None
        next_rows=normalize(rows+new)
        if next_rows==rows:return rows,ep,None
        rows=next_rows
    ep=endpoints(rows,n)
    return rows,ep,None if ep is not None else ['strong-bounds']


def tokens(B,lo,hi):
    fixed=sum(1<<i for i in range(len(lo)) if lo[i]==hi[i])
    groups=defaultdict(list)
    for m in B:
        groups[m&~fixed].append(-sum(v for i,v in enumerate(lo) if (m&fixed)&(1<<i)))
    atoms=Counter()
    for m,L in groups.items():
        anchor=min(L)
        # When fixed exponents are very far apart, use the public band evaluator.
        if max(L)-anchor>4096:
            from bands import summarize
            parts=summarize((u,1) for u in L)[1]
        else:
            parts=((anchor,sum(1<<(u-anchor) for u in L)),)
        shift=sum(v for i,v in enumerate(lo) if m>>i&1)
        for anchor,v in parts:
            while v:
                t=v&-v;v-=t
                atoms[anchor-shift+t.bit_length()-1]+=1
    return atoms


def mass_cap(atoms,level):
    # Observed output has a leading token at 2**level. That token is
    # supported by some original atoms of this positive decomposition.
    # The largest atoms computed using lower gap endpoints are upper
    # bounds, also after allowing reordering.
    seen=0
    # Terms more than bit_length(number of terms) below the leading bit
    # cannot change a sign test here on their own; in huge gap cases
    # use exact sparse signs rather than allocating a huge integer.
    total_atoms=sum(atoms.values())
    if not total_atoms:return 0
    terms=[(level,-1)]
    for e,c in sorted(atoms.items(),reverse=True):
        if sign(terms+[(e,c)])>=0:
            l,r=1,c
            while l<r:
                m=(l+r)//2
                if sign(terms+[(e,m)])>=0:r=m
                else:l=m+1
            return total_atoms-seen-l+1
        terms.append((e,c))
        seen+=c
    return 0 # required leading bit cannot occur


def prefix_cap(graph,j,lo,hi,P=None):
    if P is None:P=polys(graph)
    w=[1]
    for i,(p,q) in enumerate(graph):
        cap=w[p]+w[q]
        di=int(i>=j)-int(p>=j)
        dq=int(i>=j)-int(q>=j)+lo[i]
        if i+1 in (j,len(graph)):
            cap-=max(di,dq)+1
        elif lo[i]==hi[i] and di==dq:
            cap-=1
        if cap<=0:return 0
        # Gain the most at the first increase and the final binade.
        if i+1 in (j,len(graph)) or (i+1>j and len(P[i+1])<=160):
            cap=min(cap,mass_cap(tokens(P[i+1],lo,hi),2 if i+1==len(graph) else 1))
        if cap<=0:return 0
        w.append(cap)
    return w[-1]
