"""Heuristic producer. Every accepted row is replayed with exact chain arithmetic."""
import argparse
import json
import random
from pathlib import Path
from model import cases,chain,shape,min_x

def sample(graph,j,rng,limit,reps):
    m,r,h,q,_=shape(graph,j)
    pure=[int(p==b==i) for i,(p,b) in enumerate(graph)]
    winner=None
    n=len(graph)
    for it in range(reps):
        # Mix dense exponents for binade increases with larger sparse blocks.
        band=rng.choice((4,5,6,8,11,15,20,30,limit))
        g=[rng.randint(lo,band) for lo in pure]
        if it%3==0:
            g=[min(a,lo+rng.randrange(5)) if rng.randrange(3)==0 else a for a,lo in zip(g,pure)]
        g[m]=min_x(g,m,h,q)+rng.choice((0,0,0,1,1,2,3,rng.randrange(band)))
        scale=sum(g[:-1])
        d=1<<scale
        values=[d]
        for i,(p,b) in enumerate(graph[:-1]):
            u=values[p]+(values[b]>>g[i])
            if not ((2*d<=u<4*d) if i+1>=j else (u<2*d)):
                break
            values.append(u)
        if len(values)!=n:
            continue
        p,b=graph[-1]
        a=4*d-values[p]
        if a<=0:
            continue
        x=values[b]//a
        last=x.bit_length()-1
        if last<pure[-1]:
            continue
        # The maximum admissible final gap is usually least disruptive,
        # but smaller gaps can also produce a larger digit count.
        for gap in (last,max(pure[-1],last-1)):
            g[-1]=gap
            full,A,rises,runs=chain(graph,j,g)
            weight=A[-1].bit_count()
            if winner is None or weight>winner['weight'] or                     (weight==winner['weight'] and len(full)-1<winner['length']):
                winner=dict(gaps=g[:],weight=weight,length=len(full)-1,
                            level=A[-1].bit_length()-1,terminal=str(A[-1]),
                            doubling_runs=runs,rises=rises)
    return winner

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--receipt',type=Path,required=True)
    a.add_argument('--trials',type=int,default=8000)
    a.add_argument('--limit',type=int,default=40)
    p=a.parse_args()
    for i,(ident,graph,j) in enumerate(cases(p.ledger,p.receipt)):
        w=sample(graph,j,random.Random(13129+i),p.limit,p.trials)
        print(json.dumps(dict(id=ident, witness=w),separators=(',',':')),flush=True)
