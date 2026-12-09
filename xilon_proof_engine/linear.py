"""Exact integer-polyhedron decision by dimension descent; no exponent grid.

A proof consists of a satisfying point or a tree of checked projections and
slack splinters ending in contradictions. All arithmetic is Python integers.
"""
from functools import reduce
from math import gcd


class BudgetExceeded(RuntimeError):
    """The explicitly requested node limit was reached; not a proof."""


def _check_rows(rows, n):
    if type(n) is not int or n < 0:
        raise ValueError("invalid dimension")
    out = []
    for a, b in rows:
        a = tuple(a)
        if len(a) != n or type(b) is not int or any(type(v) is not int for v in a):
            raise ValueError("integer row has wrong type or dimension")
        out.append((a, b))
    return out


def _dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def _normalize(rows):
    # gcd(a) divides every integer value of a*x, hence floor the RHS.
    best = {}
    for a,b in rows:
        d = reduce(gcd, a, 0)
        if not d:
            if b < 0:
                return None
            continue
        if d != 1:
            a = tuple(v//d for v in a)
            b //= d
        best[a] = min(best.get(a,b),b)
    for a,b in best.items():
        other = best.get(tuple(-v for v in a))
        if other is not None and b+other < 0:
            return None
    return sorted(best.items())


def _egcd(a, b):
    """Return positive gcd and integral Bezout coefficients for signed a,b."""
    r,s = abs(a),abs(b)
    x,y,u,v = 1,0,0,1
    while s:
        k = r//s
        r,s = s,r-k*s
        x,u = u,x-k*u
        y,v = v,y-k*v
    return r, x if a >= 0 else -x, y if b >= 0 else -y


def _affine(rows,n,e,c):
    """Project e*x=c over Z by unimodular column operations, then lift."""
    cols = [[int(i==j) for i in range(n)] for j in range(n)]
    e = list(e)
    pivot = next((i for i in range(n) if e[i]),None)
    if pivot is None:
        raise ValueError("internal: zero equality")
    e[0],e[pivot] = e[pivot],e[0]
    cols[0],cols[pivot] = cols[pivot],cols[0]
    for j in range(1,n):
        if not e[j]:
            continue
        g,s,t = _egcd(e[0],e[j])
        c0,cj = cols[0],cols[j]
        cols[0] = [s*u+t*v for u,v in zip(c0,cj)]
        cols[j] = [-(e[j]//g)*u+(e[0]//g)*v for u,v in zip(c0,cj)]
        e[0],e[j] = g,0
    d = e[0]
    if c%d:
        return None,None
    k = c//d
    sub = [(tuple(_dot(a,v) for v in cols[1:]), b-k*_dot(a,cols[0]))
           for a,b in rows]
    def lift(x):
        return [_dot(v,[k]+x) for v in zip(*cols)]
    return sub,lift


def _ceildiv(a,b):
    if b <= 0:
        raise ValueError("internal: nonpositive divisor")
    return -((-a)//b)


def _without(a,j):
    return a[:j]+a[j+1:]


def _projection(rows, j, lower, upper):
    """Exact over the integers if either sign side has all unit coefficients."""
    sub = [(_without(a,j),b) for a,b in rows if not a[j]]
    for a,b in lower:
        for c,d in upper:
            u,v = c[j],-a[j]
            sub.append((_without(tuple(u*x+v*y for x,y in zip(a,c)),j),u*b+v*d))
    def lift(z):
        lo = max((_ceildiv(_dot(_without(a,j),z)-b,-a[j]) for a,b in lower),default=None)
        hi = min(((b-_dot(_without(a,j),z))//a[j] for a,b in upper),default=None)
        if lo is not None and hi is not None and lo>hi:
            raise ValueError("internal: bad projected point")
        x = lo if lo is not None else (hi if hi is not None else 0)
        return z[:j]+[x]+z[j:]
    return sub,lift


def _step(rows,n):
    """Deterministic verified action: one projection or finitely many splinters."""
    bmap = dict(rows)
    for a,b in rows:
        if bmap.get(tuple(-v for v in a)) == -b:
            return 'affine', _affine(rows,n,a,b)
    projections = []
    branches = []
    for j in range(n):
        low = [(a,b) for a,b in rows if a[j]<0]
        high = [(a,b) for a,b in rows if a[j]>0]
        # An empty side always satisfies this, as does a unit-coefficient side.
        if all(a[j]==-1 for a,_ in low) or all(a[j]==1 for a,_ in high):
            projections.append((len(low)*len(high),len(rows)-len(low)-len(high),j,low,high))
        elif not projections:
            for side in (low,high):
                branches.append((sum(abs(a[j]) for a,_ in side),len(side),j,side))
    if projections:
        _,_,j,low,high = min(projections)
        return 'project', _projection(rows,j,low,high)
    _,_,j,side = min(branches)
    # Choose the least admissible x_j for lower bounds, or greatest for
    # upper bounds. One row of that side then has slack < |a_j|.
    return 'slack', ((a,b-s) for a,b in side for s in range(abs(a[j])))


def _point(rows,n,p):
    return (type(p) is list and len(p)==n and all(type(v) is int for v in p)
            and all(_dot(a,p)<=b for a,b in rows))


def solve(rows,n,*,budget=None):
    """Return JSON-friendly proof. A limit raises BudgetExceeded, never UNSAT."""
    root = _check_rows(rows,n)
    nodes = 0

    def go(rows,n):
        nonlocal nodes
        nodes += 1
        if budget is not None and nodes>budget:
            raise BudgetExceeded('integer elimination node limit')
        rows = _normalize(rows)
        if rows is None:
            return ['empty']
        if not rows:
            return ['point',[0]*n]
        tag,payload = _step(rows,n)
        if tag in ('affine','project'):
            sub,lift = payload
            if sub is None:
                return ['divisibility']
            proof = go(sub,n-1)
            if proof[0]=='point':
                return ['point',lift(proof[1])]
            return [tag,proof]
        proofs = []
        for a,b in payload:
            sub,lift = _affine(rows,n,a,b)
            proof = ['divisibility'] if sub is None else go(sub,n-1)
            if proof[0]=='point':
                return ['point',lift(proof[1])]
            proofs.append(proof)
        return ['slack',proofs]

    out = go(root,n)
    if out[0]=='point' and not _point(root,n,out[1]):
        raise ValueError("internal: constructed point fails original rows")
    return out


def _verify_conic(rows,n,p):
    if type(p) is not list or len(p)!=2 or p[0]!='conic' or type(p[1]) is not list or not p[1]:
        raise ValueError("invalid conic representation")
    coeff=[0]*n
    rhs=0
    used=set()
    for pair in p[1]:
        if (type(pair) is not list or len(pair)!=2 or
                type(pair[0]) is not int or type(pair[1]) is not int):
            raise ValueError("malformed conic multiplier")
        i,k=pair
        if not 0<=i<len(rows) or i in used or k<=0:
            raise ValueError("invalid conic multiplier")
        used.add(i)
        a,b=rows[i]
        # Normalize each integer row before combining it.
        d=reduce(gcd,a,0) or 1
        coeff=[v+k*(w//d) for v,w in zip(coeff,a)]
        rhs+=k*(b//d)
    if any(coeff) or rhs>=0:
        raise ValueError("conic combination does not contradict the rows")


def _exact_system(A,b):
    # Return one rational solution to A*x=b, setting free entries to zero.
    from fractions import Fraction
    mat=[[Fraction(x) for x in a]+[Fraction(y)] for a,y in zip(A,b)]
    m=len(mat[0])-1
    pivots=[]
    k=0
    for j in range(m):
        pivot=next((i for i in range(k,len(mat)) if mat[i][j]),None)
        if pivot is None:
            continue
        mat[k],mat[pivot]=mat[pivot],mat[k]
        lead=mat[k][j]
        mat[k]=[v/lead for v in mat[k]]
        for i,a in enumerate(mat):
            if i!=k and a[j]:
                c=a[j]
                mat[i]=[x-c*y for x,y in zip(a,mat[k])]
        pivots.append(j)
        k+=1
    if any(a[-1] for a in mat[k:]):
        return None
    x=[Fraction(0)]*m
    for j,a in zip(pivots,mat):
        x[j]=a[-1]
    return x


def solve_fast(rows,n,*,budget=None,known=None,seconds=0.25):
    """Use optional numerical guesses, checking every returned proof exactly.

    A numerical infeasibility status is never accepted. An optional budget
    limits the fallback dimension-descent nodes, not the numerical method.
    """
    raw=_check_rows(rows,n)
    if known is not None and _point(raw,n,list(known)):
        return ['point',list(known)]
    if not n or not raw:
        return solve(raw,n,budget=budget)
    try:
        from fractions import Fraction
        from math import lcm
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, linprog, milp
        normal=[]
        for a,b in raw:
            d=reduce(gcd,a,0) or 1
            normal.append((tuple(v//d for v in a),b//d))
        A,b=zip(*normal)
        opts={'time_limit':seconds}
        lp=linprog(np.zeros(n),A_ub=A,b_ub=b,bounds=(None,None),options=opts)
        if lp.x is not None:
            pt=[int(round(x)) for x in lp.x]
            if _point(raw,n,pt):
                return ['point',pt]
        if lp.status==2:
            dual_A=[*zip(*A),b]
            dual_b=[0]*n+[-1]
            dual=linprog(np.ones(len(raw)),A_eq=dual_A,b_eq=dual_b,
                         bounds=(0,None),options=opts)
            if dual.x is not None:
                support=[i for i,y in enumerate(dual.x) if y>0]
                rational=_exact_system([[a[i] for i in support] for a in dual_A],dual_b)
                if rational is not None and all(y>=0 for y in rational):
                    D=lcm(*(y.denominator for y in rational))
                    p=['conic',[[i,int(y*D)] for i,y in zip(support,rational) if y]]
                    _verify_conic(raw,n,p)
                    return p
        elif lp.status==0:
            guess=milp(np.zeros(n),integrality=np.ones(n),
                       bounds=Bounds([-np.inf]*n,[np.inf]*n),
                       constraints=LinearConstraint(A,-np.inf,b),options=opts)
            if guess.x is not None:
                pt=[int(round(x)) for x in guess.x]
                if _point(raw,n,pt):
                    return ['point',pt]
    except (ImportError,ArithmeticError,ValueError,TypeError):
        pass
    return solve(raw,n,budget=budget)


def replay(rows,n,proof):
    """Return the witnessed point, or None for a valid infeasibility proof.

    Reject malformed or false proofs with ValueError. Projection and slack
    children are reconstructed from input rows, never trusted from the proof.
    """
    rows = _check_rows(rows,n)
    if type(proof) is list and len(proof)==2 and proof[0]=='conic':
        _verify_conic(rows,n,proof)
        return None
    if type(proof) is list and len(proof)==2 and proof[0]=='point':
        if not _point(rows,n,proof[1]):
            raise ValueError("invalid integer witness")
        return proof[1]

    def closed(rows,n,p):
        if type(p) is not list or not p or type(p[0]) is not str:
            raise ValueError("malformed proof node")
        rows = _normalize(rows)
        if rows is None:
            if p==['empty']:
                return
            raise ValueError("expected exact row contradiction")
        if not rows:
            raise ValueError("unconstrained feasible section")
        tag,payload = _step(rows,n)
        if tag in ('affine','project'):
            sub,lift = payload
            if sub is None:
                if p==['divisibility']:
                    return
                raise ValueError("expected divisibility contradiction")
            if len(p)!=2 or p[0]!=tag:
                raise ValueError("wrong projection proof")
            closed(sub,n-1,p[1])
            return
        if len(p)!=2 or p[0]!='slack' or type(p[1]) is not list:
            raise ValueError("missing slack cover")
        count=0
        for a,b in payload:
            if count>=len(p[1]):
                raise ValueError("missing slack branch")
            child=p[1][count]
            count+=1
            sub,lift = _affine(rows,n,a,b)
            if sub is None:
                if child!=['divisibility']:
                    raise ValueError("expected divisibility contradiction")
            else:
                closed(sub,n-1,child)
        if count!=len(p[1]):
            raise ValueError("unexpected slack branch")

    closed(rows,n,proof)
    return None
