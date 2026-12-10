"""Recompute historical 646/649 claims without executing the archived code."""
from argparse import ArgumentParser
from collections import Counter
import itertools
import hashlib
import json
from pathlib import Path


def factor_support(edges):
    P=[(0,)]
    for i,(p,q) in enumerate(edges):
        P.append(P[p]+tuple(x|(1<<i) for x in P[q]))
    S=P[-1]
    result=[]
    for i,(p,q) in enumerate(edges):
        if p!=q:continue
        bit=1<<i
        lhs=Counter(x for x in S if not x&bit)
        rhs=Counter(x^bit for x in S if x&bit)
        if lhs==rhs:result.append(i+1)
    return len(S),result


def audit(folder):
    a=json.loads((folder/'xilon646.json').read_text())
    b=json.loads((folder/'xilon649.json').read_text())
    A={tuple(map(tuple,x['edges'])):x for x in a['rows']}
    B={tuple(map(tuple,x['edges'])):x for x in b['rows']}
    if len(A)!=a['total'] or A.keys()!=B.keys():raise ValueError('scope mismatch')
    classes=Counter()
    for g,v in A.items():
        w,F=factor_support(g)
        r=len(F)
        if w!=v['weight'] or F!=v['common_factor_nodes'] or r!=v['common_factor_count'] or w%(1<<r):
            raise ValueError('factor content mismatch')
        H=w>>r;n=w//H
        if H!=v['residual_weight']:raise ValueError('residual mass mismatch')
        # Compute number of lost tokens by the budget's exact integer quotient.
        loss=n-512//H
        t=min(r,H.bit_length()-1)
        if t!=B[g]['max_forbidden_relation_support'] or loss!=B[g]['product_loss_exclusion_threshold']:
            raise ValueError('historical gate mismatch')
        if H*(n-(1<<(r-t)))>512:raise ValueError('invalid sufficient relation bound')
        classes[r,H,t,loss]+=1
    frozen=Counter({(s['r'],s['H'],s['t'],s['loss']):s['graphs'] for s in b['classes']})
    if frozen!=classes or b['new_exclusions']!=0:raise ValueError('archive summary mismatch')

    trials=collisions=0
    for r in range(2,7):
        H=(1<<(9-r))+1
        for g in itertools.combinations_with_replacement(range(1,9),r):
            P=1
            for d in g:P*=1+(1<<d)
            for t in range(2,min(r,H.bit_length()-1)+1):
                for I in itertools.combinations(g,t):
                    S={0}
                    for d in I:S|={s+d for s in S}
                    if len(S)<1<<t:
                        collisions+=1
                        if P.bit_count()>2**r-2**(r-t) or H*P.bit_count()>512:
                            raise ValueError('invalid finite control')
                    trials+=1
    if trials!=b['checks']:raise ValueError('finite control scope mismatch')
    return dict(graphs=len(A),graph_classes=len(classes),finite_controls=trials,
                controls_with_collision=collisions,verified_new_exclusions=0,
                input_sha256={f:hashlib.sha256((folder/f).read_bytes()).hexdigest() for f in ('xilon646.json','xilon649.json')})


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('folder',type=Path)
    print(json.dumps(audit(p.parse_args().folder),indent=2,sort_keys=True))
