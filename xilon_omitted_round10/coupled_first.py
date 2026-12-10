"""Joint binary-weight and growth bounds when the initial roots are powers of two."""
import argparse,hashlib,itertools,json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from coupled_bits_fast import first_run,shape_runs,C,generate,independent,profiles,maximal,prepared_frontier
from joint_runs import partitions

def suffix(ops,alt):
    if alt:
        # Explicit matrix row for the full affine composition.
        rows=((1,0,0),(0,1,0))
        for t in ops:
            A,B=rows
            if t==0:rows=B,tuple(x+y for x,y in zip(A,B))
            else:rows=B,(B[0],B[1],B[2]+3-t)
        return rows[1]
    x,y,c=0,1,0
    for t in reversed(ops):
        if t==0:x,y=y,x+y
        else:x,y,c=0,x+y,c+y*(3-t)
    return x,y,c
suff=lru_cache(maxsize=60000)(suffix)
heads=lru_cache(maxsize=100000)(first_run.first)

def first_table(depth,alt):
    T={}
    for k in range(1,depth+1):
        D={}
        for init in (False,True):
            for ops in itertools.product(range(3),repeat=k-1):
                U,B=heads(init,ops,alt);D[1]=max(U,D.get(1,-1))
                before=4
                for off in range(k):
                    after,B=heads(init,ops[:off],alt)
                    if 2*B[0]+sum(B[1:])!=after:raise ValueError('incompatible power-root units')
                    x,y,c=suff(ops[off:],alt)
                    for w,u in prepared_frontier(tuple(B),alt):
                        if w<1:continue
                        v=x*min(before,u)+y*u+c
                        if v>D.get(w,-1):D[w]=v
                    before=after
        T[k]=maximal(D.items())
    return T

def compute(depth,alt,source_receipt):
    from coupled_bits_fast import boundaries
    P,oldT=first_run.tables(alt,11,14)
    # Retain exactly the previously proved ordinary-run refinements.
    # An unrefined first run can always use its doubled ordinary table.
    def intersection(U,V):
        # Both sets bound the numeric mass at a required weight. Query
        # lower weights against upper tiers and take the better bound.
        S={}
        ws=sorted({w for w,_ in U}|{w for w,_ in V})
        for w in ws:
            a=max((v for i,v in U if i>=w),default=0)
            b=max((v for i,v in V if i>=w),default=0)
            if a and b:S[w]=min(a,b)
        return maximal(S.items())
    O=boundaries(16,alt)
    for k in range(17,20):
        q=set()
        for mask in range(1<<(k-1)):
            v,c=(shape_runs.backward if alt else shape_runs.forward)(k,mask)
            q.add((min(C,shape_runs.bound(c,alt)),v))
        O[k]=maximal(q)
    for k in O:P[k]=intersection(P[k],O[k])
    T={k:intersection(oldT[k],tuple((w,2*b) for w,b in v)) for k,v in P.items()}
    for k,v in first_table(depth,alt).items():T[k]=intersection(T[k],v)
    @lru_cache(maxsize=30000)
    def rest(Q):
        if not Q:return ((1,1),)
        M={}
        for w,a in rest(Q[:-1]):
            for x,b in P[Q[-1]]:
                q=min(C,w*x);v=a*b
                M[q]=max(v,M.get(q,0))
        return tuple(sorted(M.items())) if alt else maximal(M.items())
    A={};B={};D={}
    shape_runs.run(19,alt,A.__setitem__)
    first_run.compute(alt,11,14,B.__setitem__)
    profiles((independent if alt else generate)(29),alt,O,D.__setitem__)
    out=[];new=[];h=hashlib.sha256()
    for f in range(12,30):
        N=[0,0,0]
        for Q in partitions(f):
            v=0
            E=1<<(f+len(Q)-8)
            for i,k in enumerate(Q):
                if i and Q[i-1]==k:continue
                for w,b in rest(Q[:i]+Q[i+1:]):
                    for t,a in T[k]:
                        if a*b>=E:v=max(v,min(C,w*t))
            old=min(A[Q],B[Q],D[Q]);now=min(old,v)
            h.update((json.dumps([Q,old,now],separators=(',',':'))+'\n').encode())
            N[0 if now==0 else 1 if now<C else 2]+=1
            if f<=28 and old==C and now<C:new.append([list(Q),now])
        out.append(dict(f=f,impossible=N[0],bounded=N[1],open=N[2]))
    return dict(schema='xilon.conditional-first-power-bits.v1',depth=depth,against_receipt_sha256=source_receipt,profiles_sha256=h.hexdigest(),per_f=out,newly_bounded_profiles=new)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--depth',type=int,default=10)
    a.add_argument('--check',type=Path);o=a.parse_args()
    prior=Path(__file__).resolve().parents[1]/'xilon_omitted_round9/coupled-bits-receipt.json'
    r=compute(o.depth,bool(o.check),hashlib.sha256(prior.read_bytes()).hexdigest())
    if o.check and json.loads(o.check.read_bytes())!=r:raise ValueError('independent first-run replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
