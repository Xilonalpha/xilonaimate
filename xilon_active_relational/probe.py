"""Deterministic exact finite probes; never used to certify a whole box."""
import argparse,json,random
from pathlib import Path
import round17
from round20 import prepare
from propose import front
from core_wave import models
from ratio_screen import model_register
from check_head import difference_paths

def scan(p,limit):
    z=prepare(p);g,j=model_register()[z['id']];D=models(g,j);n=len(g)
    A=difference_paths(tuple(D),n);rng=random.Random(437210)
    best=None;feasible=0;valid=0;ordered=0;some=0
    for root in z['grafts']:
        for _,lo,hi in front(root):
            for mode in range(limit):
                x=[]
                for l,h in zip(lo,hi):
                    span=min(h-l,40) if h is not None else 40
                    # Dense biased probes near the edges plus a few large gaps.
                    t=0 if mode==0 else rng.randrange(0,span+1) if mode%3==0 else min(span,int(rng.expovariate(.55)))
                    x.append(l+t)
                if A is not None:
                    x=[max(x[k]-A[k][i] for k in range(n) if A[k][i] is not None) for i in range(n)]
                if any(h is not None and x[i]>h for i,h in enumerate(hi)):continue
                if any(sum(a*b for a,b in zip(row,x))>rhs for row,rhs in D):continue
                feasible+=1
                S=1<<sum(x);V=[S]
                for (a,b),d in zip(g,x):V.append(V[a]+(V[b]>>d))
                if any(u>=v for u,v in zip(V,V[1:])):continue
                ordered+=1
                if not V[j-1]<2*S<=V[j]:continue
                some+=1
                if not V[n-1]<4*S<=V[n]:continue
                valid+=1
                w=V[n].bit_count()
                if best is None or w>best[0]:best=w,x
    return dict(id=z['id'],frontier=z['pending'],feasible_samples=feasible,
                ordered_samples=ordered,first_phase_samples=some,valid_samples=valid,best=best)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('--probes',type=int,default=8000)
    q=a.parse_args();print(json.dumps(scan(q.parent,q.probes),sort_keys=True),flush=True)
