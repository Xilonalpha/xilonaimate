"""Refine the first run using its genuine power-of-two roots."""
import argparse,hashlib,itertools,json
from functools import lru_cache
from pathlib import Path
from joint_runs import C,cap,maximal,partitions,generate,independent
from shape_runs import forward,backward,bound

def first(init,Q,alt):
    if not alt:
        if init: A,B,a,b=[2,0],[2,1],4,5
        else: A,B,a,b=[2],[3],4,6
        for t in Q:
            if t==0:
                A,B=B,[x+y for x,y in zip(A,B)];a,b=b,a+b
            elif t==1:
                A,B=B,[B[0]+1,*B[1:]];a,b=b,b+2
            else:
                A,B=B+[0],B+[1];a,b=b,b+1
        return b,B
    a,b=0,1;expand=[];nominal=0
    for t in reversed(Q):
        if not t:a,b=b,a+b
        else:
            if t==1:nominal+=b
            else:expand.append(b)
            a,b=0,a+b
    h=4*a+(5 if init else 6)*b+2*nominal+sum(expand)
    coeff=[2*a+(2 if init else 3)*b+nominal]
    if init:coeff.append(b)
    return h,coeff+list(reversed(expand))
def tables(alt,depth,short):
    D=(independent if alt else generate)(29)
    P={}
    for (k,j),v in D.items():
        P.setdefault(k,[]).extend((min(C,cap(coef,j+1,alt)),b) for _,b,_,coef in v)
    for k in range(1,short+1):
        S=set()
        for m in range(1<<(k-1)):
            b,v=(backward if alt else forward)(k,m);S.add((min(C,bound(v,alt)),b))
        P[k]=S
    P={k:maximal(v) for k,v in P.items()}
    T={k:tuple((w,2*b) for w,b in v) for k,v in P.items()}
    for k in range(1,depth+1):
        S=set()
        for init in (False,True):
            for Q in itertools.product(range(3),repeat=k-1):
                b,v=first(init,Q,alt)
                S.add((min(C,bound(v,alt)),b))
        T[k]=maximal(S)
    return P,T
def compute(alt=False,depth=11,short=14,hook=None):
    P,T=tables(alt,depth,short)
    @lru_cache(maxsize=30000)
    def all_after(Q):
        if not Q:return ((1,1),)
        M={}
        for w,a in all_after(Q[:-1]):
            for x,b in P[Q[-1]]:
                q=min(C,w*x);v=a*b
                M[q]=max(v,M.get(q,0))
        if alt:return tuple(M.items())
        return maximal(M.items())
    J={};R=[]
    for f in range(12,30):
        N=[0,0,0];H=hashlib.sha256();max_=0
        for Q in partitions(f):
            v=0
            for i,k in enumerate(Q):
                if i and Q[i-1]==k:continue
                threshold=1<<(f+len(Q)-8)
                for w,b in all_after(Q[:i]+Q[i+1:]):
                    for x,a in T[k]:
                        if a*b>=threshold:v=max(v,min(C,w*x))
            if hook:hook(Q,v)
            N[0 if not v else 1 if v<C else 2]+=1
            if 0<v<C:max_=max(max_,v)
            H.update((json.dumps([Q,v],separators=(',',':'))+'\n').encode())
        J[str(f)]=H.hexdigest()
        R.append(dict(f=f,impossible=N[0],bounded=N[1],open=N[2],max_bounded_weight=max_))
    return dict(schema='xilon.retained-run-profiles.first-powers.v1',per_f=R,profiles_sha256=J,
                totals={k:sum(r[k] for r in R) for k in ('impossible','bounded','open')},
                exact_first_depth=depth,exact_local_depth=short,
                remaining_f_for_shortest=max(r['f'] for r in R if r['open'] and r['f']!=29))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',type=Path)
    a.add_argument('--depth',type=int,default=11);a.add_argument('--local-depth',type=int,default=14)
    o=a.parse_args();r=compute(bool(o.check),o.depth,o.local_depth)
    if o.check and r!=json.loads(o.check.read_bytes()):raise ValueError('independent exact replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
