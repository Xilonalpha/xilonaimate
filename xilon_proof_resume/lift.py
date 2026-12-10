"""Incumbent search by separating the shifts of negligible dyadic terms."""
import argparse
from pathlib import Path
import random
import sys
import json
from resume import ROOT,unpack
from bands import evaluate,polys,sign,weight
from model import cases,chain,min_x,shape

def variants(g,j,seed,rng):
    m,r,h,q,_=shape(g,j)
    for cutoff in (7,9,11,14,18,24,35,55,80,120):
        movable=[i for i,v in enumerate(seed) if v>=cutoff and i!=m]
        if not movable:continue
        for kind in range(10):
            indices=movable[:]
            if kind:rng.shuffle(indices)
            x=seed[:]
            for k,i in enumerate(indices):
                x[i]=(29+kind)*(3**k)
            slack=seed[m]-min_x(seed,m,h,q)
            if slack>=cutoff:slack=(29+kind)*3**len(indices)
            x[m]=min_x(x,m,h,q)+slack
            yield x

def run(a):
    old={x['id']:x['witness'] for x in unpack(a.witnesses)}
    for t,(ident,g,j) in enumerate(cases(a.ledger,a.prior)):
        best=old[ident].copy(); P=polys(g)
        for x in variants(g,j,best['gaps'],random.Random(768789+t)):
            if not (sign(evaluate(P[j-1],x,1))<0<=sign(evaluate(P[j],x,1))
                    and sign(evaluate(P[10],x,2))<0<=sign(evaluate(P[11],x,2))):
                continue
            w=weight(evaluate(P[11],x))
            if w<=best['weight'] or sum(x)>13000:continue
            C,V,rises,d=chain(g,j,x)
            if V[-1].bit_count()!=w:raise ValueError('sparse and integer disagree')
            best=dict(gaps=x,weight=w,length=len(C)-1,level=V[-1].bit_length()-1,
                      terminal=str(V[-1]),doubling_runs=d,rises=rises)
        print(json.dumps(dict(id=ident,witness=best),separators=(',',':')),flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,default=ROOT/'xilon_one_skip'/'root-receipt.json')
    a.add_argument('--witnesses',type=Path,default=ROOT/'xilon_proof_engine'/'incumbents.jsonl.gz')
    p=a.parse_args()
    run(p)
