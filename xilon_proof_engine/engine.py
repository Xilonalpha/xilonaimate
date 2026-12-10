"""Finite exact carry-cell decision and proof replay (specialized motif frontend)."""
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path
import math
import sys
ROOT=Path(__file__).resolve().parents[1]
for folder in ('xilon_carry_cells','xilon_motif_exact'):
    sys.path.insert(0,str(ROOT/folder))
from bands import sign, weight, evaluate
from cells import accepts, exponent, geometry, outputs, setup


def normalize(rows):
    out={}
    for c,b in rows:
        d=math.gcd(*c)
        if d:
            c=tuple(v//d for v in c); b//=d
        out[c]=min(out.get(c,b),b)
    return sorted(out.items())


def endpoints(rows,n):
    # Deterministic integer bounds. Lack of a finite endpoint is not a cut.
    lo=[0]*n; hi=[None]*n
    for _ in range(6):
        prev=(tuple(lo),tuple(hi))
        for c,b in rows:
            if not any(c):
                if b<0:return None
                continue
            idx=[i for i,a in enumerate(c) if a]
            vals={i:(None if c[i]<0 and hi[i] is None else c[i]*(lo[i] if c[i]>0 else hi[i])) for i in idx}
            free=[i for i,a in vals.items() if a is None]
            base=sum(a for a in vals.values() if a is not None)
            if not free and base>b:return None
            if len(free)>1:continue
            for i in free or idx:
                rem=b-base+(vals[i] or 0)
                if c[i]>0:
                    v=rem//c[i]
                    if hi[i] is None or v<hi[i]:hi[i]=v
                else:
                    v=-((-rem)//c[i])
                    if v>lo[i]:lo[i]=v
                if hi[i] is not None and hi[i]<lo[i]:return None
        if prev==(tuple(lo),tuple(hi)):break
    return lo,hi


def coefficients(fa,fb,n):
    a,ac=fa; b,bc=fb
    return tuple(((a>>i)&1)-((b>>i)&1) for i in range(n)),bc-ac


def append_split(rows,forms,n,a,b,k):
    c,d=coefficients(forms[a],forms[b],n)
    return (rows+[(c,k-d)],rows+[(tuple(-v for v in c),d-k-1)])


def minmax(c,lo,hi):
    low=0; high=0
    for i,a in enumerate(c):
        if not a:continue
        u,v=(lo[i],hi[i]) if a>0 else (hi[i],lo[i])
        low=None if low is None or u is None else low+a*u
        high=None if high is None or v is None else high+a*v
    return low,high


def bounds(fa,fb,lo,hi,rowmap):
    c,d=coefficients(fa,fb,len(lo))
    a,b=minmax(c,lo,hi)
    x=rowmap.get(tuple(-v for v in c))
    if x is not None:a=max(-x,a) if a is not None else -x
    x=rowmap.get(c)
    if x is not None:b=min(x,b) if b is not None else x
    return (a+d if a is not None else None,b+d if b is not None else None)


def phase_test(items,coords,k):
    terms=[]
    for mask,c,w in items:
        v=[coords[i] for i in range(len(coords)) if mask>>i&1]
        if all(x is not None for x in v):
            terms.append((c-sum(v),w))
    s=sign(terms)
    # First and third comparison must be negative; the other two nonnegative.
    return s>=0 if k%2==0 else s<0


def cuts(items,rows,n,threshold):
    ep=endpoints(rows,n)
    if ep is None:return ('bounds',)
    lo,hi=ep
    for k,item in enumerate(items[:4]):
        if phase_test(item,hi if k%2==0 else lo,k):return ('phase',k)
    fixed=sum(1<<i for i in range(n) if lo[i]==hi[i])
    groups=defaultdict(list)
    for m,c,w in items[-1]:
        k=m&fixed
        groups[m^k].append((c-sum(lo[i] for i in range(n) if k>>i&1),w))
    upper=sum(weight(v) for v in groups.values())
    if upper<=threshold:return ('weight',upper)
    return (None,lo,hi)


def farkas_ok(rows,n,mults):
    if not mults:return False
    accum=[0]*n; total=0
    for i,m in mults:
        if type(i) is not int or not 0<=i<len(rows) or type(m) is not int or m<=0:
            return False
        c,b=rows[i]
        total+=m*b
        for j,v in enumerate(c):accum[j]+=m*v
    return not any(accum) and total<0


def propose(rows,n,fast):
    try:
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, linprog, milp
    except ImportError:
        return None
    A,b=zip(*rows)
    ans=linprog(np.zeros(n),A_ub=A,b_ub=b,bounds=(None,None),method='highs')
    if ans.x is not None:
        # Rounded LP vertices are only hints, never evidence of feasibility.
        g=[round(float(t)) for t in ans.x]
        if accepts(rows,g):return ('point',g)
        ip=milp(np.zeros(n),integrality=np.ones(n),constraints=LinearConstraint(A,-np.inf,b),
                bounds=Bounds([-np.inf]*n,[np.inf]*n),options={'time_limit':0.15 if fast else 1.0})
        if ip.x is not None:
            g=[round(float(t)) for t in ip.x]
            if accepts(rows,g):return ('point',g)
    if ans.status==2:
        dual=linprog(np.ones(len(rows)),A_ub=[b],b_ub=[-1],
                     A_eq=np.asarray(A).T,b_eq=np.zeros(n),bounds=(0,None),method='highs')
        if dual.x is not None:
            for cap in (1000,100000,1000000):
                r=[(i,Fraction(float(v)).limit_denominator(cap)) for i,v in enumerate(dual.x) if v>0]
                L=math.lcm(*(x.denominator for _,x in r))
                p=[(i,int(x*L)) for i,x in r if x]
                if farkas_ok(rows,n,p):return ('farkas',p)
    return None


def classify(a,b,K):
    if a is not None and a>=K:return K
    if a==b and a is not None and 0<=a<K:return a
    return None


def result_from(graph,j,g,threshold):
    forms,items,K=setup(graph,j)
    p=[]
    for k,it in enumerate(items):
        t=[(exponent((m,c),g),w) for m,c,w in it]
        p.append(sign(t) if k<4 else weight(t))
    return p, p[0]<0<=p[1] and p[2]<0<=p[3] and p[4]>threshold


def solve(graph,j,threshold,seed,budget=None,*,root=None,augment=None,guidance=False):
    forms,items,K=setup(graph,j); n=len(graph)
    index={f:i for i,f in enumerate(forms)}
    nodes=0
    def visit(raw,g):
        nonlocal nodes
        if budget is not None and nodes>=budget:return ['pending']
        nodes+=1
        rows=normalize(raw)
        if augment is not None:
            rows,proof=augment(raw,items,n)
            if proof is not None:return proof
        c=cuts(items,rows,n,threshold)
        if c[0] is not None:return list(c)
        _,lo,hi=c
        if g is None or not accepts(rows,g):
            hint=propose(rows,n,budget is not None)
            if hint is None:
                from linear import solve as exact, BudgetExceeded
                try:
                    p=exact(rows,n,budget=24 if budget is not None else None)
                except BudgetExceeded:
                    return ['pending']
                if p[0]!='point':return ['integer',p]
                g=p[1]
            elif hint[0]=='farkas':return list(hint)
            else:g=hint[1]
        p,hit=result_from(graph,j,g,threshold)
        if hit:return ['hit',g]
        if guidance:
            # Close narrow near-anchor ranges before ordering the long tail.
            # Split the difference between the unit monomial and exponent 0.
            small=[]
            for i in range(n):
                if lo[i]>=K or hi[i]==lo[i] or (1<<i,0) not in index:continue
                k=K-1 if hi[i] is None or hi[i]>=K else (lo[i]+hi[i])//2
                small.append(((K if hi[i] is None else min(K,hi[i])-lo[i],
                               -int(j-3<=i<=j),i),index[(1<<i,0)],index[(0,0)],k))
            if small:
                _,a,b,k=min(small)
                return ['branch',a,b,k,g]
        order=sorted(range(len(forms)),key=lambda i:(exponent(forms[i],g),i))
        labels=[]; unknown=[]
        rowmap=dict(rows)
        for a,b in zip(order,order[1:]):
            l,u=bounds(forms[a],forms[b],lo,hi,rowmap)
            d=classify(l,u,K)
            if d is None:
                # Favor phase anchors and the least complex power forms.
                s=forms[a][0].bit_count()+forms[b][0].bit_count()
                v=exponent(forms[b],g)-exponent(forms[a],g)
                opts=[k for k in (K-1,-1,min(v,K-1)-1,min(v,K-1)) if (l is None or l<=k) and (u is None or u>k)]
                if not opts:raise ValueError('missing exhaustive split')
                unknown.append(((s,min(v,K),a,b),a,b,opts[0]))
            labels.append(d)
        if not unknown:
            z=outputs(items,[forms[i] for i in order],labels)
            if tuple(p)!=z:raise ValueError('carry leaf mismatch')
            return ['cell',order,labels]
        _,a,b,k=min(unknown)
        return ['branch',a,b,k,g]
    result=[]
    stack=[(result,geometry(graph,j) if root is None else root,seed)]
    while stack:
        dst,raw,g=stack.pop()
        p=visit(raw,g)
        if p[0]=='hit':
            return p,nodes
        if p[0]!='branch':
            dst.extend(p)
            continue
        _,a,b,k,g=p
        left=[];right=[]
        dst.extend(['split',a,b,k,left,right])
        L,R=append_split(raw,forms,n,a,b,k)
        d=exponent(forms[b],g)-exponent(forms[a],g)
        if d<=k:
            stack.extend(((right,R,None),(left,L,g)))
        else:
            stack.extend(((left,L,None),(right,R,g)))
    return result,nodes


def replay(graph,j,threshold,tree,*,root=None,augment=None):
    forms,items,K=setup(graph,j); n=len(graph)
    stats=Counter()
    stack=[(geometry(graph,j) if root is None else root,tree)]
    while stack:
        raw,p=stack.pop()
        tag=p[0]
        if tag=='pending':
            stats[tag]+=1
            continue
        rows=normalize(raw)
        if augment is not None and tag not in ('split','hit'):
            rows,strong=augment(raw,items,n)
            if tag.startswith('strong-'):
                if p!=strong:raise ValueError('invalid strengthened leaf')
                stats[tag]+=1
                continue
        if tag in ('bounds','phase','weight'):
            c=cuts(items,rows,n,threshold)
            if list(c)!=p:raise ValueError('invalid bound certificate')
        elif tag=='farkas':
            if not farkas_ok(rows,n,p[1]):raise ValueError('invalid Farkas certificate')
        elif tag=='integer':
            from linear import replay as exact_replay
            if exact_replay(rows,n,p[1]) is not None:raise ValueError('integer cert is feasible')
        elif tag=='hit':
            if (len(p[1])!=n or any(type(x) is not int for x in p[1])
                    or not accepts(rows,p[1]) or not result_from(graph,j,p[1],threshold)[1]):
                raise ValueError('invalid counterexample to threshold')
        elif tag=='cell':
            order,delta=p[1:]; lohi=endpoints(rows,n)
            if lohi is None or sorted(order)!=list(range(len(forms))) or len(delta)!=len(order)-1:
                raise ValueError('invalid carry-cell order')
            lo,hi=lohi
            rowmap=dict(rows)
            actual=[classify(*bounds(forms[a],forms[b],lo,hi,rowmap),K) for a,b in zip(order,order[1:])]
            if None in actual or delta!=actual:raise ValueError('unproved carry labels')
            x=outputs(items,[forms[i] for i in order],delta)
            if x[0]<0<=x[1] and x[2]<0<=x[3] and x[4]>threshold:
                raise ValueError('terminal weight not bounded')
        elif tag=='split':
            a,b,k,L,R=p[1:]
            if any(type(x) is not int for x in (a,b,k)) or not (0<=a<len(forms) and 0<=b<len(forms) and a!=b):
                raise ValueError('invalid split arguments')
            l,r=append_split(raw,forms,n,a,b,k)
            stack.extend(((r,R),(l,L)))
        else:raise ValueError('unknown proof tag')
        stats[tag]+=1
    return dict(stats)
