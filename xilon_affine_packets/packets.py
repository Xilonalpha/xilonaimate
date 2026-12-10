"""Exact carry packets when linear cell equations tie affine exponents."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
for d in ('xilon_proof_resume','xilon_proof_engine'):
    sys.path.insert(0,str(ROOT/d))
from strength import mass_cap,grow
from engine import normalize
from bands import polys,sign,summarize


def basis(rows,lo,hi):
    """Integer-lattice consequences; rational RREF is used only for substitution."""
    n=len(lo)
    rowmap=dict(rows)
    A={}
    def insert(coeff,rhs):
        row=list(map(Fraction,(*coeff,rhs)))
        for p,a in sorted(A.items()):
            v=row[p]
            if v:row=[x-v*y for x,y in zip(row,a)]
        p=next((k for k in range(n) if row[k]),None)
        if p is None:return not row[-1]
        z=row[p]; row=[a/z for a in row]
        for q,a in A.items():
            z=a[p]
            if z:A[q]=[x-z*y for x,y in zip(a,row)]
        A[p]=row
        return True
    for i,(l,h) in enumerate(zip(lo,hi)):
        if l==h and not insert(tuple(int(k==i) for k in range(n)),l):
            return None
    for c,b in rows:
        other=tuple(-a for a in c)
        if c<other and rowmap.get(other)==-b:
            if not insert(c,b):return None
    return A


class Packets:
    def __init__(self,rows,lo,hi,row_strength=False):
        self.lo=lo;self.hi=hi
        self.A=basis(rows,lo,hi)
        self.n=len(lo)
        self.bad=self.A is None
        if self.bad:return
        self.fixed=sum(1<<i for i in range(self.n) if lo[i]==hi[i])
        self.rank=len(self.A)
        self.hard=self.rank>self.fixed.bit_count()
        D=lcm(*(x.denominator for v in self.A.values() for x in v))
        self.D=D
        free=tuple(i for i in range(self.n) if i not in self.A)
        units=[]
        for i in range(self.n):
            if i in self.A:
                a=self.A[i]
                units.append(tuple(int(a[k]*D) for k in free)+(-int(a[-1]*D),))
            else:
                units.append(tuple(-D*int(i==k) for k in free)+(0,))
        self.units=units
        zero=(0,)*(len(free)+1)
        self.cache={0:zero}
        self.interval_cache={0:(0,0)}
        self.costs=[]
        if row_strength:
            for c,b in rows:
                if any(abs(a)>1 for a in c):continue
                need=sum(a*v for a,v in zip(c,lo))-b
                if need<=0:continue
                imm=0; others=[]
                for i,a in enumerate(c):
                    if a!=-1:continue
                    if hi[i] is None:imm|=1<<i
                    else:others.append((1<<i,hi[i]-lo[i]))
                self.costs.append((need,imm,tuple(others)))

    def form(self,m):
        hit=self.cache.get(m)
        if hit is None:
            b=m&-m
            hit=tuple(a+x for a,x in zip(self.form(m^b),self.units[b.bit_length()-1]))
            self.cache[m]=hit
        return hit

    def range(self,m):
        z=self.interval_cache.get(m)
        if z is None:
            b=m&-m; i=b.bit_length()-1
            L,H=self.range(m^b)
            z=(L-self.lo[i],None if H is None or self.hi[i] is None else H-self.hi[i])
            self.interval_cache[m]=z
        return z

    def strengthened_range(self,m):
        L,H=self.range(m)
        if self.costs:
            gain=0
            for need,imm,other in self.costs:
                if imm&~m:continue
                gain=max(gain,need-sum(w for i,w in other if i&m==0))
            L-=gain
        return L,H

    def packed(self,seq):
        """Return coefficient bands and actual shift endpoint bounds in each packet."""
        groups=defaultdict(list)
        for mask,c,w in seq:
            v=self.form(mask); o=v[-1]+self.D*c
            groups[v[:-1]].append((mask,c,o,w))
        for group in groups.values():
            anchor=min(o for m,c,o,w in group)
            up=None; low=None; bands=Counter()
            for m,c,o,w in group:
                gap,rem=divmod(o-anchor,self.D)
                if rem:
                    # Difference of original integer exponents is now noninteger.
                    self.bad=True; return
                bands[gap]+=w
                L,H=self.strengthened_range(m)
                U=L+c-gap
                l=None if H is None else H+c-gap
                up=U if up is None else min(up,U)
                if l is not None:low=l if low is None else max(low,l)
            if low is not None and low>up:
                self.bad=True;return
            pos=[d for d,c in bands.items() if c]
            if not pos:continue
            base=min(pos)
            if max(pos)-base<=4096:
                q=sum(bands[d]<<(d-base) for d in pos)
                if q:yield (up+base,None if low is None else low+base,q)
            else:
                for d,q in summarize(bands.items())[1]:
                    if q:yield (up+d,None if low is None else low+d,q)

    def test_phase(self,seq,want_positive):
        terms=[]
        for U,L,v in self.packed(seq):
            endpoint=(U if (v>0)==want_positive else L)
            if endpoint is not None:terms.append((endpoint,v))
        if self.bad:return ('bad',)
        z=sign(terms)
        return ('impossible',) if (z<0 if want_positive else z>=0) else (None,)

    def atoms(self,support):
        values=Counter()
        for U,L,q in self.packed((m,0,1) for m in support):
            if q<0:raise ValueError('negative atom in positive polynomial')
            while q:
                bit=q&-q;q-=bit
                values[U+bit.bit_length()-1]+=1
        return values


def packet_bound(graph,j,items,rows,lo,hi,P=None,*,row_strength=False):
    if P is None:P=polys(graph)
    E=Packets(rows,lo,hi,row_strength)
    if E.bad:return ['strong-affine-integral']
    if not E.hard and not E.costs:return None
    for i,seq in enumerate(items[:4]):
        outcome=E.test_phase(seq,i%2==1)[0]
        if outcome=='bad':return ['strong-affine-integral']
        if outcome=='impossible':return ['strong-affine-phase',i]
    w=[1]
    for i,(p,q) in enumerate(graph):
        cap=w[p]+w[q]
        k=i+1; di=int(i>=j)-int(p>=j);dq=int(i>=j)-int(q>=j)+lo[i]
        if k in (j,len(graph)):
            cap-=max(di,dq)+1
        elif lo[i]==hi[i] and di==dq:
            cap-=1
        if k in (j,len(graph)) or (k>j and len(P[k])<=160):
            C=E.atoms(P[k])
            if E.bad:return ['strong-affine-integral']
            cap=min(cap,mass_cap(C,2 if k==len(graph) else 1))
        if cap<=0:return ['strong-affine-phase',4]
        w.append(cap)
    return ['strong-affine-weight',w[-1]]
