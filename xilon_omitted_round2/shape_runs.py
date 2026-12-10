"""Refine short retained runs by each coefficient's time of introduction."""
import argparse,json
from pathlib import Path
from joint_runs import maximal,generate,independent,profiles,C

def forward(k,mask):
    A,B=[1,0],[1,1]
    a,b=2,3
    for i in range(k-1):
        if mask>>i&1:
            A,B=B+[0],B+[1];a,b=b,b+1
        else:A,B=B,[x+y for x,y in zip(A,B)];a,b=b,a+b
    return b,B
def backward(k,mask):
    a,b=0,1; tail=[]
    for i in range(k-2,-1,-1):
        if mask>>i&1:tail.append(b);a,b=0,a+b
        else:a,b=b,a+b
    return 2*a+3*b+sum(tail),[a+b,b,*reversed(tail)]
def bound(B,alt):
    scale=sum(B);heights=[(b+1).bit_length()-1 for b in B]
    if alt:
        # Collect the incremental integer costs of increasing an individual
        # coefficient's allowed Hamming weight by one.
        costs=sorted(1<<j for h in heights for j in range(h))
        mass=0
        for i,q in enumerate(costs):
            mass+=q
            if mass>scale:return i
        return len(costs)
    n=0
    for j in range(max(heights,default=0)):
        a=sum(h>j for h in heights);t=min(a,scale>>j)
        scale-=t<<j;n+=t
        if t<a:break
    return n

def run(depth=14,alt=False,hook=None):
    T={}
    for k in range(1,depth+1):
        S=set()
        for mask in range(1<<(k-1)):
            b,B=(backward if alt else forward)(k,mask)
            S.add((min(C,bound(B,alt)),b))
        T[k]=maximal(S)
    D=(independent if alt else generate)(29)
    r=profiles(D,alt,overrides=T,hook=hook)
    r['schema']='xilon.retained-run-profiles.birthtimes.v1'
    r['exhaustive_local_schedule_length']=depth
    r['local_pareto_states']=sum(map(len,T.values()))
    return r
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',type=Path);a.add_argument('--depth',type=int,default=14)
    o=a.parse_args();r=run(o.depth,bool(o.check))
    if o.check and r!=json.loads(o.check.read_bytes()):raise ValueError('independent exact replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
