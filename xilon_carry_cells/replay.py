"""Replay carry cells and optionally shorten their representatives with SciPy."""
import argparse
import hashlib
import json
from pathlib import Path
from cells import accepts,box_bound,cell,geometry,outputs,rows_for,setup
from model import cases
from bands import evaluate,polys,sign,weight

def numerical_producer(rows,n):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    A,b=zip(*rows)
    ans=milp(np.ones(n),integrality=np.ones(n),bounds=Bounds([0]*n,[np.inf]*n),
             constraints=LinearConstraint(A,-np.inf,b),options={'time_limit':4})
    if ans.x is None:
        raise ValueError('exploratory producer found no representative')
    return [int(round(z)) for z in ans.x]

def records(ledger,prior,archive):
    witness={row['id']:row['witness'] for row in map(json.loads,archive.read_text().splitlines())}
    for ident,graph,j in cases(ledger,prior):
        P=polys(graph)
        forms,items,K=setup(graph,j)
        for label,g in (
            ('realization',witness[ident]['gaps']),
            ('huge-separation',[v*(10**70)+i for i,v in enumerate(witness[ident]['gaps'])]),
        ):
            if not accepts(geometry(graph,j),g):
                # Translate every coordinate by the same positive amount
                # only after the dilation above; repair the first mixed gap.
                from model import shape,min_x
                m,r,h,q,_=shape(graph,j)
                g[m]=max(g[m],min_x(g,m,h,q))
            if not accepts(geometry(graph,j),g):
                raise ValueError('test vector outside geometry')
            order,delta=cell(forms,K,g)
            rows=rows_for(graph,j,K,order,delta)
            expected=tuple(sign(evaluate(P[k],g,t)) for k,t in
                           ((j-1,1),(j,1),(10,2),(11,2)))+(weight(evaluate(P[-1],g)),)
            yield ident,label,g,expected,items,order,delta,K,rows

def generate(ledger,prior,archive):
    for ident,label,g,expected,items,order,delta,K,rows in records(ledger,prior,archive):
        yield dict(id=ident,kind=label,gaps=numerical_producer(rows,len(g)))

def replay(ledger,prior,archive,representatives):
    raw=representatives.read_bytes()
    certs={}
    for row in map(json.loads,raw.splitlines()):
        key=row['id'],row['kind']
        if key in certs:
            raise ValueError('duplicate representative')
        certs[key]=row['gaps']
    n=0; max_K=0; max_rhs=0; max_new=0; max_terms=0; max_constraints=0
    for ident,label,g,expected,items,order,delta,K,rows in records(ledger,prior,archive):
        v=certs.pop((ident,label))
        if len(v)!=len(g) or any(type(x) is not int or x<0 for x in v) or not accepts(rows,v) or not accepts(rows,g):
            raise ValueError('invalid integer representative')
        actual=outputs(items,order,delta)
        if expected!=actual:
            raise ValueError('carry comparison mismatch')
        # Independent arithmetic at the bounded representative itself.
        P=[tuple(m for m,c,w in seq if w>0) for seq in items]
        direct=tuple(sign(evaluate(P[i],v,1 if i<2 else 2)) for i in range(4))+(weight(evaluate(P[-1],v)),)
        if direct!=actual:
            raise ValueError('small representative does not replay')
        n+=1
        max_K=max(max_K,K)
        max_rhs=max(max_rhs,max(abs(b) for c,b in rows))
        max_new=max(max_new,max(v))
        max_terms=max(max_terms,max(len(t) for t in items))
        max_constraints=max(max_constraints,len(rows))
    if certs:
        raise ValueError('unexpected representatives')
    if n!=174 or max_rhs>max_K:
        raise ValueError('frontier replay has unexpected dimensions')
    return dict(frontier_cases=87,replayed_cells=n,maximum_coins=max_terms,
                separation_threshold=max_K,maximum_sample_representative_gap=max_new,
                maximum_sample_constraint_count=max_constraints,
                proved_gap_box_upper_bound=box_bound(11,max_K),
                representatives_sha256=hashlib.sha256(raw).hexdigest(),
                universal_weight_exclusions=0)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--witnesses',type=Path,required=True)
    a.add_argument('--generate',action='store_true')
    a.add_argument('representatives',nargs='?',type=Path)
    p=a.parse_args()
    args=p.ledger,p.prior,p.witnesses
    if p.generate:
        for row in generate(*args):
            print(json.dumps(row,separators=(',',':')),flush=True)
    elif p.representatives:
        print(json.dumps(replay(*args,p.representatives),indent=2,sort_keys=True))
    else:
        a.error('representative archive required')
