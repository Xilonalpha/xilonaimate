"""Joint exact digit-sum and growth envelopes for a retained run."""
import argparse,hashlib,json,sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_omitted_round2'))
import shape_runs,first_run
from joint_runs import C,generate,independent,profiles,maximal

@lru_cache(maxsize=None)
def by_prefix(B):
    K=[]
    for i in range(B.bit_length()):
        if B>>i&1:K.append((B>>(i+1)<<(i+1))+(1<<i)-1)
    K.append(B)
    return tuple(max(x for x in K if x.bit_count()>=t)
                 for t in range(max(x.bit_count() for x in K)+1))

@lru_cache(maxsize=None)
def highest(B,t):
    if t<=0:return B
    if not B:return -1
    k=B.bit_length()-1
    b=highest(B-(1<<k),t-1)
    if b>=0:return (1<<k)+b
    return (1<<k)-1 if k>=t else -1

def by_digits(B):
    return tuple(v for t in range(B.bit_length()+1) if (v:=highest(B,t))>=0)

def frontier(B,alt=False):
    D={0:0}
    for i,b in enumerate(B):
        L=(by_digits if alt else by_prefix)(b)
        N={}
        for p,a in D.items():
            for n,x in enumerate(L):
                t=p+n;y=a+(2 if i==0 else 1)*x
                if y>N.get(t,-1):N[t]=y
        D=N
    return list(D.items())

@lru_cache(maxsize=120000)
def prefix_coefficients(k,mask,alt):
    return tuple((shape_runs.backward if alt else shape_runs.forward)(k,mask)[1])

@lru_cache(maxsize=120000)
def prepared_frontier(B,alt):
    return tuple(frontier(B,alt))

def future(a,b,mask,n,alt):
    if alt:
        # Unwind the suffix as a linear functional of the prefix pair.
        x,y,c=0,1,0
        for i in range(n-1,-1,-1):
            if mask>>i&1:x,y,c=0,x+y,c+y
            else:x,y=y,x+y
        return x*a+y*b+c
    for i in range(n):
        if mask>>i&1:a,b=b,b+1
        else:a,b=b,a+b
    return b

def boundaries(depth,alt):
    T={}
    coefficient=shape_runs.backward if alt else shape_runs.forward
    for k in range(1,depth+1):
        D={}
        for mask in range(1<<(k-1)):
            endpoint,all_B=coefficient(k,mask)
            if 2*all_B[0]+sum(all_B[1:])!=endpoint:raise ValueError('incompatible units')
            # The maximum prior binary population can survive unchanged
            # even if no value in the present run attains it.
            D[1]=max(endpoint,D.get(1,-1))
            for t in range(1,k+1):
                prefixmask=mask&((1<<(t-1))-1)
                before=2 if t==1 else coefficient(t-1,prefixmask&((1<<(t-2))-1))[0]
                B=prefix_coefficients(t,prefixmask,alt)
                for n,w in prepared_frontier(B,alt):
                    if n<1:continue
                    y=future(min(before,w),w,mask>>(t-1),k-t,alt)
                    if y>D.get(n,-1):D[n]=y
        T[k]=maximal(D.items())
    return T

def compute(depth,alt):
    A={};B={};D={}
    shape_runs.run(19,alt,A.__setitem__)
    first_run.compute(alt,11,14,B.__setitem__)
    t=boundaries(depth,alt)
    # Preserve the older exact birth-time envelope through length 19
    # wherever the new, more expensive table does not reach.
    for k in range(depth+1,20):
        q=set()
        for mask in range(1<<(k-1)):
            v,c=(shape_runs.backward if alt else shape_runs.forward)(k,mask)
            q.add((min(C,shape_runs.bound(c,alt)),v))
        t[k]=maximal(q)
    profiles((independent if alt else generate)(29),alt,t,D.__setitem__)
    if A.keys()!=B.keys() or A.keys()!=D.keys():raise ValueError('profile scope differs')
    counts={};digest=hashlib.sha256();new=[]
    for p,q in sorted(D.items()):
        f=sum(p);old=min(A[p],B[p]);now=min(old,q)
        counts.setdefault(f,Counter())[0 if not now else 1 if now<C else 2]+=1
        if f<=28 and old==C and now<C:new.append([list(p),now])
        digest.update((json.dumps([p,old,now],separators=(',',':'))+'\n').encode())
    return dict(schema='xilon.conditional-coefficient-bits.v1',conditional_depth=depth,
                table_sha256=digest.hexdigest(),newly_bounded_profiles=new,
                per_f=[dict(f=f,impossible=v[0],bounded=v[1],open=v[2]) for f,v in sorted(counts.items())])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--depth',type=int,default=13)
    a.add_argument('--check',type=Path);o=a.parse_args()
    for B in range(1024):
        if by_prefix(B)!=by_digits(B):raise ValueError('coefficient bound differs')
    r=compute(o.depth,bool(o.check))
    if o.check and json.loads(o.check.read_bytes())!=r:raise ValueError('independent replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
