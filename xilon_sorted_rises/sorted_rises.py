"""First crossing in a sorted pure tail, with independent prefix caps."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_token_windows'))
from layer import inputs,unpack,tables,trial
from engine import replay,solve,result_from
from cells import geometry,accepts
from model import shape


def suffix(graph,j):
    m,r,h,q,z=shape(graph,j)
    end=r+2+z
    if end<j or end>=len(graph):
        raise ValueError('first rise is not fixed by a nonempty prefix')
    return end


def domain(graph,j,start):
    n=len(graph)
    rows=geometry(graph,j)
    for i in range(start,n-1):
        rows.append((tuple(int(k==i)-int(k==i+1) for k in range(n)),0))
    return rows


def jobs(a):
    rows,_,_,_,w=tables(a)
    caps=json.loads((ROOT/'xilon_token_windows'/'receipt.json').read_text())['upper_by_id']
    selection=sorted(rows,key=lambda i:(caps[i],i))[a.offset:a.offset+a.count]
    for i in selection:
        graph,j=rows[i]; end=suffix(graph,j)
        gg=w[i]['gaps']
        seed=gg[:end]+sorted(gg[end:])
        for k in range(end+1,len(graph)+1):
            if a.length and a.length!=k:continue
            yield i,graph,j,end,k,seed


def produce(a):
    for id,graph,j,end,k,seed in jobs(a):
        G=graph[:k]; threshold=1<<(k-2)
        f=trial(G,j,threshold,False)
        aug=lambda R,I,n:f(R)[:2]
        T,n=solve(G,j,threshold,seed[:k],a.nodes,root=domain(G,j,end),augment=aug,guidance=True)
        print(json.dumps(dict(id=id,prefix=k,tree=T,nodes=n),separators=(',',':')),flush=True)


def audit(a):
    cert={}
    for p in unpack(a.archive):
        key=(p['id'],p['prefix'])
        if key in cert:raise ValueError('duplicate cell')
        cert[key]=p['tree']
    counts=Counter(); inventory=Counter(); done=Counter(); maxima={}
    repeat={}
    for id,graph,j,end,k,seed in jobs(a):
        key=id,k
        T=cert.pop(key,None)
        G=graph[:k]; threshold=1<<(k-2)
        inventory[id]+=1
        if T is None:
            continue
        f=trial(G,j,threshold,False)
        aug=lambda R,I,n:f(R)[:2]
        r=replay(G,j,threshold,T,root=domain(G,j,end),augment=aug)
        counts.update(r)
        if r.get('hit'):
            # Failure of the stronger sorted-tail subproblem is not
            # automatically a counterexample to the original colour.
            x=T[1]
            y,_=result_from(G,j,x,threshold)
            repeat[f'{id}:{k}']=y[-1]
        elif not r.get('pending'):
            done[id]+=1
    if cert:raise ValueError('unknown certificate')
    if a.length:complete=[]
    else:complete=sorted(i for i,v in inventory.items() if v==done[i])
    return dict(cases=len(inventory),prefixes=sum(inventory.values()),prefixes_proved=sum(done.values()),
                prefix_counts=dict(inventory),proved_counts=dict(done),counts=dict(counts),
                full_cases_proved=complete,relaxation_witness_weights=repeat,
                archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest())


if __name__=='__main__':
    a=inputs()
    a.add_argument('--nodes',type=int,default=300)
    a.add_argument('--length',type=int)
    p=a.parse_args()
    if p.archive:print(json.dumps(audit(p),indent=2,sort_keys=True))
    else:produce(p)
