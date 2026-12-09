"""Heuristic incumbent search; all output is validated independently by replay."""
import argparse
import json
from pathlib import Path
import random
from engine import result_from
from model import cases,chain,min_x,shape


def improve(graph,j,record,rng,steps):
    m,r,h,q,_=shape(graph,j)
    pure=[int(p==b==i) for i,(p,b) in enumerate(graph)]
    winner=dict(record)
    seed=winner['gaps'][:]
    best=winner['weight']
    live=seed[:]; live_weight=best
    for attempt in range(steps):
        if attempt%150==0:live,live_weight=winner['gaps'][:],best
        g=live[:]
        for i in rng.sample(range(len(g)-1),rng.choices((1,2,3),weights=(8,5,1))[0]):
            if rng.randrange(3)==0:
                g[i]=rng.randint(pure[i],rng.choice((6,12,30,75,150,240)))
            else:
                g[i]=max(pure[i],g[i]+rng.choice((-12,-7,-3,-2,-1,1,2,3,7,12)))
        g[m]=max(g[m],min_x(g,m,h,q))
        scale=sum(g[:-1]); d=1<<scale
        values=[d]
        for i,(p,b) in enumerate(graph[:-1]):
            u=values[p]+(values[b]>>g[i])
            if not ((2*d<=u<4*d) if i+1>=j else (u<2*d)):break
            values.append(u)
        if len(values)!=len(graph):continue
        p,b=graph[-1]
        z=4*d-values[p]
        if z<=0:continue
        limit=(values[b]//z).bit_length()-1
        if limit<pure[-1]:continue
        possible=sorted(set((limit,max(pure[-1],limit-1),max(pure[-1],limit-2),pure[-1])))
        rank=[]
        for k in possible:
            n=(values[p]<<k)+values[b]
            rank.append((n.bit_count(),k))
        w,k=max(rank)
        g[-1]=k
        if w>best:
            full,A,rises,runs=chain(graph,j,g)
            if A[-1].bit_count()!=w:raise ValueError('incumbent mismatch')
            best=w
            winner=dict(gaps=g[:],weight=w,length=len(full)-1,level=A[-1].bit_length()-1,
                        terminal=str(A[-1]),doubling_runs=runs,rises=rises)
        if w>=live_weight or rng.randrange(15)==0:live,live_weight=g,w
    return winner

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--witnesses',type=Path,required=True)
    a.add_argument('--trials',type=int,default=3000)
    p=a.parse_args()
    base={s['id']:s['witness'] for s in map(json.loads,p.witnesses.read_text().splitlines())}
    for i,(ident,graph,j) in enumerate(cases(p.ledger,p.prior)):
        w=improve(graph,j,base[ident],random.Random(3879+i),p.trials)
        print(json.dumps(dict(id=ident,witness=w),separators=(',',':')),flush=True)
